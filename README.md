# Kairo (カイロ) — Autonomous Email Executive Assistant

> *"Acts at the right moment."*  
> **Inbox Zero without cognitive overload.** Kairo is an autonomous, multi-agent AI executive assistant embedded directly inside Gmail. Kairo ingests incoming emails, dynamically plans multi-step execution graphs, decomposes complex requests into tracked commitments with deadlines, conducts agentic RAG with self-correcting query rewrites, resolves calendar conflicts via MCP tools, crafts natural un-slopped replies matching your voice, and **physically never dispatches an email without explicit human approval**.

[![License: MIT](https://img.shields.io/badge/License-MIT-teal.svg)](https://opensource.org/licenses/MIT)
[![Python: 3.11+](https://img.shields.io/badge/Python-3.11+-0d282a.svg)](https://python.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-113437.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-StateGraph-f59e0b.svg)](https://github.com/langchain-ai/langgraph)
[![Chrome MV3](https://img.shields.io/badge/Chrome-Manifest_V3-2dd4bf.svg)](https://developer.chrome.com/docs/extensions/mv3/)

---
[![Architecture diagram](https://gitdiagram.com/diagram-badge.svg)](https://gitdiagram.com/trideep091/kairo?utm_source=readme&utm_medium=badge)

[![Architecture diagram of trideep091/kairo](https://gitdiagram.com/trideep091/kairo/diagram.png)](https://gitdiagram.com/trideep091/kairo?utm_source=readme&utm_medium=picture)

----

## 🎯 The 9 Agentic Behaviors Demonstrated

| # | Behavior | How Kairo Executes It |
|---|---|---|
| **1** | **Dynamic DAG Planning per Email** | The `Supervisor` agent evaluates email urgency and complexity. Cold marketing and newsletters bypass heavy processing; complex executive requests trigger an orchestrated multi-agent DAG. |
| **2** | **Granular Task & Deadline Extraction** | Decomposes multi-part emails into atomic obligations categorized by owner (`user` vs `sender`) with ISO-8601 normalized deadlines. |
| **3** | **Agentic RAG with Self-Correction** | Queries local ChromaDB for company policies and past thread contexts. If similarity is under threshold (`< 0.8`), the agent rewrites its search query with expanded domain keywords and executes a second retrieval pass. |
| **4** | **MCP Calendar Conflict Resolution** | Standardized calendar tool checks candidate meeting slots. If a conflict is discovered (e.g., requested Thursday 2:00 PM), the agent autonomously flags the conflict, re-plans, and counter-proposes verified open availability (Friday 10:00 AM). |
| **5** | **Natural Voice with Unslop Engine** | Powered by anti-slop guidelines (`heydamir/unslop`). Bans all generic AI filler (*"I hope this finds you well"*, *"delighted to assist"*, *"furthermore"*, etc.). Produces direct, human 2–4 sentence executive replies. |
| **6** | **Critic Reflection Loop (Capped at 2)** | The `Critic` agent evaluates drafts across a 4-point rubric (brevity, tone authenticity, accuracy against RAG facts, and zero unconfirmed commitments). Feeds actionable critique back to the `Drafter` up to 2 cycles. |
| **7** | **Code-Enforced Human Approval Gate** | Implemented at the LangGraph engine level using `interrupt()` and `SqliteSaver` checkpoints. The graph safely suspends execution; outbound sending physically requires a cryptographically verified HMAC-SHA256 approval token. |
| **8** | **Proactive Follow-up Tracking** | APScheduler background service monitors extracted task commitments and alert thresholds, surfacing overdue items in the side panel before obligations slip. |
| **9** | **Real-Time Execution Streaming (SSE)** | Transparent side-panel visualization streaming every supervisor decision, tool execution, RAG retry, conflict resolution, and critique score in real-time. |

---

## 🏗️ System Architecture

```
┌────────────────────────────────────────────────────────────────────────┐
│                        CHROME EXTENSION (MV3)                          │
│                                                                        │
│   ┌────────────────────┐   ┌───────────────────┐   ┌───────────────┐   │
│   │ Content Script     │   │ Side Panel UI     │   │ Background SW │   │
│   │ - Gmail DOM hooks  │   │ - Live SSE trace  │   │ - Alarms      │   │
│   │ - Action Badges    │◄──┼─- Approval Gate   │   │ - Routing     │   │
│   │ - Reply Injection  │   │ - Inbox Queue     │   │ - Zero Keys   │   │
│   └─────────▲──────────┘   └─────────▲─────────┘   └───────────────┘   │
└─────────────┼────────────────────────┼─────────────────────────────────┘
              │                        │ HTTP / SSE Stream
┌─────────────┼────────────────────────┼─────────────────────────────────┐
│             ▼                        ▼                                 │
│                        FASTAPI BACKEND (LOCAL)                         │
│                                                                        │
│   ┌────────────────────────────────────────────────────────────────┐   │
│   │ /api/process-stream (SSE) & /api/approve                      │   │
│   └───────────────────────────────┬────────────────────────────────┘   │
│                                   │                                    │
│   ┌───────────────────────────────▼────────────────────────────────┐   │
│   │                LANGGRAPH MULTI-AGENT STATEGRAPH                │   │
│   │                                                                │   │
│   │   [Supervisor] ──► [Triage] ──► [Agentic RAG]                  │   │
│   │                                       │ (retry if < 0.8)       │   │
│   │                                       ▼                        │   │
│   │   [Drafter] ◄── [Conflict Replan] ◄── [Calendar MCP]           │   │
│   │       │                                                        │   │
│   │       ▼                                                        │   │
│   │   [Critic] ──► (Score < 85 & loop < 2) ──► [Drafter]           │   │
│   │       │                                                        │   │
│   │       ▼ (Score >= 85)                                          │   │
│   │   [Approval Gate] ──► interrupt() [Suspends for Human Action]  │   │
│   │       │                                                        │   │
│   │       ▼ (Human Approved + HMAC Token Verified)                 │   │
│   │   [Mailer Tool] ──► Dispatches Email to Gmail / Mock          │   │
│   └────────────────────────────────────────────────────────────────┘   │
│                                   │                                    │
│   ┌───────────────────────────────┴────────────────────────────────┐   │
│   │ DUAL MEMORY & TOOLS                                            │   │
│   │ - ChromaDB (ONNX Embeddings for Email Tone & Corporate Docs)   │   │
│   │ - SQLite (LangGraph Checkpoints & Task Commitment Tracker)     │   │
│   │ - MCP Calendar Simulator & HMAC-SHA256 Mail Dispatcher        │   │
│   └────────────────────────────────────────────────────────────────┘   │
└────────────────────────────────────────────────────────────────────────┘
```

---

## 🚀 Quickstart & One-Click Installation

### 🌐 Live Cloud Deployment
Kairo's production multi-agent backend is live on Render:
- **Cloud Backend API**: `https://kairo-wy6s.onrender.com`
- **Interactive OpenAPI Specification**: `https://kairo-wy6s.onrender.com/docs`
- **Cloud Health Interrogation**: `https://kairo-wy6s.onrender.com/api/health`

---

### 🔑 Google Workspace OAuth & Unverified App Notice

When connecting your Google Workspace account for live Gmail & Google Calendar synchronization:

> [!IMPORTANT]
> **"Google hasn’t verified this app" is Expected & Safe:**
> Because Kairo is an open-source development project requesting sensitive Gmail (`gmail.modify`) and Google Calendar (`calendar`) scopes, Google displays a standard unverified app warning screen on first login.

#### How to Proceed Through the Google Sign-in Screen:
1. Click **`🔑 Connect Google`** in the Kairo extension side panel or options.
2. Choose your Google Account.
3. When you see **"Google hasn’t verified this app"**:
   - Click **`Advanced`** (small link in the bottom-left corner).
   - Click **`Go to kairo-wy6s.onrender.com (unsafe)`** (or your local domain).
   - Check the permission boxes and click **`Continue`**.
4. You will see the green **"✓ Connected to Google"** success confirmation, and your real Gmail messages will automatically sync!

*(Alternative: If you prefer not to connect your personal Google Account, click **⚡ Connect Demo Account (Instant)** to test all 9 multi-agent behaviors instantly using a simulated executive persona).*

---

### ⚡ Option 1: Instant Browser Install (No Cloning Needed!)

Want to run the extension immediately without cloning or installing dependencies?

1. Visit the live deployment website at **[https://kairo-wy6s.onrender.com](https://kairo-wy6s.onrender.com)** (or open `index.html` locally).
2. Click the **"DOWNLOAD EXTENSION PACKAGE [ZIP]"** button to download `kairo-extension.zip`.
3. Unzip `kairo-extension.zip` on your computer (this creates the `kairo-extension` folder).
4. Open Google Chrome and go to `chrome://extensions/`.
5. Toggle **Developer mode** to **ON** in the top-right corner.
6. Click **Load unpacked** in the top-left and select the unzipped `kairo-extension` folder.
7. Open Gmail (`mail.google.com`) or test on the offline demo inbox (`extension/public/demo.html`)! The extension comes pre-configured to connect directly to the live Render cloud backend.

---

### 💻 Option 2: Full Developer & Backend Setup

For running local LLMs (Gemini / Groq), SQLite persistence, and LangGraph multi-agent DAG execution:

#### 1. Prerequisites
- **Python 3.11+**
- **Google Chrome** (or Chromium-based browser)

#### 2. Backend Setup
```bash
# 1. Clone repository
git clone https://github.com/Trideep091/kairo.git
cd kairo

# 2. Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# (Kairo runs 100% offline out-of-the-box with synthetic fixtures! Optional: add GEMINI_API_KEY or GROQ_API_KEY)

# 5. Ingest synthetic fixtures into SQLite & ChromaDB
PYTHONPATH=. python3 backend/scripts/ingest_fixtures.py

# 6. Start the FastAPI server
PYTHONPATH=. python3 backend/app/main.py
```
*The backend starts at `http://127.0.0.1:8000`. Visiting `http://127.0.0.1:8000/` opens the extension download & management page.*

---

### 3. Chrome Extension Installation

You can load either the uncompressed folder or the pre-packaged zip archive:

#### Option A: Load Unpacked (Development)
1. Open Google Chrome and navigate to `chrome://extensions/`.
2. Enable **Developer mode** using the toggle switch in the top-right corner.
3. Click the **Load unpacked** button in the top-left.
4. Select the `kairo/extension` directory from your cloned repository.
5. The **Kairo** extension icon will now appear in your browser toolbar!

#### Option B: Packaged Zip (`kairo-extension.zip`)
1. In the repository root, `kairo-extension.zip` (and `extension.zip`) is ready for distribution.
2. Unzip `kairo-extension.zip` to any folder and load it via **Load unpacked** in `chrome://extensions/`.
3. To rebuild the distribution package and refresh the download webpage anytime:
   ```bash
   python3 backend/scripts/package_extension.py
   ```

---

## 🎬 Judge Demo Walkthrough (The Sarah Jenkins Scenario)

Kairo includes a built-in offline Gmail replica page (`extension/public/demo.html`) so you can evaluate all 9 behaviors without configuring live Google OAuth or risking production inboxes.

### Step-by-Step Demo:
1. Ensure the FastAPI backend is running (`python3 backend/app/main.py`).
2. Open the demo Gmail inbox in Chrome:
   - Navigate to `chrome-extension://<EXTENSION_ID>/public/demo.html` (or open the local file `extension/public/demo.html`).
3. Click on the first email in the inbox: **"Q4 Board Review & Follow-up on Metrics"** from `sarah.jenkins@acmecorp.com`.
4. Notice the **⚡ Open in Kairo** button injected right next to the email subject.
5. Click **⚡ Open in Kairo** or click the Kairo side panel icon.
6. Click **⚡ Run Kairo Autonomous Agent**.

### What You Will Observe in the Live Trace:
- **Supervisor**: Decomposes the email into tasks and plans the dynamic execution DAG.
- **Triage**: Classifies as `HIGH` priority with 2 obligations (present metrics; schedule 30m prep sync).
- **Agentic RAG**: Initial search for *"Sarah board metrics"* achieves `< 0.8` confidence. Automatically triggers a query rewrite to *"Q4 Board Review deck NRR gross margin revenue"* and retrieves verified figures (118% NRR).
- **Calendar MCP**: Detects that Sarah's requested time (Thursday 2:00 PM) conflicts with *"Product Roadmap Review"*. Autonomously counter-proposes Friday 10:00 AM.
- **Drafter & Unslop**: Drafts a concise 3-sentence reply. Strips all AI pleasantries.
- **Critic Reflection**: Evaluates draft, awards **100/100**, and advances to gate.
- **Human Approval Gate**: Graph suspends via LangGraph `interrupt()`. A card appears in the side panel with:
  - Extracted tasks & deadlines
  - Verified RAG context (118% NRR)
  - Calendar conflict alert & alternative slot
  - Editable draft preview
- **Approve & Send**: Click **Approve & Send**. The backend generates an HMAC-SHA256 token, verifies it, executes the send tool, and automatically injects the final response into the Gmail reply box!

---

## 🧪 Comprehensive Automated Test Suite

Every layer of Kairo is backed by regression and integration tests. Run the complete test suite with one command:

```bash
# Run all 8 verification suites
PYTHONPATH=. .venv/bin/python3 backend/tests/verify_phase1.py && \
PYTHONPATH=. .venv/bin/python3 backend/tests/test_extraction_pipeline.py && \
PYTHONPATH=. .venv/bin/python3 backend/tests/test_multi_agent_graph.py && \
PYTHONPATH=. .venv/bin/python3 backend/tests/test_api_stream.py && \
PYTHONPATH=. .venv/bin/python3 backend/tests/test_extension_manifest.py && \
PYTHONPATH=. .venv/bin/python3 backend/tests/test_gmail_dom.py && \
PYTHONPATH=. .venv/bin/python3 backend/tests/test_sidepanel_bundle.py && \
PYTHONPATH=. .venv/bin/python3 backend/tests/test_e2e_demo.py
```

### Test Suite Coverage:

| Test Script | Phase | Verifications Performed |
|---|---|---|
| `verify_phase1.py` | Phase 1 | SQLite schema integrity, ChromaDB ONNX vector storage, and 40-email fixture ingestion. |
| `test_extraction_pipeline.py` | Phase 2 | Pydantic model validation, task extraction, triage classification, and offline fallback. |
| `test_multi_agent_graph.py` | Phase 3 | Full LangGraph StateGraph, RAG query rewrite, calendar conflict replan, critic reflection, and approval interrupt. |
| `test_api_stream.py` | Phase 4 | FastAPI routes (`/api/emails`, `/api/followups`), SSE event format, and cryptographic approval gate endpoint. |
| `test_extension_manifest.py` | Phase 5 | Manifest V3 compliance, icons (16/32/48/128), zero host permissions leakage, CSP security. |
| `test_gmail_dom.py` | Phase 6 | DOM selectors, defensive fallbacks, button injection logic, and priority badge styling. |
| `test_sidepanel_bundle.py` | Phase 7 | Side panel markup, petrol-teal CSS variables, 4 tab controllers, SSE parser, and approval gate UI. |
| `test_e2e_demo.py` | Phase 8 | Complete E2E simulation validating **all 9 core agentic behaviors** end-to-end. |

---

## 🔒 Security & Safety Principles

1. **Physical Approval Gate**: Kairo does not have a "send" button that LLMs can trigger unprompted. The internal `send_approved_email` tool strictly verifies an HMAC-SHA256 token derived from the email ID and draft hash. Attempts to dispatch without a valid token result in a `PermissionError`.
2. **Zero Extension Keys**: The Chrome Extension is an unprivileged client. It stores zero LLM credentials, zero API tokens, and makes no third-party network calls outside localhost.
3. **Local & Zero-Cost**: Designed for privacy and zero cloud cost. Operates with free-tier Gemini 2.0 Flash / Groq Llama-3.3-70B models, local SQLite, and local ChromaDB ONNX vector stores.

---

## 📄 License

Distributed under the MIT License. Built with ❤️ for the Hackathon 2026.
