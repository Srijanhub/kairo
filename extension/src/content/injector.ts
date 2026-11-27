import { GMAIL_SELECTORS, queryFirst } from "./selectors";
import { extractActiveThread } from "./extractor";

export class GmailInjector {
  /**
   * Injects the Kairo Action Button into the Gmail thread toolbar.
   */
  static injectToolbarButton() {
    if (document.getElementById("kairo-injected-btn")) return;

    const toolbar = queryFirst(GMAIL_SELECTORS.toolbar);
    if (!toolbar) return;

    const btn = document.createElement("button");
    btn.id = "kairo-injected-btn";
    btn.innerHTML = `<span style="color: #f59e0b;">⚡</span> Open in Kairo`;
    btn.setAttribute("title", "Analyze email with Kairo multi-agent assistant");

    // Styling: Dark petrol-teal with amber-gold accent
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
      btn.style.transform = "translateY(-1px)";
      btn.style.boxShadow = "0 0 8px rgba(245, 158, 11, 0.4)";
    };
    btn.onmouseleave = () => {
      btn.style.background = "#0d282a";
      btn.style.transform = "none";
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

    // Insert at front or append
    if (toolbar.firstChild) {
      toolbar.insertBefore(btn, toolbar.firstChild);
    } else {
      toolbar.appendChild(btn);
    }
  }

  /**
   * Injects priority badges into Gmail inbox rows.
   */
  static injectInboxBadges() {
    const rows = document.querySelectorAll(GMAIL_SELECTORS.inboxRow[0]);
    rows.forEach(row => {
      if (row.querySelector(".kairo-priority-badge")) return;

      const rowText = row.textContent?.toLowerCase() || "";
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

  /**
   * Inserts the human-approved draft into Gmail's reply compose container.
   */
  static insertApprovedDraft(draftText: string): boolean {
    const replyBox = queryFirst(GMAIL_SELECTORS.replyBox);
    if (!replyBox) return false;

    if (replyBox instanceof HTMLTextAreaElement || replyBox instanceof HTMLInputElement) {
      replyBox.value = draftText;
      replyBox.dispatchEvent(new Event("input", { bubbles: true }));
      replyBox.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    } else if (replyBox instanceof HTMLElement) {
      // Contenteditable div in Gmail compose
      replyBox.innerText = draftText;
      replyBox.dispatchEvent(new Event("input", { bubbles: true }));
      replyBox.dispatchEvent(new Event("change", { bubbles: true }));
      return true;
    }
    return false;
  }
}
