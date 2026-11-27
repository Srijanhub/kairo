"""
Google OAuth 2.0 Manager for Kairo.
Manages user authentication, token storage, and live session refresh.
"""

import os
import time
import json
import sqlite3
from typing import Optional, Dict, Any

# Allow local HTTP OAuth callback for development (fixes InsecureTransportError)
os.environ["OAUTHLIB_INSECURE_TRANSPORT"] = "1"
os.environ["OAUTHLIB_RELAX_TOKEN_SCOPE"] = "1"

from google_auth_oauthlib.flow import Flow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
import googleapiclient.discovery
from backend.app.config import settings
from backend.app.memory.db import get_db_path, get_db_connection

SCOPES = [
    "openid",
    "https://www.googleapis.com/auth/userinfo.email",
    "https://www.googleapis.com/auth/userinfo.profile",
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]

def init_tokens_table():
    """Initializes the google_tokens and oauth_states storage tables in SQLite."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS google_tokens (
            email TEXT PRIMARY KEY,
            name TEXT,
            picture TEXT,
            access_token TEXT NOT NULL,
            refresh_token TEXT,
            token_uri TEXT NOT NULL,
            client_id TEXT NOT NULL,
            client_secret TEXT NOT NULL,
            scopes TEXT NOT NULL,
            expiry TEXT,
            updated_at REAL NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS oauth_states (
            state TEXT PRIMARY KEY,
            code_verifier TEXT NOT NULL,
            created_at REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def get_client_config() -> Dict[str, Any]:
    """Builds standard Google OAuth client configuration dictionary."""
    return {
        "web": {
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "auth_uri": "https://accounts.google.com/o/oauth2/auth",
            "token_uri": "https://oauth2.googleapis.com/token",
            "redirect_uris": [settings.GOOGLE_REDIRECT_URI],
        }
    }

def get_authorization_url() -> str:
    """Generates the Google OAuth authorization URL and records the PKCE code_verifier."""
    if not settings.GOOGLE_CLIENT_ID or not settings.GOOGLE_CLIENT_SECRET:
        raise ValueError("Google OAuth credentials are not configured in .env")

    init_tokens_table()
    flow = Flow.from_client_config(
        get_client_config(),
        scopes=SCOPES,
        redirect_uri=settings.GOOGLE_REDIRECT_URI
    )
    auth_url, state = flow.authorization_url(
        access_type="offline",
        include_granted_scopes="true",
        prompt="consent"
    )

    # Persist PKCE code_verifier linked to state
    if hasattr(flow, "code_verifier") and flow.code_verifier:
        conn = sqlite3.connect(get_db_path())
        cursor = conn.cursor()
        cursor.execute("""
            INSERT OR REPLACE INTO oauth_states (state, code_verifier, created_at)
            VALUES (?, ?, ?)
        """, (state, flow.code_verifier, time.time()))
        conn.commit()
        conn.close()

    return auth_url

def exchange_code_for_tokens(code: str, state: Optional[str] = None) -> Dict[str, Any]:
    """Exchanges the authorization code for access and refresh tokens using PKCE verifier."""
    init_tokens_table()
    flow = Flow.from_client_config(
        get_client_config(),
        scopes=SCOPES,
        redirect_uri=settings.GOOGLE_REDIRECT_URI
    )

    # Restore PKCE code_verifier from state
    if state:
        conn = sqlite3.connect(get_db_path())
        cursor = conn.cursor()
        cursor.execute("SELECT code_verifier FROM oauth_states WHERE state = ?", (state,))
        row = cursor.fetchone()
        conn.close()
        if row and row[0]:
            flow.code_verifier = row[0]

    flow.fetch_token(code=code)
    creds = flow.credentials

    # Fetch user profile (email and name)
    user_info_service = googleapiclient.discovery.build("oauth2", "v2", credentials=creds)
    user_info = user_info_service.userinfo().get().execute()
    email = user_info.get("email", "")
    name = user_info.get("name", "")
    picture = user_info.get("picture", "")

    # Save to SQLite
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO google_tokens 
        (email, name, picture, access_token, refresh_token, token_uri, client_id, client_secret, scopes, expiry, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        email,
        name,
        picture,
        creds.token,
        creds.refresh_token,
        creds.token_uri,
        creds.client_id,
        creds.client_secret,
        json.dumps(creds.scopes if creds.scopes else SCOPES),
        creds.expiry.isoformat() if creds.expiry else None,
        time.time()
    ))
    conn.commit()
    conn.close()

    return {
        "email": email,
        "name": name,
        "picture": picture,
        "status": "authenticated"
    }

def get_active_credentials() -> Optional[Credentials]:
    """Retrieves and auto-refreshes active credentials for the primary user."""
    init_tokens_table()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT email, access_token, refresh_token, token_uri, client_id, client_secret, scopes, expiry
        FROM google_tokens
        ORDER BY updated_at DESC
        LIMIT 1
    """)
    row = cursor.fetchone()
    conn.close()

    if not row:
        return None

    email, token, refresh_token, token_uri, client_id, client_secret, scopes_json, expiry = row
    if token == "demo_mock_access_token":
        # Simulated demo account: return None to allow service fallback
        return None

    try:
        scopes = json.loads(scopes_json) if scopes_json else SCOPES
    except Exception:
        scopes = SCOPES

    creds = Credentials(
        token=token,
        refresh_token=refresh_token,
        token_uri=token_uri,
        client_id=client_id,
        client_secret=client_secret,
        scopes=scopes
    )

    # Refresh if expired
    if creds.expired and creds.refresh_token:
        try:
            creds.refresh(Request())
            # Update token in DB
            conn = sqlite3.connect(get_db_path())
            c = conn.cursor()
            c.execute("""
                UPDATE google_tokens 
                SET access_token = ?, expiry = ?, updated_at = ?
                WHERE email = ?
            """, (creds.token, creds.expiry.isoformat() if creds.expiry else None, time.time(), email))
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"[GoogleAuth] Token refresh failed: {e}")
            return None

    return creds

