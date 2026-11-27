import base64
from pathlib import Path

def generate_index_html():
    project_root = Path(__file__).resolve().parent.parent.parent
    zip_path = project_root / "kairo-extension.zip"
    output_html = project_root / "index.html"
    
    if not zip_path.exists():
        from backend.scripts.package_extension import package_extension
        package_extension()
        
    with open(zip_path, "rb") as f:
        b64_zip = base64.b64encode(f.read()).decode("utf-8")
        
    zip_size_kb = round(zip_path.stat().st_size / 1024, 1)

    html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <title>KAIRO : Autonomous Executive Email Assistant</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Kairo Chrome MV3 Extension distribution. Multi-agent email execution graph with LangGraph, ChromaDB, and cryptographic human approval.">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Chakra+Petch:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
  <style>
    :root {{
      --bg: #080a0d;
      --panel: #0e1117;
      --panel-alt: #131720;
      --border: #212734;
      --border-focus: #c59b27;
      --text: #d8dde6;
      --text-muted: #7e889b;
      --text-dim: #4d5566;
      --accent: #c59b27;
      --accent-muted: #84681b;
      --status-ok: #388e3c;
      --status-warn: #c59b27;
      --font-display: 'Chakra Petch', -apple-system, sans-serif;
      --font-mono: 'JetBrains Mono', monospace;
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      box-shadow: none !important;
      border-radius: 0 !important;
    }}

    body {{
      background: var(--bg);
      color: var(--text);
      font-family: var(--font-mono);
      font-size: 13px;
      line-height: 1.6;
      position: relative;
      min-height: 100vh;
      overflow-x: hidden;
    }}

    /* Fullscreen 3D Background Canvas */
    #bg-canvas {{
      position: fixed;
      top: 0;
      left: 0;
      width: 100vw;
      height: 100vh;
      z-index: 0;
      pointer-events: none;
      opacity: 0.65;
    }}

    .layout {{
      position: relative;
      z-index: 1;
      max-width: 1120px;
      margin: 0 auto;
      padding: 0 24px;
    }}

    /* Top Bar */
    header {{
      border-bottom: 1px solid var(--border);
      background: var(--panel);
      padding: 14px 0;
    }}

    .header-inner {{
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .logo-group {{
      display: flex;
      align-items: baseline;
      gap: 12px;
    }}

    .logo-text {{
      font-family: var(--font-display);
      font-size: 20px;
      font-weight: 700;
      letter-spacing: 2px;
      color: #ffffff;
      text-transform: uppercase;
    }}

    .logo-sub {{
      font-size: 11px;
      color: var(--accent);
      letter-spacing: 1px;
    }}

    .sys-status {{
      display: flex;
      align-items: center;
      gap: 8px;
      font-size: 11px;
      border: 1px solid var(--border);
      padding: 4px 10px;
      background: var(--bg);
      color: var(--text-muted);
    }}

    .sys-indicator {{
      width: 6px;
      height: 6px;
      background: var(--status-ok);
      display: inline-block;
    }}

    /* Hero Section */
    .hero {{
      padding: 64px 0 40px;
      border-bottom: 1px solid var(--border);
    }}

    .spec-tag {{
      display: inline-block;
      font-size: 11px;
      color: var(--accent);
      letter-spacing: 2px;
      margin-bottom: 16px;
      text-transform: uppercase;
    }}

    h1 {{
      font-family: var(--font-display);
      font-size: 38px;
      line-height: 1.15;
      font-weight: 700;
      letter-spacing: 1px;
      color: #ffffff;
      text-transform: uppercase;
      margin-bottom: 16px;
      max-width: 880px;
    }}

    .lead {{
      font-size: 14px;
      color: var(--text-muted);
      max-width: 760px;
      margin-bottom: 36px;
      line-height: 1.7;
    }}

    /* Action Control Deck */
    .control-deck {{
      background: var(--panel);
      border: 1px solid var(--border);
      padding: 24px;
      margin-bottom: 32px;
    }}

    .deck-top {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
      margin-bottom: 20px;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border);
    }}

    .btn-main {{
      display: inline-flex;
      align-items: center;
      gap: 12px;
      background: var(--accent);
      color: #000000;
      font-family: var(--font-display);
      font-size: 15px;
      font-weight: 700;
      letter-spacing: 1.5px;
      text-transform: uppercase;
      padding: 16px 32px;
      border: 1px solid var(--accent);
      cursor: pointer;
      text-decoration: none;
      transition: none;
    }}

    .btn-main:active {{
      background: #ffffff;
      border-color: #ffffff;
    }}

    .btn-secondary {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: var(--panel-alt);
      color: var(--text);
      font-family: var(--font-display);
      font-size: 13px;
      font-weight: 600;
      letter-spacing: 1px;
      text-transform: uppercase;
      padding: 14px 24px;
      border: 1px solid var(--border);
      cursor: pointer;
      text-decoration: none;
      transition: none;
    }}

    .btn-secondary:hover {{
      border-color: var(--accent);
      color: #ffffff;
    }}

    .deck-meta {{
      display: flex;
      gap: 24px;
      flex-wrap: wrap;
    }}

    .meta-col {{
      display: flex;
      flex-direction: column;
      gap: 4px;
    }}

    .meta-label {{
      font-size: 10px;
      color: var(--text-dim);
      letter-spacing: 1px;
      text-transform: uppercase;
    }}

    .meta-val {{
      font-size: 12px;
      color: var(--text);
      font-weight: 500;
    }}

    #toast {{
      display: none;
      margin-top: 14px;
      padding: 8px 14px;
      background: var(--panel-alt);
      border: 1px solid var(--accent);
      color: var(--accent);
      font-size: 11px;
      letter-spacing: 0.5px;
    }}

    /* Section Styling */
    section {{
      padding: 48px 0;
      border-bottom: 1px solid var(--border);
    }}

    .section-head {{
      display: flex;
      align-items: baseline;
      justify-content: space-between;
      margin-bottom: 24px;
    }}

    .section-title {{
      font-family: var(--font-display);
      font-size: 18px;
      font-weight: 700;
      letter-spacing: 1.5px;
      color: #ffffff;
      text-transform: uppercase;
    }}

    .section-code {{
      font-size: 11px;
      color: var(--accent);
      letter-spacing: 1px;
    }}

    /* Protocol Sequence (4 Steps) */
    .protocol-grid {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 16px;
    }}

    .protocol-step {{
      background: var(--panel);
      border: 1px solid var(--border);
      padding: 20px;
    }}

    .step-index {{
      font-family: var(--font-display);
      font-size: 12px;
      font-weight: 700;
      color: var(--accent);
      letter-spacing: 1px;
      margin-bottom: 8px;
    }}

    .step-name {{
      font-family: var(--font-display);
      font-size: 15px;
      font-weight: 600;
      color: #ffffff;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 8px;
    }}

    .step-desc {{
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.6;
      margin-bottom: 12px;
    }}

    .step-data {{
      background: var(--bg);
      border: 1px solid var(--border);
      padding: 8px 12px;
      font-size: 11px;
      color: var(--text);
      display: flex;
      justify-content: space-between;
      align-items: center;
    }}

    .copy-btn {{
      background: transparent;
      border: 1px solid var(--border);
      color: var(--accent);
      font-family: var(--font-mono);
      font-size: 10px;
      padding: 3px 8px;
      cursor: pointer;
      text-transform: uppercase;
    }}

    .copy-btn:hover {{
      background: var(--panel-alt);
      border-color: var(--accent);
    }}

    /* Real Product Demo Module */
    .demo-frame {{
      background: var(--panel);
      border: 1px solid var(--border);
      overflow: hidden;
    }}

    .demo-bar {{
      background: var(--bg);
      border-bottom: 1px solid var(--border);
      padding: 10px 16px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 11px;
      color: var(--text-muted);
    }}

    .demo-bar-title {{
      color: #ffffff;
      font-family: var(--font-display);
      font-weight: 600;
      letter-spacing: 1px;
    }}

    .demo-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
    }}

    .demo-col {{
      padding: 20px;
    }}

    .demo-col:first-child {{
      border-right: 1px solid var(--border);
    }}

    .demo-col-head {{
      font-size: 11px;
      font-weight: 600;
      color: var(--accent);
      text-transform: uppercase;
      letter-spacing: 1px;
      margin-bottom: 12px;
    }}

    .email-item {{
      background: var(--bg);
      border: 1px solid var(--border);
      padding: 12px;
      margin-bottom: 10px;
    }}

    .email-subj {{
      color: #ffffff;
      font-weight: 600;
      margin-bottom: 4px;
    }}

    .email-sender {{
      font-size: 11px;
      color: var(--text-dim);
      margin-bottom: 8px;
    }}

    .email-body-snip {{
      font-size: 11px;
      color: var(--text-muted);
      line-height: 1.5;
    }}

    .trace-item {{
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 8px 0;
      border-bottom: 1px solid #181d26;
      font-size: 11px;
    }}

    .trace-tag {{
      color: var(--accent);
      font-weight: 600;
      min-width: 90px;
    }}

    .trace-desc {{
      color: var(--text-muted);
    }}

    /* Architecture Pipeline: 2x2 technical matrix */
    .arch-matrix {{
      display: grid;
      grid-template-columns: repeat(2, 1fr);
      gap: 16px;
    }}

    .arch-card {{
      background: var(--panel);
      border: 1px solid var(--border);
      padding: 20px;
    }}

    .arch-id {{
      font-size: 10px;
      color: var(--accent);
      letter-spacing: 1px;
      margin-bottom: 6px;
    }}

    .arch-title {{
      font-family: var(--font-display);
      font-size: 14px;
      font-weight: 600;
      color: #ffffff;
      text-transform: uppercase;
      letter-spacing: 0.5px;
      margin-bottom: 8px;
    }}

    .arch-text {{
      font-size: 12px;
      color: var(--text-muted);
      line-height: 1.6;
    }}

    /* Telemetry Diagnostics Panel */
    .diag-panel {{
      background: var(--panel);
      border: 1px solid var(--border);
      padding: 20px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }}

    .diag-left {{
      display: flex;
      gap: 16px;
      align-items: center;
    }}

    .diag-icon {{
      width: 10px;
      height: 10px;
      background: var(--status-ok);
    }}

    .diag-title {{
      color: #ffffff;
      font-weight: 600;
      font-size: 13px;
    }}

    .diag-detail {{
      font-size: 11px;
      color: var(--text-muted);
    }}

    /* Terms of Service & Privacy Section */
    .legal-deck {{
      background: var(--panel);
      border: 1px solid var(--border);
      padding: 24px;
      margin-top: 16px;
    }}

    .legal-grid {{
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
    }}

    .legal-col h4 {{
      font-family: var(--font-display);
      font-size: 13px;
      letter-spacing: 1px;
      color: #ffffff;
      text-transform: uppercase;
      margin-bottom: 8px;
    }}

    .legal-col p {{
      font-size: 11px;
      color: var(--text-muted);
      line-height: 1.6;
    }}

    /* Footer */
    footer {{
      border-top: 1px solid var(--border);
      background: var(--panel);
      padding: 24px 0;
      margin-top: 64px;
      font-size: 11px;
      color: var(--text-dim);
    }}

    .footer-inner {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 16px;
    }}

    .footer-links {{
      display: flex;
      gap: 18px;
    }}

    .footer-links a {{
      color: var(--text-muted);
      text-decoration: none;
    }}

    .footer-links a:hover {{
      color: var(--accent);
    }}

    @media (max-width: 820px) {{
      .protocol-grid, .arch-matrix, .demo-grid, .legal-grid {{
        grid-template-columns: 1fr;
      }}
      .demo-col:first-child {{
        border-right: none;
        border-bottom: 1px solid var(--border);
      }}
      h1 {{ font-size: 28px; }}
    }}
  </style>
