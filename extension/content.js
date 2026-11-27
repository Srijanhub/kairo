/**
 * Kairo Content Script (Gmail & Demo DOM Integration)
 * DEFENSIVE SELECTORS: Isolates DOM queries, injects action triggers and priority badges.
 * ZERO LLM API KEYS AND ZERO DIRECT GMAIL SENDS.
 */

(function () {
  const GMAIL_SELECTORS = {
    subject: [
      "#kairo-email-subject",
      "h2.hP",
      "[data-thread-perm-id] h2",
      "div[role='main'] h2",
      "div.ha h2",
      "span.bqe"
    ],
    sender: [
      "#kairo-email-sender",
      "span.gD",
      "span[email]",
      "span[data-hovercard-id]",
      "div.gE.iv.gt span.gD",
      "div[role='listitem']:last-child span.gD"
    ],
    body: [
      "#kairo-email-body",
      "div.a3s.aiL",
      "div.ii.gt div.a3s",
      "div[role='listitem']:last-child div.a3s",
      "div.adP"
    ],
    toolbar: [
      "#kairo-thread-container",
      "div[role='toolbar']",
      "div.G-Ni.J-J5-Ji",
      "div.ha",
      "div.ade"
    ],
    replyBox: [
      "#kairo-reply-box",
      "div[role='textbox'][aria-label*='Reply' i]",
      "div[role='textbox'][aria-label*='Message' i]",
      "div.editable[aria-label*='Reply' i]",
      "div.Am.Al.editable",
      "textarea.reply-box"
    ],
    inboxRow: [
      "tr.zA",
      "div[role='row'][tabindex='-1']",
      ".email-row"
    ]
  };

  function queryFirst(selectors, root = document) {
    for (const selector of selectors) {
      try {
        const el = root.querySelector(selector);
        if (el) return el;
      } catch (e) {}
    }
    return null;
  }

  function extractActiveThread() {
    const subjectEl = queryFirst(GMAIL_SELECTORS.subject);
    const subject = subjectEl ? subjectEl.textContent.trim() : "";
    if (!subject) return null;

    const senderEl = queryFirst(GMAIL_SELECTORS.sender);
    let rawSender = senderEl ? senderEl.textContent.trim() : "Unknown Sender";
    let senderEmail = senderEl ? senderEl.getAttribute("email") || "" : "";
    let senderName = rawSender;

    const emailMatch = rawSender.match(/<([^>]+)>/);
    if (emailMatch) {
      senderEmail = emailMatch[1];
      senderName = rawSender.replace(/<[^>]+>/, "").trim();
    } else if (rawSender.includes("@")) {
      senderEmail = rawSender;
      senderName = rawSender.split("@")[0];
    }

    const bodyEl = queryFirst(GMAIL_SELECTORS.body);
    const body = bodyEl ? (bodyEl.innerText || bodyEl.textContent || "").trim() : "";

    let threadId = "thread-active";
    const hashMatch = window.location.hash.match(/[#/]([a-zA-Z0-9_-]{16,})/);
    if (hashMatch) {
      threadId = hashMatch[1];
    } else {
      let hash = 0;
      const str = subject + senderEmail;
      for (let i = 0; i < str.length; i++) {
        hash = (hash << 5) - hash + str.charCodeAt(i);
        hash |= 0;
      }
      threadId = "thread-" + Math.abs(hash).toString(16);
    }

    return {
      id: threadId,
      thread_id: threadId,
      subject,
      sender: senderEmail || "unknown@domain.com",
      sender_name: senderName || "Colleague",
      body: body || "No content extracted.",
      timestamp: new Date().toISOString()
    };
  }

  function injectToolbarButton() {
    if (document.getElementById("kairo-injected-btn")) return;
    const toolbar = queryFirst(GMAIL_SELECTORS.toolbar);
    if (!toolbar) return;

    const btn = document.createElement("button");
    btn.id = "kairo-injected-btn";
    btn.innerHTML = `<span style="color: #f59e0b; font-weight: bold;">⚡</span> Open in Kairo`;
    btn.setAttribute("title", "Analyze email with Kairo multi-agent assistant");

    btn.style.cssText = `
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: #0d282a;
      color: #cbd5e1;
      border: 1px solid #f59e0b;
      border-radius: 6px;
      padding: 5px 12px;
      font-size: 12px;
      font-weight: 700;
      cursor: pointer;
      margin-left: 10px;
      transition: all 0.2s ease;
      z-index: 9999;
    `;

    btn.onmouseenter = () => {
      btn.style.background = "#113437";
      btn.style.boxShadow = "0 0 8px rgba(245, 158, 11, 0.4)";
    };
    btn.onmouseleave = () => {
      btn.style.background = "#0d282a";
      btn.style.boxShadow = "none";
    };

    btn.onclick = (e) => {
      e.preventDefault();
      e.stopPropagation();

      const thread = extractActiveThread();
      if (thread) {
        chrome.runtime.sendMessage({
          type: "BROADCAST_EMAIL_SELECTED",
          email: thread
        });
        chrome.runtime.sendMessage({ type: "OPEN_SIDEPANEL" });
      }
    };

    if (toolbar.firstChild) {
      toolbar.insertBefore(btn, toolbar.firstChild);
    } else {
      toolbar.appendChild(btn);
    }
  }

  function injectInboxBadges() {
    const rows = document.querySelectorAll(GMAIL_SELECTORS.inboxRow[0]);
    rows.forEach(row => {
      if (row.querySelector(".kairo-priority-badge")) return;
      const rowText = (row.textContent || "").toLowerCase();
      let badgeHtml = "";

      if (rowText.includes("urgent") || rowText.includes("board review") || rowText.includes("sarah jenkins")) {
        badgeHtml = `<span class="kairo-priority-badge" style="background: rgba(245, 158, 11, 0.15); border: 1px solid #f59e0b; color: #f59e0b; font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 4px; margin-right: 6px;">VIP 🔥</span>`;
      } else if (rowText.includes("contract") || rowText.includes("action needed") || rowText.includes("security")) {
        badgeHtml = `<span class="kairo-priority-badge" style="background: rgba(56, 189, 248, 0.15); border: 1px solid #38bdf8; color: #38bdf8; font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 4px; margin-right: 6px;">High ⚡</span>`;
      }

      if (badgeHtml) {
        const titleCell = row.querySelector("span.bqe") || row.querySelector("div.y6") || row;
        const span = document.createElement("span");
        span.innerHTML = badgeHtml;
        titleCell.prepend(span);
      }
    });
  }

  function insertApprovedDraft(draftText) {
    const replyBox = queryFirst(GMAIL_SELECTORS.replyBox);
    if (!replyBox) return false;

    if (replyBox instanceof HTMLTextAreaElement || replyBox instanceof HTMLInputElement) {
      replyBox.value = draftText;
      replyBox.dispatchEvent(new Event("input", { bubbles: true }));
      replyBox.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    } else if (replyBox instanceof HTMLElement) {
      replyBox.innerText = draftText;
      replyBox.dispatchEvent(new Event("input", { bubbles: true }));
      replyBox.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    }
    return false;
  }

  // Cross-context messaging
  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request.action === "GET_CURRENT_EMAIL") {
      const email = extractActiveThread();
      sendResponse({ success: Boolean(email), email });
      return;
    }

    if (request.action === "INSERT_APPROVED_DRAFT") {
      const inserted = insertApprovedDraft(request.draft);
      sendResponse({ success: inserted });
      return;
    }
  });

  // Page level messaging (for demo.html)
  window.addEventListener("message", (event) => {
    if (event.data && event.data.type === "KAIRO_PROCESS_EMAIL") {
      chrome.runtime.sendMessage({
        type: "BROADCAST_EMAIL_SELECTED",
        email: event.data.email
      });
      chrome.runtime.sendMessage({ type: "OPEN_SIDEPANEL" });
    }
    if (event.data && event.data.type === "KAIRO_INSERT_DRAFT") {
      insertApprovedDraft(event.data.draft);
    }
  });

  // Run on page load & observe mutations
  function runPass() {
    injectToolbarButton();
    injectInboxBadges();
  }

  runPass();
  const observer = new MutationObserver(() => runPass());
  observer.observe(document.body, { childList: true, subtree: true });

  console.log("[Kairo] Content script active with defensive DOM observers.");
})();
