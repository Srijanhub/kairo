/**
 * Kairo Side Panel Controller
 * Handles persistent SSE stream from /api/process-stream,
 * real-time multi-agent trace rendering, and Human-in-the-Loop approval gate.
 */

const DEFAULT_URL = "https://kairo-wy6s.onrender.com";
let activeBackendUrl = DEFAULT_URL;

let currentActiveEmail = null;

let currentApprovalToken = "";

// 1. Tab Switching
document.querySelectorAll(".tab-btn").forEach(btn => {
  btn.addEventListener("click", () => {
    document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
    document.querySelectorAll(".tab-content").forEach(c => c.classList.remove("active"));
    
    btn.classList.add("active");
    const tabName = btn.dataset.tab;
    const content = document.getElementById(`tab-${tabName}`);
    if (content) content.classList.add("active");
  });
});

// 2. Load Settings & Initial Email
async function initSidePanel() {
  const { kairo_settings } = await chrome.storage.local.get("kairo_settings");
  activeBackendUrl = (kairo_settings && kairo_settings.backendUrl) || DEFAULT_URL;

  // Check if an email was already selected by content script
  const { kairo_active_email } = await chrome.storage.local.get("kairo_active_email");
  if (kairo_active_email) {
    currentActiveEmail = kairo_active_email;
  }

  // Also query active tab in case the user currently has an email open in Gmail
  try {
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    if (tab && tab.id) {
      chrome.tabs.sendMessage(tab.id, { action: "GET_CURRENT_EMAIL" }, (response) => {
        if (!chrome.runtime.lastError && response && response.success && response.email) {
          currentActiveEmail = response.email;
          updateActiveEmailHeader();
        }
      });
    }
  } catch (e) {}

  updateActiveEmailHeader();
  await checkGoogleAuthStatus();
  await loadInboxQueue();
  loadFollowups();

  // Ping health
  try {
    const res = await fetch(`${activeBackendUrl}/api/health`);
    if (res.ok) {
      document.getElementById("header-status").innerText = "Online";
    }
  } catch (e) {
    document.getElementById("header-status").innerText = "Offline";
  }
}

// Check live Google Auth state
async function checkGoogleAuthStatus() {
  const btnText = document.getElementById("google-auth-text");
  if (!btnText) return;
  try {
    const res = await fetch(`${activeBackendUrl}/api/auth/google/status`);
    if (!res.ok) return;
    const data = await res.json();
    if (data.authenticated && data.email) {
      btnText.innerText = `🟢 ${data.email.split('@')[0]}`;
      btnText.title = `Connected as ${data.email}`;

      // Auto-sync inbox in background to populate real emails
      fetch(`${activeBackendUrl}/api/gmail/sync`, { method: "POST" })
        .then(r => r.json())
        .then(syncData => {
          if (syncData && syncData.synced_count > 0) {
            loadInboxQueue();
          }
        })
        .catch(() => {});
    } else {
      btnText.innerText = "🔑 Connect Google";
      btnText.title = "Click to authenticate your Google Account for live Gmail & Calendar";
    }
  } catch (e) {
    btnText.innerText = "🔑 Connect Google";
  }
}

function updateActiveEmailHeader() {
  const subjEl = document.getElementById("active-email-subject");
  const senderEl = document.getElementById("active-email-sender");
  if (!currentActiveEmail) {
    if (subjEl) subjEl.innerText = "Select an email from Inbox to begin";
    if (senderEl) senderEl.innerText = "Google Workspace Ready";
    return;
  }
  if (subjEl) subjEl.innerText = currentActiveEmail.subject || "No Subject";
  if (senderEl) senderEl.innerText = `${currentActiveEmail.sender_name || ''} (${currentActiveEmail.sender || ''})`;
}