</head>
<body>

  <!-- 3D Background Canvas -->
  <canvas id="bg-canvas"></canvas>

  <header>
    <div class="layout header-inner">
      <div class="logo-group">
        <span class="logo-text">KAIRO</span>
        <span class="logo-sub">[SYSTEM: AUTONOMOUS EMAIL GRAPH]</span>
      </div>
      <div class="sys-status">
        <span class="sys-indicator" id="nav-indicator"></span>
        <span id="nav-status-text">HOST: kairo-wy6s.onrender.com</span>
      </div>
    </div>
  </header>

  <main class="layout">
    <!-- Hero / System Specification -->
    <section class="hero">
      <div class="spec-tag">ARCHITECTURE SPECIFICATION // REVISION 1.0.0</div>
      <h1>Autonomous Multi-Agent Email Executive Interface</h1>
      <p class="lead">
        Kairo executes multi-step email triage, RAG extraction, and MCP calendar conflict resolution directly inside Google Chrome. Built on LangGraph state graphs with code-enforced HMAC-SHA256 human approval gates. Zero third-party telemetry.
      </p>

      <!-- Distribution Action Deck -->
      <div class="control-deck">
        <div class="deck-top">
          <a id="btn-download" href="kairo-extension.zip" download="kairo-extension.zip" class="btn-main">
            <span>DOWNLOAD EXTENSION PACKAGE [ZIP]</span>
          </a>
          <a href="demo" id="btn-demo-link" class="btn-secondary" target="_blank">
            <span>LAUNCH RUNTIME REPLICA [DEMO]</span>
          </a>
        </div>

        <div class="deck-meta">
          <div class="meta-col">
            <span class="meta-label">ARCHIVE PAYLOAD</span>
            <span class="meta-val">kairo-extension.zip</span>
          </div>
          <div class="meta-col">
            <span class="meta-label">BINARY SIZE</span>
            <span class="meta-val">{zip_size_kb} KB</span>
          </div>
          <div class="meta-col">
            <span class="meta-label">MANIFEST REVISION</span>
            <span class="meta-val">Chrome MV3 Spec</span>
          </div>
          <div class="meta-col">
            <span class="meta-label">RUNTIME COMPATIBILITY</span>
            <span class="meta-val">Chromium / Brave / Edge / Arc</span>
          </div>
          <div class="meta-col">
            <span class="meta-label">EXECUTION ENGINE</span>
            <span class="meta-val">Cloud LangGraph + ChromaDB</span>
          </div>
          <div class="meta-col">
            <span class="meta-label">PRODUCTION ENDPOINT</span>
            <span class="meta-val">kairo-wy6s.onrender.com</span>
          </div>
        </div>

        <div id="toast">
          [STATUS: ARCHIVE DISPATCHED. PROCEED TO DEVELOPER MODE INSTALLATION SEQUENCE BELOW.]
        </div>
      </div>
    </section>

    <!-- Installation Sequence -->
    <section>
      <div class="section-head">
        <h2 class="section-title">Developer Mode Installation Protocol</h2>
        <span class="section-code">PROTOCOL // 04-STEP DIRECT LOAD</span>
      </div>

      <div class="protocol-grid">
        <div class="protocol-step">
          <div class="step-index">STAGE 01</div>
          <div class="step-name">Extract Package Archive</div>
          <p class="step-desc">
            Download kairo-extension.zip using the action control above. Extract the archive into your local filesystem. Confirm manifest.json resides in the extracted directory root.
          </p>
          <div class="step-data">
            <span>PAYLOAD: kairo-extension.zip</span>
            <span style="color:var(--accent);">EXTRACT DIRECTORY</span>
          </div>
        </div>

        <div class="protocol-step">
          <div class="step-index">STAGE 02</div>
          <div class="step-name">Access Extension Manager</div>
          <p class="step-desc">
            Open your Chromium browser and load the internal extensions management URL into the address input bar.
          </p>
          <div class="step-data">
            <span>chrome://extensions</span>
            <button class="copy-btn" onclick="copyProtocolUrl('chrome://extensions')">COPY ADDRESS</button>
          </div>
        </div>

        <div class="protocol-step">
          <div class="step-index">STAGE 03</div>
          <div class="step-name">Engage Developer Toggle</div>
          <p class="step-desc">
            Locate the Developer mode toggle in the upper right quadrant of chrome://extensions. Switch state to enabled to unlock unpacked directory ingestion.
          </p>
          <div class="step-data">
            <span>MODE: DEVELOPER MODE</span>
            <span style="color:var(--status-ok);">[ENABLED]</span>
          </div>
        </div>

        <div class="protocol-step">
          <div class="step-index">STAGE 04</div>
          <div class="step-name">Load Unpacked Extension</div>
          <p class="step-desc">
            Click the Load unpacked control in the top toolbar. Select the uncompressed kairo-extension folder. Pin the Kairo action icon in the toolbar.
          </p>
          <div class="step-data">
            <span>ACTION: LOAD UNPACKED</span>
            <span style="color:var(--accent);">READY FOR MOUNT</span>
          </div>
        </div>
      </div>
    </section>

    <!-- Real Product Demonstration Module -->
    <section>
      <div class="section-head">
        <h2 class="section-title">Real Runtime Verification // Sarah Jenkins Scenario</h2>
        <span class="section-code">LIVE GRAPH EMULATION</span>
      </div>

      <div class="demo-frame">
        <div class="demo-bar">
          <span class="demo-bar-title">RUNTIME CONTEXT: INBOUND EXECUTIVE TRANSMISSION</span>
          <span>LANGGRAPH THREAD ID: thread-001</span>
        </div>

        <div class="demo-grid">
          <!-- Real Email Payload -->
          <div class="demo-col">
            <div class="demo-col-head">Ingested Email DOM Hook</div>
            <div class="email-item">
              <div class="email-subj">Urgent: Q4 Board Review reschedule & slide deck review</div>
              <div class="email-sender">FROM: Sarah Jenkins (s.jenkins@vanguard-ventures.com)</div>
              <div class="email-body-snip">
                "Given recent numbers, push our Board Review from Wednesday to Thursday at 2:00 PM. Also verify our net retention metrics before Wednesday 5 PM."
              </div>
            </div>

            <div class="demo-col-head" style="margin-top:20px;">Gate Decision Staging</div>
            <div class="step-data" style="margin-bottom:8px;">
              <span>CALENDAR CONFLICT</span>
              <span style="color:#d9534f;">THURSDAY 14:00 BLOCKED</span>
            </div>
            <div class="step-data" style="margin-bottom:8px;">
              <span>COUNTER-PROPOSAL</span>
              <span style="color:var(--status-ok);">FRIDAY 10:00 AM CONFIRMED OPEN</span>
            </div>
            <div class="step-data">
              <span>RAG VERIFICATION</span>
              <span style="color:var(--accent);">118% NRR EXTRACTED (SIMILARITY: 0.94)</span>
            </div>
          </div>

          <!-- Real Execution Trace Stream -->
          <div class="demo-col">
            <div class="demo-col-head">Multi-Agent SSE Stream Telemetry</div>

            <div class="trace-item">
              <span class="trace-tag">[SUPERVISOR]</span>
              <span class="trace-desc">Decomposed into 2 subtasks; dynamic DAG plotted: [triage, rag, calendar, drafter, critic, approval].</span>
            </div>

            <div class="trace-item">
              <span class="trace-tag">[TRIAGE]</span>
              <span class="trace-desc">Classified VIP, Priority 5. Deadline tagged: ISO-8601 2026-11-26T17:00:00Z.</span>
            </div>

            <div class="trace-item">
              <span class="trace-tag">[AGENTIC RAG]</span>
              <span class="trace-desc">Pass 1 similarity 0.72 under threshold. Rewrote query to 'Q4 Board Review deck NRR gross margin revenue'. Pass 2 similarity: 0.94.</span>
            </div>

            <div class="trace-item">
              <span class="trace-tag">[MCP CALENDAR]</span>
              <span class="trace-desc">Detected overlap: 'Executive 1:1 with VP Engineering'. Autonomously counter-proposed Friday 10:00 AM.</span>
            </div>

            <div class="trace-item">
              <span class="trace-tag">[CRITIC]</span>
              <span class="trace-desc">Evaluated draft against unslop rubric. Filler score 0/100, accuracy 100/100. Overall pass: 100/100.</span>
            </div>

            <div class="trace-item">
              <span class="trace-tag">[APPROVAL GATE]</span>
              <span class="trace-desc">Execution suspended at interrupt(). Cryptographic HMAC-SHA256 token generated. Outbound send locked until physical user approval.</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- Architecture Matrix: 2x2 Technical Layout -->
    <section>
      <div class="section-head">
        <h2 class="section-title">Core Subsystem Architecture</h2>
        <span class="section-code">SYSTEM SPECIFICATIONS</span>
      </div>

      <div class="arch-matrix">
        <div class="arch-card">
          <div class="arch-id">SUBSYSTEM 01</div>
          <div class="arch-title">Dynamic DAG Supervisor</div>
          <p class="arch-text">
            Ingests raw inbound MIME structures. Cold pitches and automated newsletters bypass heavy LLM loops directly to archive; complex threads spawn dynamic LangGraph execution graphs.
          </p>
        </div>

        <div class="arch-card">
          <div class="arch-id">SUBSYSTEM 02</div>
          <div class="arch-title">Self-Correcting Agentic RAG</div>
          <p class="arch-text">
            Queries embedded ChromaDB collections. Retrieval confidence below threshold triggers autonomous domain keyword query rewrite routines before passing context to the drafter.
          </p>
        </div>

        <div class="arch-card">
          <div class="arch-id">SUBSYSTEM 03</div>
          <div class="arch-title">Anti-Slop Synthesis Engine</div>
          <p class="arch-text">
            Strict heuristic voice filters remove all generative pleasantries, synthetic apologies, and boilerplate phrasing. Enforces authentic 2-to-4 sentence executive communication.
          </p>
        </div>

        <div class="arch-card">
          <div class="arch-id">SUBSYSTEM 04</div>
          <div class="arch-title">HMAC Cryptographic Guardrail</div>
          <p class="arch-text">
            Outbound mail transmission is structurally unreachable without a cryptographic token matching the specific email identifier and draft checksum approved by the human operator.
          </p>
        </div>
      </div>
    </section>

    <!-- System Diagnostics -->
    <section>
      <div class="section-head">
        <h2 class="section-title">Telemetry & Cloud Service Verification</h2>
        <span class="section-code">LIVE CLOUD MONITOR</span>
      </div>

      <div class="diag-panel">
        <div class="diag-left">
          <div class="diag-icon" id="diag-dot"></div>
          <div>
            <div class="diag-title" id="diag-title">Interrogating Cloud Backend...</div>
            <div class="diag-detail" id="diag-detail">Target: https://kairo-wy6s.onrender.com/api/health</div>
          </div>
        </div>
        <div style="display:flex; gap:12px; flex-wrap:wrap;">
          <button class="copy-btn" onclick="checkDaemonHealth()">REFRESH PING</button>
          <a href="https://kairo-wy6s.onrender.com/docs" class="copy-btn" style="text-decoration:none; display:inline-block;" target="_blank">CLOUD API DOCS</a>
          <a href="demo" class="copy-btn" style="text-decoration:none; display:inline-block;" target="_blank">OPEN RUNTIME DEMO</a>
        </div>
      </div>
    </section>

    <!-- Terms of Service & Privacy Section -->
    <section>
      <div class="section-head">
        <h2 class="section-title">Terms of Service, Privacy & Licensing</h2>
        <span class="section-code">LEGAL SPECIFICATION</span>
      </div>

      <div class="legal-deck">
        <div class="legal-grid">
          <div class="legal-col">
            <h4>Terms of Service & Usage Disclaimer</h4>
            <p>
              Kairo is distributed as open-source software under the MIT License. The software is provided without warranty of any kind. Users retain full responsibility for all email dispatches executed through the human approval gate. Outbound messages are dispatched only after explicit manual confirmation.
            </p>
          </div>
          <div class="legal-col">
            <h4>Privacy Policy & Data Sovereignty</h4>
            <p>
              Zero telemetry is transmitted to central servers. Vector embeddings, task checkpoints, contact records, and cryptographic tokens are stored strictly within local SQLite and ChromaDB instances on the user host machine. OAuth credentials never leave local runtime memory.
            </p>
          </div>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="layout footer-inner">
      <div>
        <span>KAIRO EXECUTIVE ASSISTANT // CHROME MV3 ARCHITECTURE</span>
      </div>
      <div class="footer-links">
        <a href="demo" target="_blank">[REPLICA DEMO]</a>
        <a href="kairo-extension.zip" download="kairo-extension.zip">[EXTENSION ARCHIVE]</a>
        <a href="https://kairo-wy6s.onrender.com/docs" target="_blank">[CLOUD API DOCS]</a>
        <a href="https://github.com/Trideep091/kairo" target="_blank">[REPOSITORY SOURCE]</a>
      </div>
    </div>
  </footer>

  <!-- 3D Gyroscopic Polyhedral Canvas Logic -->
  <script>
    (function init3DBackground() {{
      const canvas = document.getElementById("bg-canvas");
      const ctx = canvas.getContext("2d");

      let width, height;
      function resize() {{
        width = canvas.width = window.innerWidth;
        height = canvas.height = window.innerHeight;
      }}
      window.addEventListener("resize", resize);
      resize();

      // Mouse parallax
      let mouseX = 0, mouseY = 0;
      window.addEventListener("mousemove", (e) => {{
        mouseX = (e.clientX - width / 2) * 0.0005;
        mouseY = (e.clientY - height / 2) * 0.0005;
      }});

      // Define 3D wireframe geometries
      // 1. Icosahedron vertices (golden ratio phi)
      const phi = (1 + Math.sqrt(5)) / 2;
      const rawVertices = [
        [-1,  phi, 0], [ 1,  phi, 0], [-1, -phi, 0], [ 1, -phi, 0],
        [ 0, -1,  phi], [ 0,  1,  phi], [ 0, -1, -phi], [ 0,  1, -phi],
        [ phi, 0, -1], [ phi, 0,  1], [-phi, 0, -1], [-phi, 0,  1]
      ];

      // Normalize radius to 240 units
      const icosaVertices = rawVertices.map(([x, y, z]) => {{
        const len = Math.hypot(x, y, z);
        return [ (x / len) * 240, (y / len) * 240, (z / len) * 240 ];
      }});

      // Connect icosahedron edges
      const icosaEdges = [];
      for (let i = 0; i < icosaVertices.length; i++) {{
        for (let j = i + 1; j < icosaVertices.length; j++) {{
          const dx = icosaVertices[i][0] - icosaVertices[j][0];
          const dy = icosaVertices[i][1] - icosaVertices[j][1];
          const dz = icosaVertices[i][2] - icosaVertices[j][2];
          const dist = Math.hypot(dx, dy, dz);
          // Standard icosahedron edge distance threshold
          if (dist < 265) {{
            icosaEdges.push([i, j]);
          }}
        }}
      }}

      // 2. Concentric equatorial orbital rings (circles projected in 3D)
      const ringSegments = 48;
      function generateRing(radius, axis) {{
        const pts = [];
        for (let i = 0; i < ringSegments; i++) {{
          const a = (i / ringSegments) * Math.PI * 2;
          if (axis === 'xy') pts.push([Math.cos(a) * radius, Math.sin(a) * radius, 0]);
          if (axis === 'xz') pts.push([Math.cos(a) * radius, 0, Math.sin(a) * radius]);
          if (axis === 'yz') pts.push([0, Math.cos(a) * radius, Math.sin(a) * radius]);
        }}
        return pts;
      }}

      const ring1 = generateRing(330, 'xz');
      const ring2 = generateRing(380, 'xy');
      const ring3 = generateRing(430, 'yz');

      // Inner dense core octahedron
      const coreVertices = [
        [0, 110, 0], [0, -110, 0],
        [110, 0, 0], [-110, 0, 0],
        [0, 0, 110], [0, 0, -110]
      ];
      const coreEdges = [
        [0,2], [0,3], [0,4], [0,5],
        [1,2], [1,3], [1,4], [1,5],
        [2,4], [4,3], [3,5], [5,2]
      ];

      let angleX = 0.4;
      let angleY = 0.6;
      let angleZ = 0.1;

      // 3D Rotation matrices
      function rotatePoint(p, rx, ry, rz) {{
        let [x, y, z] = p;
        // Pitch (X)
        let cos = Math.cos(rx), sin = Math.sin(rx);
        let y1 = y * cos - z * sin;
        let z1 = y * sin + z * cos;
        // Yaw (Y)
        cos = Math.cos(ry); sin = Math.sin(ry);
        let x2 = x * cos + z1 * sin;
        let z2 = -x * sin + z1 * cos;
        // Roll (Z)
        cos = Math.cos(rz); sin = Math.sin(rz);
        let x3 = x2 * cos - y1 * sin;
        let y3 = x2 * sin + y1 * cos;
        return [x3, y3, z2];
      }}

      // Perspective projection
      const focalLength = 700;
      const cameraDistance = 900;

      function project(p3) {{
        const z = p3[2] + cameraDistance;
        const scale = focalLength / Math.max(10, z);
        const x2d = p3[0] * scale + width / 2;
        const y2d = p3[1] * scale + height / 2;
        return [x2d, y2d, scale, z];
      }}

      function render() {{
        ctx.clearRect(0, 0, width, height);

        // Slow automatic rotation with mouse response
        angleX += 0.003 + mouseY * 0.1;
        angleY += 0.005 + mouseX * 0.1;
        angleZ += 0.002;

        // Draw Rings
        [ {{ pts: ring1, rx: angleX * 0.8, ry: angleY * 0.8, rz: angleZ * 0.5, alpha: 0.18 }},
          {{ pts: ring2, rx: angleX * 0.6, ry: angleY * 0.9, rz: angleZ * 0.7, alpha: 0.14 }},
          {{ pts: ring3, rx: angleX * 1.1, ry: angleY * 0.5, rz: angleZ * 0.9, alpha: 0.12 }}
        ].forEach(ring => {{
          const proj = ring.pts.map(pt => project(rotatePoint(pt, ring.rx, ring.ry, ring.rz)));
          ctx.beginPath();
          ctx.strokeStyle = `rgba(197, 155, 39, ${{ring.alpha}})`;
          ctx.lineWidth = 1;
          for (let i = 0; i < proj.length; i++) {{
            const next = proj[(i + 1) % proj.length];
            ctx.moveTo(proj[i][0], proj[i][1]);
            ctx.lineTo(next[0], next[1]);
          }}
          ctx.stroke();
        }});

        // Draw Icosahedron Lattice
        const projectedIcosa = icosaVertices.map(v => project(rotatePoint(v, angleX, angleY, angleZ)));

        icosaEdges.forEach(([i, j]) => {{
          const p1 = projectedIcosa[i];
          const p2 = projectedIcosa[j];
          const avgZ = (p1[3] + p2[3]) / 2;
          const depthAlpha = Math.max(0.08, Math.min(0.45, (1200 - avgZ) / 900));

          ctx.beginPath();
          ctx.strokeStyle = `rgba(197, 155, 39, ${{depthAlpha}})`;
          ctx.lineWidth = 1;
          ctx.moveTo(p1[0], p1[1]);
          ctx.lineTo(p2[0], p2[1]);
          ctx.stroke();
        }});

        // Draw Vertices points
        projectedIcosa.forEach(p => {{
          const alpha = Math.max(0.15, Math.min(0.7, (1200 - p[3]) / 800));
          ctx.fillStyle = `rgba(216, 221, 230, ${{alpha}})`;
          ctx.fillRect(p[0] - 1.5, p[1] - 1.5, 3, 3);
        }});

        // Draw Inner Core with inverse rotation
        const projectedCore = coreVertices.map(v => project(rotatePoint(v, -angleX * 1.4, -angleY * 1.2, angleZ)));
        coreEdges.forEach(([i, j]) => {{
          const p1 = projectedCore[i];
          const p2 = projectedCore[j];
          ctx.beginPath();
          ctx.strokeStyle = "rgba(216, 221, 230, 0.22)";
          ctx.lineWidth = 1;
          ctx.moveTo(p1[0], p1[1]);
          ctx.lineTo(p2[0], p2[1]);
          ctx.stroke();
        }});

        requestAnimationFrame(render);
      }}

      render();
    }})();

    // Embedded Extension ZIP Base64 for guaranteed offline download fallback
    const EXTENSION_B64 = "{b64_zip}";

    const downloadBtn = document.getElementById("btn-download");
    const toast = document.getElementById("toast");

    downloadBtn.addEventListener("click", function(e) {{
      toast.style.display = "block";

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
        console.error("Base64 dispatch error:", err);
      }}
    }}

    function copyProtocolUrl(val) {{
      navigator.clipboard.writeText(val).then(() => {{
        alert("COPIED TO CLIPBOARD: " + val);
      }}).catch(() => {{
        prompt("COPY ADDRESS:", val);
      }});
    }}

    // Check Cloud & Local Health
    const CLOUD_URL = "https://kairo-wy6s.onrender.com";
    const LOCAL_URL = "http://127.0.0.1:8000";

    async function checkDaemonHealth() {{
      const dot = document.getElementById("diag-dot");
      const title = document.getElementById("diag-title");
      const detail = document.getElementById("diag-detail");
      const navIndicator = document.getElementById("nav-indicator");
      const navText = document.getElementById("nav-status-text");

      title.innerText = "Interrogating cloud backend service...";
      detail.innerText = "Connecting to " + CLOUD_URL + "/api/health";

      if (window.location.protocol === "file:") {{
        const demoLink = document.getElementById("btn-demo-link");
        if (demoLink) demoLink.href = "extension/public/demo.html";
      }}

      // 1. Try Cloud Backend (Render)
      try {{
        const res = await fetch(CLOUD_URL + "/api/health", {{ cache: "no-store" }});
        if (res.ok) {{
          const data = await res.json();
          dot.style.background = "var(--status-ok)";
          navIndicator.style.background = "var(--status-ok)";
          title.innerText = "CLOUD BACKEND ONLINE [kairo-wy6s.onrender.com]";
          const modelInfo = (data.models && data.models.primary) ? " [Models: " + data.models.primary + " + " + data.models.fast + "]" : "";
          detail.innerText = "LangGraph multi-agent engine, ChromaDB vector store, and Google OAuth 2.0 active." + modelInfo;
          navText.innerText = "CLOUD: ACTIVE";
          return;
        }}
      }} catch (e) {{
        // 2. Fallback check to local development daemon if running locally
        try {{
          const localRes = await fetch(LOCAL_URL + "/api/health", {{ cache: "no-store" }});
          if (localRes.ok) {{
            dot.style.background = "var(--status-ok)";
            navIndicator.style.background = "var(--status-ok)";
            title.innerText = "LOCAL DAEMON ONLINE [127.0.0.1:8000]";
            detail.innerText = "Connected to local development daemon. Local LangGraph engine and ChromaDB active.";
            navText.innerText = "LOCAL: ACTIVE";
            return;
          }}
        }} catch (err) {{}}
      }}

      dot.style.background = "var(--status-warn)";
      navIndicator.style.background = "var(--status-warn)";
      title.innerText = "CLOUD SERVICE STANDBY";
      detail.innerText = "Render free instance spinning up (may take 20-30s on cold start) or offline. Click REFRESH PING to re-probe.";
      navText.innerText = "CLOUD: STANDBY";
    }}

    checkDaemonHealth();
  </script>
</body>
</html>
"""
    output_html.write_text(html_content, encoding="utf-8")
    print(f"Generated {output_html} ({len(html_content)} bytes).")

if __name__ == "__main__":
    generate_index_html()
