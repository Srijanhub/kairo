"""
Build and generate the standalone, production-ready Kairo landing website (index.html).
Features:
- Complete feature showcase (all 9 agentic behaviors + privacy + zero-cost architecture)
- High-visibility "Download Now" button with embedded base64 fallback for offline downloads
- Swift, effective, step-by-step model & extension setup guide with 1-click copy commands
- Interactive backend health checker & live demo launcher
"""

import base64
from pathlib import Path

def generate_index_html():
    project_root = Path(__file__).resolve().parent.parent.parent
    zip_path = project_root / "kairo-extension.zip"
    alt_zip_path = project_root / "extension.zip"
    output_html = project_root / "index.html"
    
    target_zip = zip_path if zip_path.exists() else alt_zip_path
    if not target_zip.exists():
        from backend.scripts.package_extension import package_extension
        package_extension()
        target_zip = zip_path if zip_path.exists() else alt_zip_path
        
    with open(target_zip, "rb") as f:
        b64_zip = base64.b64encode(f.read()).decode("utf-8")
        
    zip_size_kb = round(target_zip.stat().st_size / 1024, 1)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>Kairo (カイロ) — Autonomous Email Executive Assistant</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Kairo is an autonomous, multi-agent email executive assistant for Gmail. LangGraph multi-agent DAG, Unslop engine, calendar conflict resolution, and code-enforced approval gate.">
  <link rel="icon" type="image/png" href="extension/icons/icon32.png">
  <style>
    :root {{
      --bg-dark: #051415;
      --bg-surface: #0a2224;
      --bg-card: #0f2e32;
      --bg-card-hover: #143c41;
      --border: #1a454a;
      --border-accent: rgba(45, 212, 191, 0.4);
      --text-main: #f8fafc;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
      --accent-teal: #14b8a6;
      --accent-teal-glow: #2dd4bf;
      --accent-gold: #f59e0b;
      --accent-gold-hover: #fbbf24;
      --accent-gold-glow: rgba(245, 158, 11, 0.25);
      --success: #10b981;
      --radius: 12px;
      --transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    body {{
      background: var(--bg-dark);
      background-image: 
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(20, 184, 166, 0.18), transparent),
        radial-gradient(circle at 10% 80%, rgba(245, 158, 11, 0.08), transparent);
      color: var(--text-main);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
      line-height: 1.6;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }}

    a {{ color: var(--accent-teal-glow); text-decoration: none; transition: var(--transition); }}
    a:hover {{ color: #5eead4; }}

    /* Header */
    header {{
      padding: 16px 32px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid rgba(26, 69, 74, 0.6);
      backdrop-filter: blur(16px);
      position: sticky;
      top: 0;
      z-index: 50;
      background: rgba(5, 20, 21, 0.85);
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}

    .brand-icon {{
      width: 38px;
      height: 38px;
      border-radius: 10px;
      background: linear-gradient(135deg, #0d3b3f, #14b8a6);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      box-shadow: 0 0 20px rgba(45, 212, 191, 0.3);
    }}

    .brand-title {{
      font-size: 20px;
      font-weight: 800;
      letter-spacing: -0.5px;
      color: #fff;
    }}

    .brand-kanji {{
      color: var(--accent-gold);
      font-weight: 400;
      font-size: 15px;
      margin-left: 6px;
    }}

    .nav-links {{
      display: flex;
      align-items: center;
      gap: 20px;
    }}

    .nav-link {{
      color: var(--text-muted);
      font-size: 14px;
      font-weight: 500;
    }}
    .nav-link:hover {{ color: #fff; text-decoration: none; }}

    .btn-header-cta {{
      background: var(--accent-gold);
      color: #051415;
      font-weight: 700;
      font-size: 13px;
      padding: 8px 18px;
      border-radius: 8px;
      box-shadow: 0 0 15px var(--accent-gold-glow);
      transition: var(--transition);
    }}
    .btn-header-cta:hover {{
      background: var(--accent-gold-hover);
      color: #000;
      transform: translateY(-1px);
      text-decoration: none;
    }}

    /* Main Container */
    main {{
      flex: 1;
      max-width: 1100px;
      margin: 0 auto;
      padding: 50px 24px 80px;
      width: 100%;
    }}

    /* Hero Section */
    .hero {{
      text-align: center;
      max-width: 820px;
      margin: 0 auto 50px;
    }}

    .badge-pill {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(245, 158, 11, 0.12);
      border: 1px solid rgba(245, 158, 11, 0.35);
      color: var(--accent-gold);
      font-size: 13px;
      font-weight: 600;
      padding: 6px 16px;
      border-radius: 9999px;
      margin-bottom: 22px;
    }}

    .hero h1 {{
      font-size: 48px;
      line-height: 1.15;
      font-weight: 800;
      letter-spacing: -1.2px;
      margin-bottom: 18px;
      background: linear-gradient(135deg, #ffffff 40%, #cbd5e1 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}

    .hero p {{
      font-size: 18px;
      color: var(--text-muted);
      line-height: 1.6;
      margin-bottom: 34px;
    }}

    /* Hero CTA Card */
    .cta-card {{
      background: linear-gradient(180deg, rgba(15, 46, 50, 0.85) 0%, rgba(10, 34, 36, 0.98) 100%);
      border: 1px solid rgba(45, 212, 191, 0.35);
      box-shadow: 0 25px 50px -12px rgba(0, 0, 0, 0.7), 0 0 50px -10px rgba(20, 184, 166, 0.25);
      border-radius: 20px;
      padding: 36px 30px;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      margin-bottom: 60px;
      position: relative;
      overflow: hidden;
    }}

    .cta-card::before {{
      content: "";
      position: absolute;
      top: 0;
      left: 0;
      right: 0;
      height: 2px;
      background: linear-gradient(90deg, transparent, var(--accent-teal-glow), var(--accent-gold), transparent);
    }}

    .btn-download {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 12px;
      background: linear-gradient(135deg, #f59e0b, #d97706);
      color: #051415;
      font-size: 19px;
      font-weight: 800;
      padding: 16px 42px;
      border-radius: 12px;
      cursor: pointer;
      box-shadow: 0 10px 25px -5px rgba(245, 158, 11, 0.4), inset 0 1px 0 rgba(255, 255, 255, 0.3);
      transition: var(--transition);
      text-decoration: none;
      border: none;
    }}

    .btn-download:hover {{
      transform: translateY(-2px);
      box-shadow: 0 15px 30px -5px rgba(245, 158, 11, 0.55);
      background: linear-gradient(135deg, #fbbf24, #f59e0b);
      color: #000;
      text-decoration: none;
    }}

    .download-meta {{
      display: flex;
      align-items: center;
      gap: 18px;
      margin-top: 14px;
      font-size: 13px;
      color: var(--text-dim);
      flex-wrap: wrap;
      justify-content: center;
    }}

    .download-meta span {{
      display: inline-flex;
      align-items: center;
      gap: 5px;
    }}

    /* Toast Notification */
    #download-toast {{
      display: none;
      margin-top: 18px;
      background: rgba(16, 185, 129, 0.15);
      border: 1px solid rgba(16, 185, 129, 0.4);
      color: #6ee7b7;
      padding: 10px 20px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 600;
      animation: fadeIn 0.3s ease;
    }}

    @keyframes fadeIn {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}

    /* Section Titles */
    .section-title {{
      text-align: center;
      margin-bottom: 36px;
    }}

    .section-title h2 {{
      font-size: 30px;
      font-weight: 800;
      letter-spacing: -0.6px;
      margin-bottom: 8px;
      color: #fff;
    }}

    .section-title p {{
      color: var(--text-muted);
      font-size: 15px;
      max-width: 600px;
      margin: 0 auto;
    }}

    /* Setup Guide Cards (Swift & Effective) */
    .setup-container {{
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: 16px;
      padding: 32px;
      margin-bottom: 70px;
    }}

    .setup-steps {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 20px;
    }}

    .step-box {{
      background: var(--bg-card);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      position: relative;
      display: flex;
      flex-direction: column;
      transition: var(--transition);
    }}

    .step-box:hover {{
      border-color: var(--border-accent);
      background: var(--bg-card-hover);
      transform: translateY(-2px);
    }}

    .step-badge {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      width: 28px;
      height: 28px;
      background: var(--accent-gold);
      color: #051415;
      font-weight: 800;
      border-radius: 6px;
      font-size: 14px;
      margin-bottom: 12px;
    }}

    .step-box h3 {{
      font-size: 16px;
      font-weight: 700;
      color: #fff;
      margin-bottom: 8px;
    }}

    .step-box p {{
      font-size: 13px;
      color: var(--text-muted);
      line-height: 1.5;
      margin-bottom: 14px;
      flex: 1;
    }}

    .cmd-box {{
      background: #041011;
      border: 1px solid #14353a;
      border-radius: 6px;
      padding: 10px 12px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 12px;
      color: var(--accent-teal-glow);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}

    .cmd-text {{
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }}

    .btn-copy {{
      background: rgba(255, 255, 255, 0.08);
      border: 1px solid rgba(255, 255, 255, 0.15);
      color: #cbd5e1;
      padding: 3px 8px;
      border-radius: 4px;
      font-size: 11px;
      font-weight: 600;
      cursor: pointer;
      transition: var(--transition);
    }}
    .btn-copy:hover {{ background: rgba(255, 255, 255, 0.2); color: #fff; }}

    /* Features 9-Grid Showcase */
    .features-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(320px, 1fr));
      gap: 20px;
      margin-bottom: 70px;
    }}

    .feature-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      transition: var(--transition);
      display: flex;
      flex-direction: column;
    }}

    .feature-card:hover {{
      border-color: var(--border-accent);
      background: var(--bg-card);
      transform: translateY(-2px);
    }}

    .feature-header {{
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 12px;
    }}

    .feature-icon {{
      width: 42px;
      height: 42px;
      border-radius: 10px;
      background: rgba(20, 184, 166, 0.15);
      border: 1px solid rgba(20, 184, 166, 0.3);
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 20px;
      flex-shrink: 0;
    }}

    .feature-card h4 {{
      font-size: 16px;
      font-weight: 700;
      color: #fff;
    }}

    .feature-card p {{
      font-size: 13px;
      color: var(--text-muted);
      line-height: 1.5;
    }}

    .feature-tag {{
      margin-top: 14px;
      display: inline-flex;
      align-items: center;
      gap: 4px;
      font-size: 11px;
      font-weight: 600;
      color: var(--accent-teal-glow);
    }}

    /* Live Backend Status Panel */
    .status-panel {{
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: 14px;
      padding: 22px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
      margin-bottom: 60px;
      flex-wrap: wrap;
    }}

    .status-info {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}

    .status-indicator {{
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: var(--accent-gold);
      box-shadow: 0 0 10px var(--accent-gold);
      transition: var(--transition);
    }}

    .status-indicator.online {{
      background: var(--success);
      box-shadow: 0 0 12px var(--success);
    }}

    .status-text h4 {{
      font-size: 15px;
      font-weight: 700;
      color: #fff;
    }}

    .status-text p {{
      font-size: 13px;
      color: var(--text-muted);
    }}

    .status-actions {{
      display: flex;
      gap: 12px;
      align-items: center;
    }}

    .btn-secondary {{
      padding: 9px 18px;
      border-radius: 8px;
      font-size: 13px;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--bg-card);
      color: var(--text-main);
      cursor: pointer;
      transition: var(--transition);
      display: inline-flex;
      align-items: center;
      gap: 8px;
      text-decoration: none;
    }}

    .btn-secondary:hover {{
      border-color: var(--accent-teal-glow);
      color: #fff;
      text-decoration: none;
    }}

    /* Footer */
    footer {{
      border-top: 1px solid var(--border);
      padding: 30px 24px;
      text-align: center;
      font-size: 13px;
      color: var(--text-dim);
      background: #030d0e;
    }}

    @media (max-width: 768px) {{
      .hero h1 {{ font-size: 34px; }}
      .cta-card {{ padding: 24px 16px; }}
      .btn-download {{ width: 100%; font-size: 17px; }}
      .nav-links {{ display: none; }}
      .status-panel {{ flex-direction: column; align-items: flex-start; }}
    }}
  </style>
</head>
<body>

  <!-- Header -->
  <header>
    <div class="brand">
      <div class="brand-icon">⚡</div>
      <div>
        <span class="brand-title">Kairo</span>
        <span class="brand-kanji">カイロ</span>
      </div>
    </div>
    <div class="nav-links">
      <a href="#features" class="nav-link">Features</a>
      <a href="#setup" class="nav-link">Quick Setup</a>
      <a href="#status" class="nav-link">System Status</a>
      <a href="#download" class="btn-header-cta">Download Extension</a>
    </div>
  </header>

  <!-- Main Content -->
  <main>
    <!-- Hero Section -->
    <section class="hero" id="download">
      <div class="badge-pill">⚡ Hackathon 2026 • Autonomous Email Executive Assistant</div>
      <h1>Acts at the Right Moment.</h1>
      <p>
        Inbox Zero without the cognitive overload. Kairo decomposes complex requests, retrieves company context, resolves meeting conflicts, sanitizes AI cliches, and <strong>strictly requires your approval before sending anything</strong>.
      </p>

      <!-- Primary Download CTA Card -->
      <div class="cta-card">
        <a id="btn-download" href="kairo-extension.zip" download="kairo-extension.zip" class="btn-download">
          <span>📥 Download Kairo Extension (.zip)</span>
        </a>

        <div class="download-meta">
          <span>📦 Size: {zip_size_kb} KB</span>
          <span>🛡️ Manifest V3 Compliant</span>
          <span>⚡ Chrome, Edge, Brave & Arc</span>
          <span>🔒 Zero Extension Keys</span>
        </div>

        <div id="download-toast">
          ✓ Download initiated! Follow the quick 3-step setup guide below.
        </div>
      </div>
    </section>

    <!-- Swift & Effective Setup Guide -->
    <section class="section-title" id="setup">
      <h2>Swift & Effective Setup (Under 2 Minutes)</h2>
      <p>Zero complicated config. Follow these 3 simple steps to get Kairo running in your browser:</p>
    </section>

    <div class="setup-container">
      <div class="setup-steps">
        <!-- Step 1 -->
        <div class="step-box">
          <div class="step-badge">1</div>
          <h3>Unzip the Extension</h3>
          <p>Extract your downloaded <strong>kairo-extension.zip</strong> into a local folder.</p>
          <div class="cmd-box">
            <span class="cmd-text">unzip kairo-extension.zip</span>
            <button class="btn-copy" onclick="copyText('unzip kairo-extension.zip', this)">Copy</button>
          </div>
        </div>

        <!-- Step 2 -->
        <div class="step-box">
          <div class="step-badge">2</div>
          <h3>Load into Chrome</h3>
          <p>Go to <code>chrome://extensions</code>, turn on <strong>Developer mode</strong> (top-right), and click <strong>Load unpacked</strong>.</p>
          <div class="cmd-box">
            <span class="cmd-text">chrome://extensions</span>
            <button class="btn-copy" onclick="copyText('chrome://extensions', this)">Copy</button>
          </div>
        </div>

        <!-- Step 3 -->
        <div class="step-box">
          <div class="step-badge">3</div>
          <h3>Run Backend (1 Command)</h3>
          <p>Start the local FastAPI LangGraph multi-agent server in your terminal:</p>
          <div class="cmd-box">
            <span class="cmd-text">python3 backend/app/main.py</span>
            <button class="btn-copy" onclick="copyText('python3 backend/app/main.py', this)">Copy</button>
          </div>
        </div>
      </div>

      <div style="margin-top: 24px; text-align: center; font-size: 13px; color: var(--text-muted);">
        💡 <strong>Tip:</strong> Kairo runs 100% offline out-of-the-box with synthetic fixtures. To use live Google sync, click <strong>"🔑 Connect Google"</strong> inside the side panel!
      </div>
    </div>

    <!-- Live Backend Status Panel -->
    <div class="status-panel" id="status">
      <div class="status-info">
        <div id="status-indicator" class="status-indicator"></div>
        <div class="status-text">
          <h4 id="status-heading">Checking Local Backend...</h4>
          <p id="status-subtext">Connecting to http://127.0.0.1:8000/api/health</p>
        </div>
      </div>
      <div class="status-actions">
        <a href="extension/public/demo.html" class="btn-secondary" id="demo-link" target="_blank">
          <span>🚀 Launch Offline Demo Inbox</span>
        </a>
        <button class="btn-secondary" onclick="checkBackendHealth()">
          <span>🔄 Re-check Status</span>
        </button>
      </div>
    </div>

    <!-- Features Section (All 9 Agentic Behaviors) -->
    <section class="section-title" id="features">
      <h2>The 9 Autonomous Agentic Capabilities Inside</h2>
      <p>Engineered for high-performing executives who need deep intelligence, natural tone, and absolute safety.</p>
    </section>

    <div class="features-grid">
      <!-- 1 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">🧭</div>
          <h4>1. Dynamic DAG Planning</h4>
        </div>
        <p>Supervisor agent classifies email complexity. Cold spam and newsletters bypass heavy processing; multi-request inquiries generate dynamic LangGraph execution paths.</p>
        <span class="feature-tag">✓ LangGraph Supervisor</span>
      </div>

      <!-- 2 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">📋</div>
          <h4>2. Task & Deadline Extraction</h4>
        </div>
        <p>Decomposes multi-request emails into atomic tracked action items with ISO-8601 normalized deadlines categorized by owner (user vs sender).</p>
        <span class="feature-tag">✓ Pydantic Extraction Engine</span>
      </div>

      <!-- 3 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">🔍</div>
          <h4>3. Agentic RAG with Self-Correction</h4>
        </div>
        <p>Queries local ChromaDB for company policies and past thread tone. If retrieval similarity falls below 0.8, it autonomously rewrites the query with domain keywords and retries.</p>
        <span class="feature-tag">✓ Local ChromaDB ONNX</span>
      </div>

      <!-- 4 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">📅</div>
          <h4>4. MCP Calendar Conflict Resolution</h4>
        </div>
        <p>Standardized calendar tool checks candidate meeting slots. If a conflict is detected, the agent autonomously flags it, re-plans, and counter-proposes verified open availability.</p>
        <span class="feature-tag">✓ MCP Tool Standard</span>
      </div>

      <!-- 5 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">✨</div>
          <h4>5. Natural Voice (Unslop Engine)</h4>
        </div>
        <p>Powered by anti-slop guidelines. Strictly bans generic AI filler ("I hope this finds you well", "delighted to assist", "furthermore"). Enforces concise 2-4 sentence executive replies.</p>
        <span class="feature-tag">✓ heydamir/unslop Engine</span>
      </div>

      <!-- 6 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">🔄</div>
          <h4>6. Critic Reflection Loop (Capped at 2)</h4>
        </div>
        <p>A dedicated Critic agent scores drafts across a 4-point rubric (brevity, authenticity, factual accuracy, no false commitments), looping back to Drafter until reaching >= 85.</p>
        <span class="feature-tag">✓ Hard 2-Round Cap</span>
      </div>

      <!-- 7 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">🛡️</div>
          <h4>7. Code-Enforced Human Approval Gate</h4>
        </div>
        <p>Never dispatches without your sign-off. Uses LangGraph interrupt() checkpoints; the send tool physically halts without an HMAC-SHA256 token matching the draft hash.</p>
        <span class="feature-tag">✓ Cryptographic HMAC Gate</span>
      </div>

      <!-- 8 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">⏰</div>
          <h4>8. Proactive Follow-up Tracking</h4>
        </div>
        <p>APScheduler background engine monitors extracted obligations and alert thresholds, surfacing overdue items in the side panel before critical deadlines slip.</p>
        <span class="feature-tag">✓ Background Scheduler</span>
      </div>

      <!-- 9 -->
      <div class="feature-card">
        <div class="feature-header">
          <div class="feature-icon">⚡</div>
          <h4>9. Real-Time Streaming UI (SSE)</h4>
        </div>
        <p>Watch supervisor decisions, tool executions, RAG rewrites, and critique scores stream live in real-time inside the Chrome Extension side panel.</p>
        <span class="feature-tag">✓ Server-Sent Events</span>
      </div>
    </div>
  </main>

  <!-- Footer -->
  <footer>
    <p>Kairo (カイロ) — Autonomous Email Executive Assistant. Licensed under MIT.</p>
    <p style="margin-top: 6px; color: #475569;">Engineered with LangGraph, FastAPI, ChromaDB, and Chrome Manifest V3.</p>
  </footer>

  <script>
    // Embedded Extension ZIP Base64 for guaranteed offline download fallback
    const EXTENSION_B64 = "{b64_zip}";

    const downloadBtn = document.getElementById("btn-download");
    const downloadToast = document.getElementById("download-toast");

    downloadBtn.addEventListener("click", function(e) {{
      downloadToast.style.display = "block";
      // Smooth scroll to setup guide
      setTimeout(() => {{
        const setupSec = document.getElementById("setup");
        if (setupSec) setupSec.scrollIntoView({{ behavior: "smooth" }});
      }}, 800);

      if (window.location.protocol === "file:") {{
        e.preventDefault();
        triggerBase64Download();
      }}
    }});

    function triggerBase64Download() {{
      try {{
        const byteCharacters = atob(EXTENSION_B64);
        const byteNumbers = new Array(byteCharacters.length);
        for (let i = 0; i < byteCharacters.length; i++) {{
          byteNumbers[i] = byteCharacters.charCodeAt(i);
        }}
        const byteArray = new Uint8Array(byteNumbers);
        const blob = new Blob([byteArray], {{ type: "application/zip" }});
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = "kairo-extension.zip";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
      }} catch (err) {{
        console.error("Download error:", err);
      }}
    }}

    function copyText(text, btnElement) {{
      navigator.clipboard.writeText(text).then(() => {{
        const original = btnElement.innerText;
        btnElement.innerText = "✓ Copied!";
        setTimeout(() => {{ btnElement.innerText = original; }}, 2000);
      }}).catch(() => {{
        alert("Copied: " + text);
      }});
    }}

    // Check Backend Health
    async function checkBackendHealth() {{
      const indicator = document.getElementById("status-indicator");
      const heading = document.getElementById("status-heading");
      const subtext = document.getElementById("status-subtext");
      const demoLink = document.getElementById("demo-link");

      heading.innerText = "Checking backend...";
      subtext.innerText = "Connecting to http://127.0.0.1:8000/api/health";

      if (window.location.protocol === "file:") {{
        demoLink.href = "extension/public/demo.html";
      }}

      try {{
        const res = await fetch("http://127.0.0.1:8000/api/health", {{ cache: "no-store" }});
        if (res.ok) {{
          const data = await res.json();
          indicator.className = "status-indicator online";
          heading.innerText = "Local Backend Active (http://127.0.0.1:8000)";
          subtext.innerText = `Models: ${{data.models.primary}} (Primary), ${{data.models.fast}} (Fast). LangGraph engine online.`;
          return;
        }}
      }} catch (e) {{
        // Backend not running
      }}

      indicator.className = "status-indicator";
      heading.innerText = "Local Backend Offline (Optional)";
      subtext.innerText = "Run: python3 backend/app/main.py to activate live agent loops, or test extension in offline demo mode.";
    }}

    checkBackendHealth();
  </script>
</body>
</html>
"""
    output_html.write_text(html_content, encoding="utf-8")
    print(f"Generated {output_html} ({len(html_content)} bytes).")

if __name__ == "__main__":
    generate_index_html()