// 3. Live SSE Streaming of LangGraph Multi-Agent Execution
async function startAgentStream() {
  if (!currentActiveEmail) {
    alert("Please select an email from the Inbox tab or open an email in Gmail first.");
    return;
  }

  // Clear previous draft and conflict banner
  const draftInput = document.getElementById("approval-draft-input");
  if (draftInput) draftInput.value = "";
  const conflictBox = document.getElementById("conflict-alert-box");
  if (conflictBox) {
    conflictBox.style.display = "none";
    conflictBox.innerHTML = "";
  }
  const criticBadge = document.getElementById("critic-score-badge");
  if (criticBadge) criticBadge.style.display = "none";

  const timeline = document.getElementById("timeline-container");
  timeline.innerHTML = ""; // Clear existing trace

  addTimelineNode("Supervisor (Orchestrator)", "DAG Initialized", "Ingesting email payload and preparing multi-agent context...", "default");

  try {
    const res = await fetch(`${activeBackendUrl}/api/process-stream`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email_data: currentActiveEmail })
    });

    if (!res.ok) throw new Error(`HTTP ${res.status}`);

    const reader = res.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\r\n");
      buffer = lines.pop() || "";

      let currentEvent = "";
      for (const line of lines) {
        if (line.startsWith("event: ")) {
          currentEvent = line.replace("event: ", "").trim();
        } else if (line.startsWith("data: ")) {
          const rawData = line.replace("data: ", "").trim();
          try {
            const data = JSON.parse(rawData);
            handleAgentEvent(currentEvent, data);
          } catch (err) {}
        }
      }
    }
  } catch (err) {
    addTimelineNode("System Error", "Stream Interrupted", err.message, "danger");
  }
}

function handleAgentEvent(event, data) {
  if (event === "plan") {
    addTimelineNode(
      "Supervisor (Orchestrator)",
      "Dynamic Plan Generated (Behavior #1)",
      `Plan DAG: ${data.plan_dag.join(" ➔ ")}<br><span class="trace-pill highlight">${data.complexity}</span>`,
      "highlight"
    );
  } else if (event === "rag_retry") {
    addTimelineNode(
      "Research (Agentic RAG)",
      "Agentic RAG Self-Correction (Behavior #3)",
      `Initial cosine similarity (${data.initial_similarity}) fell below threshold (${data.threshold}). Rewriting query with expanded semantic terms: <i>"${data.rewritten_query}"</i>`,
      "highlight"
    );
  } else if (event === "tool_call") {
    addTimelineNode(
      "Calendar & Follow-up (MCP)",
      "MCP Tool Execution: check_calendar_conflict (Behavior #4)",
      data.autonomous_action || `Inspected schedule for slot: ${data.slot}`,
      data.conflict_with ? "danger" : "default"
    );
    if (data.conflict_with || data.has_conflict) {
      const conflictBox = document.getElementById("conflict-alert-box");
      if (conflictBox) {
        conflictBox.style.display = "block";
        conflictBox.innerHTML = `<b>⚠️ Calendar Conflict Detected:</b> Overlap with ${data.conflict_with || 'scheduled hold'}. Autonomous counter-proposal prepared.`;
      }
    }
  } else if (event === "conflict_replan") {
    addTimelineNode(
      "Supervisor (Orchestrator)",
      "Autonomous Conflict Re-Planning (Behavior #6)",
      `${data.trigger}. ${data.replan_strategy}`,
      "highlight"
    );
    const conflictBox = document.getElementById("conflict-alert-box");
    if (conflictBox) {
      conflictBox.style.display = "block";
      conflictBox.innerHTML = `<b>⚠️ Calendar Hold Resolved:</b> ${data.trigger || ''} — <b>${data.replan_strategy || ''}</b>`;
    }
  } else if (event === "critic_score") {
    addTimelineNode(
      "Critic & Reflection",
      `Reflection Evaluation (Score: ${data.score}/100, Behavior #5)`,
      `Rubric Audit: Unslop Cleanliness (${data.rubric_breakdown.unslop_cleanliness}/30), Brevity (${data.rubric_breakdown.brevity_adherence}/25), Conflict Resolution (${data.rubric_breakdown.conflict_resolution}/25). Feedback: ${data.evaluator_feedback}`,
      data.passed ? "default" : "danger"
    );
    const criticBadge = document.getElementById("critic-score-badge");
    if (criticBadge) {
      criticBadge.style.display = "inline-block";
      criticBadge.innerText = `Critic Score: ${data.score}/100`;
    }
  } else if (event === "approval_required") {
    currentApprovalToken = data.approval_token || "";
    document.getElementById("approval-draft-input").value = data.draft || "";
    
    addTimelineNode(
      "Approval Gate (Code-Enforced)",
      "PAUSED AT CHECKPOINT (Behavior #9)",
      `LangGraph interrupt() triggered. Staged Unslop-compliant draft with valid cryptographic token. Outbound sending locked until human approval.`,
      "highlight"
    );

    // Show badge on Approval tab
    const badge = document.getElementById("approval-badge");
    badge.style.display = "inline";
    badge.innerText = "1";
  } else if (event === "agent_start") {
    if (data.agent === "Triage & Classifier" && data.details) {
      const d = data.details;
      let extra = `<b>Priority:</b> ${d.priority ? d.priority.toUpperCase() : ''} (Urgency: ${d.urgency}/5) · <b>Category:</b> ${d.category || 'General'}`;
      if (d.summary_tldr) extra += `<br><b>Summary:</b> ${d.summary_tldr}`;
      if (d.key_points) extra += `<br><b>Key Points:</b> ${d.key_points}`;
      if (d.tasks_extracted) extra += `<br><b>Extracted Obligations:</b> ${d.tasks_extracted} task(s) synchronized to Follow-ups`;
      addTimelineNode("Triage & Classifier", "Categorization, Summary & Task Extraction", extra, "highlight");
    } else {
      addTimelineNode(data.agent || "Agent", "Node Transition", data.action || data.message || "Working...", "default");
    }
  }
}