def get_auth_status() -> Dict[str, Any]:
    """Returns the current live authentication status for UI display."""
    init_tokens_table()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT email, name, picture, updated_at
        FROM google_tokens
        ORDER BY updated_at DESC
        LIMIT 1
    """)
    row = cursor.fetchone()
    conn.close()

    if not row:
        return {
            "authenticated": False,
            "email": None,
            "name": None,
            "picture": None
        }

    return {
        "authenticated": True,
        "email": row[0],
        "name": row[1],
        "picture": row[2]
    }

def logout_user():
    """Clears stored Google tokens."""
    init_tokens_table()
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM google_tokens")
    conn.commit()
    conn.close()

def connect_demo_user() -> Dict[str, Any]:
    """Establishes an instant simulated Google session for offline demo testing."""
    init_tokens_table()
    user_info = {
        "email": "alex.founder@company.com",
        "name": "Alex (Founder)",
        "picture": "https://ui-avatars.com/api/?name=Alex+Founder&background=14b8a6&color=fff"
    }
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT OR REPLACE INTO google_tokens 
        (email, name, picture, access_token, refresh_token, token_uri, client_id, client_secret, scopes, expiry, updated_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        user_info["email"],
        user_info["name"],
        user_info["picture"],
        "demo_mock_access_token",
        "demo_mock_refresh_token",
        "https://oauth2.googleapis.com/token",
        "demo_client_id",
        "demo_client_secret",
        json.dumps(SCOPES),
        None,
        time.time()
    ))
    conn.commit()
    conn.close()
    return user_info

def save_google_credentials(client_id: str, client_secret: str):
    """Saves Google OAuth client ID and secret into .env and updates in-memory settings."""
    env_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../.env"))
    lines = []
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

    id_found = False
    secret_found = False
    new_lines = []
    for line in lines:
        if line.startswith("GOOGLE_CLIENT_ID="):
            new_lines.append(f"GOOGLE_CLIENT_ID={client_id.strip()}\n")
            id_found = True
        elif line.startswith("GOOGLE_CLIENT_SECRET="):
            new_lines.append(f"GOOGLE_CLIENT_SECRET={client_secret.strip()}\n")
            secret_found = True
        else:
            new_lines.append(line)

    if not id_found:
        new_lines.append(f"GOOGLE_CLIENT_ID={client_id.strip()}\n")
    if not secret_found:
        new_lines.append(f"GOOGLE_CLIENT_SECRET={client_secret.strip()}\n")

    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    settings.GOOGLE_CLIENT_ID = client_id.strip()
    settings.GOOGLE_CLIENT_SECRET = client_secret.strip()
