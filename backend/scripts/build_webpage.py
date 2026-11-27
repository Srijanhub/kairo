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
  <title>Kairo — Autonomous Email Executive Assistant | Chrome Extension</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <meta name="description" content="Download and install Kairo Chrome Extension in Developer Mode. Multi-agent email executive assistant with LangGraph, RAG, and human approval.">
  <link rel="icon" type="image/png" href="extension/icons/icon32.png">
  <style>
    :root {{
      --bg-dark: #061617;
      --bg-surface: #0a2224;
      --bg-card: #0f2e32;
      --bg-card-hover: #143c41;
      --border: #1b494f;
      --border-accent: #2dd4bf;
      --text-main: #f1f5f9;
      --text-muted: #94a3b8;
      --text-dim: #64748b;
      --accent-teal: #14b8a6;
      --accent-teal-glow: #2dd4bf;
      --accent-amber: #f59e0b;
      --accent-amber-glow: rgba(245, 158, 11, 0.25);
      --success: #10b981;
      --radius: 12px;
      --transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
    }}

    * {{
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }}

    body {{
      background: var(--bg-dark);
      background-image: 
        radial-gradient(ellipse 80% 50% at 50% -20%, rgba(20, 184, 166, 0.15), transparent),
        radial-gradient(circle at 10% 80%, rgba(245, 158, 11, 0.05), transparent);
      color: var(--text-main);
      font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", sans-serif;
      line-height: 1.6;
      min-height: 100vh;
      display: flex;
      flex-direction: column;
    }}

    a {{
      color: var(--accent-teal-glow);
      text-decoration: none;
      transition: var(--transition);
    }}
    a:hover {{
      color: #5eead4;
      text-decoration: underline;
    }}

    /* Header */
    header {{
      padding: 20px 32px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      border-bottom: 1px solid rgba(27, 73, 79, 0.5);
      backdrop-filter: blur(12px);
      position: sticky;
      top: 0;
      z-index: 50;
      background: rgba(6, 22, 23, 0.85);
    }}

    .brand {{
      display: flex;
      align-items: center;
      gap: 14px;
    }}

    .brand-icon {{
      width: 40px;
      height: 40px;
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
      font-weight: 700;
      letter-spacing: -0.5px;
      color: #fff;
    }}

    .brand-kanji {{
      color: var(--accent-amber);
      font-weight: 400;
      font-size: 15px;
      margin-left: 6px;
    }}

    .header-pills {{
      display: flex;
      align-items: center;
      gap: 12px;
    }}

    .pill {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
      padding: 6px 14px;
      border-radius: 9999px;
      font-size: 12px;
      font-weight: 600;
      border: 1px solid var(--border);
      background: var(--bg-surface);
      color: var(--text-muted);
    }}

    .pill.active {{
      border-color: rgba(45, 212, 191, 0.4);
      color: var(--accent-teal-glow);
      background: rgba(20, 184, 166, 0.1);
    }}

    .pill-dot {{
      width: 7px;
      height: 7px;
      border-radius: 50%;
      background: var(--accent-teal-glow);
      box-shadow: 0 0 8px var(--accent-teal-glow);
    }}

    /* Main Container */
    main {{
      flex: 1;
      max-width: 1060px;
      margin: 0 auto;
      padding: 60px 24px 80px;
      width: 100%;
    }}

    /* Hero Section */
    .hero {{
      text-align: center;
      max-width: 780px;
      margin: 0 auto 60px;
    }}

    .badge-mv3 {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      background: rgba(245, 158, 11, 0.12);
      border: 1px solid rgba(245, 158, 11, 0.4);
      color: var(--accent-amber);
      font-size: 13px;
      font-weight: 600;
      padding: 6px 16px;
      border-radius: 9999px;
      margin-bottom: 24px;
    }}

    .hero h1 {{
      font-size: 48px;
      line-height: 1.15;
      font-weight: 800;
      letter-spacing: -1.5px;
      margin-bottom: 20px;
      background: linear-gradient(135deg, #ffffff 30%, #94a3b8 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }}

    .hero p {{
      font-size: 18px;
      color: var(--text-muted);
      line-height: 1.6;
      margin-bottom: 36px;
    }}

    /* Primary CTA Card */
    .cta-card {{
      background: linear-gradient(180deg, rgba(15, 46, 50, 0.8) 0%, rgba(10, 34, 36, 0.95) 100%);
      border: 1px solid rgba(45, 212, 191, 0.3);
      box-shadow: 0 20px 40px -15px rgba(0, 0, 0, 0.7), 0 0 40px -10px rgba(20, 184, 166, 0.2);
      border-radius: 20px;
      padding: 40px;
      display: flex;
      flex-direction: column;
      align-items: center;
      text-align: center;
      margin-bottom: 70px;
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
      background: linear-gradient(90deg, transparent, var(--accent-teal-glow), var(--accent-amber), transparent);
    }}

    .btn-download {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 14px;
      background: linear-gradient(135deg, #14b8a6, #0d9488);
      color: #ffffff;
      font-size: 18px;
      font-weight: 700;
      padding: 18px 38px;
      border-radius: 12px;
      border: 1px solid rgba(255, 255, 255, 0.2);
      cursor: pointer;
      box-shadow: 0 10px 25px -5px rgba(20, 184, 166, 0.5), inset 0 1px 0 rgba(255, 255, 255, 0.3);
      transition: var(--transition);
      text-decoration: none;
    }}

    .btn-download:hover {{
      transform: translateY(-2px);
      box-shadow: 0 15px 30px -5px rgba(20, 184, 166, 0.6), inset 0 1px 0 rgba(255, 255, 255, 0.4);
      background: linear-gradient(135deg, #2dd4bf, #14b8a6);
      color: #ffffff;
      text-decoration: none;
    }}

    .btn-download:active {{
      transform: translateY(0);
    }}

    .btn-icon {{
      font-size: 22px;
    }}

    .download-meta {{
      display: flex;
      align-items: center;
      gap: 20px;
      margin-top: 16px;
      font-size: 13px;
      color: var(--text-dim);
    }}

    .download-meta span {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}

    /* Toast Notification */
    #download-toast {{
      display: none;
      margin-top: 20px;
      background: rgba(16, 185, 129, 0.15);
      border: 1px solid rgba(16, 185, 129, 0.4);
      color: #6ee7b7;
      padding: 10px 20px;
      border-radius: 8px;
      font-size: 14px;
      font-weight: 500;
      animation: fadeIn 0.3s ease;
    }}

    @keyframes fadeIn {{
      from {{ opacity: 0; transform: translateY(6px); }}
      to {{ opacity: 1; transform: translateY(0); }}
    }}

    /* Setup Steps Section */
    .section-title {{
      text-align: center;
      margin-bottom: 40px;
    }}

    .section-title h2 {{
      font-size: 28px;
      font-weight: 700;
      letter-spacing: -0.5px;
      margin-bottom: 8px;
    }}

    .section-title p {{
      color: var(--text-muted);
      font-size: 15px;
    }}

    .steps-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(230px, 1fr));
      gap: 20px;
      margin-bottom: 60px;
    }}

    .step-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      position: relative;
      transition: var(--transition);
      display: flex;
      flex-direction: column;
    }}

    .step-card:hover {{
      border-color: rgba(45, 212, 191, 0.4);
      transform: translateY(-3px);
      box-shadow: 0 10px 20px -5px rgba(0, 0, 0, 0.4);
    }}

    .step-number {{
      width: 32px;
      height: 32px;
      border-radius: 8px;
      background: rgba(20, 184, 166, 0.15);
      color: var(--accent-teal-glow);
      border: 1px solid rgba(20, 184, 166, 0.3);
      font-weight: 700;
      font-size: 15px;
      display: flex;
      align-items: center;
      justify-content: center;
      margin-bottom: 16px;
    }}

    .step-card h3 {{
      font-size: 16px;
      font-weight: 600;
      margin-bottom: 10px;
      color: #fff;
    }}

    .step-card p {{
      font-size: 13px;
      color: var(--text-muted);
      line-height: 1.5;
      margin-bottom: 14px;
      flex: 1;
    }}

    .code-snippet {{
      background: #041011;
      border: 1px solid #14353a;
      border-radius: 6px;
      padding: 8px 12px;
      font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, monospace;
      font-size: 12px;
      color: var(--accent-amber);
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 8px;
    }}

    .btn-copy {{
      background: transparent;
      border: none;
      color: var(--text-muted);
      cursor: pointer;
      font-size: 12px;
      padding: 2px 6px;
      border-radius: 4px;
      transition: var(--transition);
    }}

    .btn-copy:hover {{
      color: #fff;
      background: rgba(255, 255, 255, 0.1);
    }}

    /* Live Backend Status Panel */
    .status-panel {{
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px 30px;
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
      gap: 16px;
    }}

    .status-indicator {{
      width: 14px;
      height: 14px;
      border-radius: 50%;
      background: var(--accent-amber);
      box-shadow: 0 0 10px var(--accent-amber);
      transition: var(--transition);
    }}

    .status-indicator.online {{
      background: var(--success);
      box-shadow: 0 0 12px var(--success);
    }}

    .status-text h4 {{
      font-size: 15px;
      font-weight: 600;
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

    /* Features Grid */
    .features-grid {{
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
      gap: 20px;
      margin-bottom: 60px;
    }}

    .feature-card {{
      background: var(--bg-surface);
      border: 1px solid var(--border);
      border-radius: var(--radius);
      padding: 24px;
      transition: var(--transition);
    }}

    .feature-card:hover {{
      border-color: rgba(45, 212, 191, 0.4);
      background: var(--bg-card);
    }}

    .feature-icon {{
      font-size: 24px;
      margin-bottom: 12px;
    }}

    .feature-card h4 {{
      font-size: 16px;
      font-weight: 600;
      color: #fff;
      margin-bottom: 8px;
    }}

    .feature-card p {{
      font-size: 13px;
      color: var(--text-muted);
      line-height: 1.5;
    }}

    /* Footer */
    footer {{
      border-top: 1px solid var(--border);
      padding: 30px 24px;
      text-align: center;
      font-size: 13px;
      color: var(--text-dim);
      background: #041011;
    }}

    /* Mobile adjustments */
    @media (max-width: 640px) {{
      .hero h1 {{ font-size: 32px; }}
      .cta-card {{ padding: 24px 16px; }}
      .btn-download {{ width: 100%; }}
      .header-pills {{ display: none; }}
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
    <div class="header-pills">
      <div class="pill active">
        <div class="pill-dot"></div>
        <span>Chrome MV3 Ready</span>
      </div>
      <div class="pill">
        <span>LangGraph Multi-Agent</span>
      </div>
      <div class="pill">
        <span>100% Private & Local</span>
      </div>
    </div>
  </header>

  <!-- Main Content -->
  <main>
    <!-- Hero -->
    <section class="hero">
      <div class="badge-mv3">🚀 Zero Cloning Required • Instant Browser Install</div>
      <h1>Autonomous Email Executive Assistant</h1>
      <p>
        No git clones, no terminal scripts, no dependency headaches. Download the pre-built Chrome extension package below and load it into Chrome Developer Settings in seconds.
      </p>

      <!-- CTA Card -->
      <div class="cta-card">
        <a id="btn-download" href="kairo-extension.zip" download="kairo-extension.zip" class="btn-download">
          <span class="btn-icon">📥</span>
          <span>Download Kairo Extension (.zip)</span>
        </a>

        <div class="download-meta">
          <span>📦 Size: {zip_size_kb} KB</span>
          <span>🏷️ Version: 1.0.0</span>
          <span>🛡️ Manifest V3</span>
          <span>⚡ Chrome, Edge & Brave</span>
        </div>

        <div id="download-toast">
          ✓ Download initiated! Follow the 4 simple steps below to load it into Chrome.
        </div>
      </div>
    </section>

    <!-- Installation Steps -->
    <section class="section-title">
      <h2>How to Run in Chrome in 30 Seconds</h2>
      <p>Follow these 4 straightforward steps in your Chromium browser (Chrome, Brave, Edge, Arc):</p>
    </section>

    <div class="steps-grid">
      <!-- Step 1 -->
      <div class="step-card">
        <div class="step-number">1</div>
        <h3>Download & Unzip</h3>
        <p>Click the big download button above to get <strong>kairo-extension.zip</strong>. Double-click the file to extract it into a folder named <strong>kairo-extension</strong>.</p>
        <div class="code-snippet">
          <span>kairo-extension.zip</span>
          <span style="color:#64748b;">(Extract)</span>
        </div>
      </div>

      <!-- Step 2 -->
      <div class="step-card">
        <div class="step-number">2</div>
        <h3>Open Extensions Page</h3>
        <p>Open Google Chrome and navigate to the extensions management screen in a new browser tab.</p>
        <div class="code-snippet">
          <span id="chrome-ext-url">chrome://extensions</span>
          <button class="btn-copy" onclick="copyExtUrl()">Copy</button>
        </div>
      </div>

      <!-- Step 3 -->
      <div class="step-card">
        <div class="step-number">3</div>
        <h3>Enable Developer Mode</h3>
        <p>In the top-right corner of <code>chrome://extensions</code>, toggle the switch labeled <strong>Developer mode</strong> to <strong>ON</strong>.</p>
        <div class="code-snippet">
          <span>Developer mode: [ON]</span>
          <span style="color:#10b981;">✓</span>
        </div>
      </div>

      <!-- Step 4 -->
      <div class="step-card">
        <div class="step-number">4</div>
        <h3>Click "Load unpacked"</h3>
        <p>Click the <strong>Load unpacked</strong> button in the top-left toolbar, and select your extracted <strong>kairo-extension</strong> folder.</p>
        <div class="code-snippet">
          <span>Load unpacked 📁</span>
          <span style="color:#2dd4bf;">Ready!</span>
        </div>
      </div>
    </div>

    <!-- Live System Status & Offline Demo -->
    <div class="status-panel">
      <div class="status-info">
        <div id="status-indicator" class="status-indicator"></div>
        <div class="status-text">
          <h4 id="status-heading">Checking Local Backend...</h4>
          <p id="status-subtext">Connecting to http://127.0.0.1:8000/api/health</p>
        </div>
      </div>
      <div class="status-actions">
        <a href="demo" class="btn-secondary" id="demo-link" target="_blank">
          <span>🚀 Launch Demo Inbox</span>
        </a>
        <button class="btn-secondary" onclick="checkBackendHealth()">
          <span>🔄 Re-check</span>
        </button>
      </div>
    </div>

    <!-- Agentic Architecture Highlights -->
    <section class="section-title">
      <h2>9 Autonomous Agentic Capabilities Inside</h2>
      <p>Built for executives, founders, and engineers seeking true Inbox Zero:</p>
    </section>

    <div class="features-grid">
      <div class="feature-card">
        <div class="feature-icon">🧭</div>
        <h4>Dynamic DAG Planning</h4>
        <p>Supervisor agent inspects inbound emails. Cold pitches bypass processing; complex threads trigger full DAG workflows.</p>
      </div>

      <div class="feature-card">
        <div class="feature-icon">🎯</div>
        <h4>Granular Task Extraction</h4>
        <p>Decomposes obligations by owner (user vs sender) with ISO-8601 normalized deadlines and automated follow-ups.</p>
      </div>

      <div class="feature-card">
        <div class="feature-icon">🔍</div>
        <h4>Agentic RAG with Self-Correction</h4>
        <p>Autonomous query re-writing loops when document relevance is under threshold, retrieving verified facts.</p>
      </div>

      <div class="feature-card">
        <div class="feature-icon">📅</div>
        <h4>MCP Calendar Conflict Resolution</h4>
        <p>Detects meeting conflicts autonomously, re-plans availability, and proposes verified open alternative slots.</p>
      </div>

      <div class="feature-card">
        <div class="feature-icon">✨</div>
        <h4>Unslop Anti-AI Voice Engine</h4>
        <p>Bans all generic AI filler phrases. Enforces authentic, human, 2-to-4 sentence executive voice.</p>
      </div>

      <div class="feature-card">
        <div class="feature-icon">🛡️</div>
        <h4>Code-Enforced Human Approval Gate</h4>
        <p>Never sends an email automatically. Outbound dispatch physically requires your click and HMAC-SHA256 token verification.</p>
      </div>
    </div>
  </main>

  <!-- Footer -->
  <footer>
    <p>Kairo (カイロ) — Autonomous Email Executive Assistant. Licensed under MIT.</p>
    <p style="margin-top: 6px; color: #475569;">Works with Google Chrome, Brave, Microsoft Edge, Opera, and Arc.</p>
  </footer>

  <script>
    // Embedded Extension ZIP Base64 for guaranteed offline download fallback
    const EXTENSION_B64 = "{b64_zip}";

    // Handle Download click
    const downloadBtn = document.getElementById("btn-download");
    const downloadToast = document.getElementById("download-toast");

    downloadBtn.addEventListener("click", function(e) {{
      // Display toast feedback
      downloadToast.style.display = "block";

      // If running over file:// or server returns error, generate Blob from base64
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
        console.error("Base64 download error:", err);
      }}
    }}

    function copyExtUrl() {{
      navigator.clipboard.writeText("chrome://extensions").then(() => {{
        const btn = document.querySelector(".btn-copy");
        btn.innerText = "Copied!";
        setTimeout(() => {{ btn.innerText = "Copy"; }}, 2000);
      }}).catch(() => {{
        alert("Copy chrome://extensions and paste it into your browser address bar.");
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

      // Fix demo link if running from file://
      if (window.location.protocol === "file:") {{
        demoLink.href = "extension/public/demo.html";
      }}

      try {{
        const res = await fetch("http://127.0.0.1:8000/api/health", {{ cache: "no-store" }});
        if (res.ok) {{
          const data = await res.json();
          indicator.className = "status-indicator online";
          heading.innerText = "Local Backend Active (http://127.0.0.1:8000)";
          subtext.innerText = "LangGraph multi-agent engine, SSE event stream, and local fixtures ready.";
          return;
        }}
      }} catch (e) {{
        // Backend not running
      }}

      indicator.className = "status-indicator";
      heading.innerText = "Local Backend Offline (Optional)";
      subtext.innerText = "Extension runs in offline fixture mode, or start backend with: python3 backend/app/main.py";
    }}

    // Initial check
    checkBackendHealth();
  </script>
</body>
</html>
"""
    output_html.write_text(html_content, encoding="utf-8")
    print(f"Generated {output_html} ({len(html_content)} bytes).")

if __name__ == "__main__":
    generate_index_html()