function addTimelineNode(agent, action, details, variant = "default") {
  const container = document.getElementById("timeline-container");
  const node = document.createElement("div");
  node.className = "trace-node";

  const pillClass = variant === "highlight" ? "highlight" : (variant === "danger" ? "danger" : "");

  node.innerHTML = `
    <div class="trace-dot"></div>
    <div class="trace-card">
      <div class="trace-agent">
        <span>${agent}</span>
        <span style="font-size: 10px; color: var(--text-muted);">${new Date().toLocaleTimeString()}</span>
      </div>
      <div class="trace-action">${action}</div>
      <div style="font-size: 12px; line-height: 1.5; color: var(--text-silver);">${details}</div>
    </div>
  `;
  container.appendChild(node);
  node.scrollIntoView({ behavior: "smooth" });
}

// 4. Human-In-The-Loop Approval Action
document.getElementById("approve-send-btn").addEventListener("click", async () => {
  const draftText = document.getElementById("approval-draft-input").value.trim();
  const statusMsg = document.getElementById("approval-status-msg");
  statusMsg.style.display = "block";
  statusMsg.style.color = "var(--accent-gold)";
  statusMsg.innerText = "Resuming checkpointed graph and verifying token...";

  try {
    const res = await fetch(`${activeBackendUrl}/api/approve`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        email_id: currentActiveEmail.id,
        action: "approve",
        approval_token: currentApprovalToken,
        edited_draft: draftText
      })
    });

    if (res.ok) {
      statusMsg.style.color = "var(--success)";
      statusMsg.innerText = "✓ Dispatched! Email sent via approved mailer and memory updated.";
      document.getElementById("approval-badge").style.display = "none";

      // Insert into active Gmail reply box if open
      chrome.tabs.query({ active: true, currentWindow: true }, (tabs) => {
        if (tabs[0]) {
          chrome.tabs.sendMessage(tabs[0].id, {
            action: "INSERT_APPROVED_DRAFT",
            draft: draftText
          });
        }
      });

      // Also postMessage to window for demo.html
      window.postMessage({ type: "KAIRO_INSERT_DRAFT", draft: draftText }, "*");

      // Refresh inbox list
      loadInboxQueue();
    } else {
      throw new Error(`Server returned HTTP ${res.status}`);
    }
  } catch (err) {
    statusMsg.style.color = "var(--danger)";
    statusMsg.innerText = `✗ Approval failed: ${err.message}`;
  }
});

document.getElementById("reject-btn").addEventListener("click", async () => {
  const statusMsg = document.getElementById("approval-status-msg");
  statusMsg.style.display = "block";
  statusMsg.style.color = "var(--text-muted)";
  statusMsg.innerText = "Draft discarded.";
  document.getElementById("approval-badge").style.display = "none";
});

// 5. Inbox Queue Loader
async function loadInboxQueue() {
  const container = document.getElementById("inbox-list-container");
  try {
    const res = await fetch(`${activeBackendUrl}/api/emails`);
    if (!res.ok) throw new Error();
    const data = await res.json();
    const emails = data.emails || [];

    // Automatically select first email if none currently active
    if (emails.length > 0 && !currentActiveEmail) {
      currentActiveEmail = emails[0];
      updateActiveEmailHeader();
    }

    if (emails.length === 0) {
      container.innerHTML = `<div style="color: var(--text-muted); font-size: 12px; padding: 12px;">Inbox is empty. Click <b>🔄 Sync Live Gmail</b> above to pull your latest emails!</div>`;
      return;
    }

    container.innerHTML = "";
    emails.forEach(email => {
      const isSelected = currentActiveEmail && email.id === currentActiveEmail.id;
      const item = document.createElement("div");
      item.className = `inbox-item ${isSelected ? 'active' : ''}`;
      
      let priorityBadge = "";
      if (email.priority >= 5) priorityBadge = `<span style="color: #f59e0b; font-size: 11px; font-weight: 700;">VIP 🔥</span>`;
      else if (email.priority >= 4) priorityBadge = `<span style="color: #38bdf8; font-size: 11px; font-weight: 700;">High ⚡</span>`;
      else if (email.category === "Newsletter") priorityBadge = `<span style="color: #94a3b8; font-size: 11px;">Digest 📰</span>`;
      else if (email.category === "Spam") priorityBadge = `<span style="color: #ef4444; font-size: 11px;">Spam 🚫</span>`;

      item.innerHTML = `
        <div class="inbox-top">
          <span class="inbox-sender">${email.sender_name || email.sender}</span>
          ${priorityBadge}
        </div>
        <div class="inbox-subject">${email.subject}</div>
        <div class="inbox-snippet">${email.body}</div>
      `;

      item.onclick = () => {
        currentActiveEmail = email;
        updateActiveEmailHeader();
        document.querySelectorAll(".inbox-item").forEach(i => i.classList.remove("active"));
        item.classList.add("active");
        
        // Switch to trace tab and run
        document.querySelector("[data-tab='trace']").click();
        startAgentStream();
      };

      container.appendChild(item);
    });
  } catch (e) {
    container.innerHTML = `<div style="color: var(--danger); font-size: 12px;">Failed to load inbox from ${activeBackendUrl}. Is backend running?</div>`;
  }
}

// 6. Followups Loader
async function loadFollowups() {
  const container = document.getElementById("followups-list-container");
  try {
    const res = await fetch(`${activeBackendUrl}/api/followups`);
    if (!res.ok) throw new Error();
    const data = await res.json();
    const items = data.followups || [];

    if (items.length === 0) {
      container.innerHTML = `<div style="color: var(--text-muted); font-size: 12px;">No overdue obligations detected. All deadlines on track!</div>`;
      return;
    }

    container.innerHTML = "";
    items.forEach(task => {
      const card = document.createElement("div");
      card.className = `task-card ${task.is_overdue ? 'overdue' : ''}`;
      card.innerHTML = `
        <div class="task-desc">${task.description}</div>
        <div class="task-meta">
          <span>Assignee: ${task.assignee}</span>
          <span>Due: ${task.due_date ? task.due_date.split('T')[0] : 'Inferred'}</span>
        </div>
      `;
      container.appendChild(card);
    });
  } catch (e) {
    container.innerHTML = `<div style="color: var(--danger); font-size: 12px;">Failed to load follow-ups.</div>`;
  }
}

// Event Listeners
document.getElementById("analyze-btn").addEventListener("click", startAgentStream);
document.getElementById("refresh-followups-btn").addEventListener("click", loadFollowups);

// Google Auth & Live Sync Handlers
const googleAuthBtn = document.getElementById("google-auth-btn");
if (googleAuthBtn) {
  googleAuthBtn.addEventListener("click", () => {
    window.open(`${activeBackendUrl}/api/auth/google/login`, "KairoGoogleAuth", "width=500,height=600");
  });
}

const syncGmailBtn = document.getElementById("sync-gmail-btn");
if (syncGmailBtn) {
  syncGmailBtn.addEventListener("click", async () => {
    syncGmailBtn.innerText = "⏳ Syncing...";
    try {
      const res = await fetch(`${activeBackendUrl}/api/gmail/sync`, { method: "POST" });
      const data = await res.json();
      if (res.ok) {
        alert(`Successfully synced ${data.synced_count} real emails from your Gmail inbox!`);
        loadInboxQueue();
      } else {
        alert(data.detail || "Please connect your Google Account first.");
      }
    } catch (e) {
      alert("Failed to connect to backend server.");
    } finally {
      syncGmailBtn.innerText = "🔄 Sync Live Gmail";
    }
  });
}

// Window message listener from Google Auth popup
window.addEventListener("message", (event) => {
  if (event.data && event.data.type === "KAIRO_GOOGLE_AUTH_SUCCESS") {
    checkGoogleAuthStatus();
    loadInboxQueue();
  }
});

// Listen for broadcasted emails from content script
chrome.runtime.onMessage.addListener((request) => {
  if (request.type === "BROADCAST_EMAIL_SELECTED" && request.email) {
    currentActiveEmail = request.email;
    updateActiveEmailHeader();
    document.querySelector("[data-tab='trace']").click();
    startAgentStream();
  }
});

document.addEventListener("DOMContentLoaded", initSidePanel);
