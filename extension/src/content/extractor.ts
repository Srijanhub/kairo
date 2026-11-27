import { GMAIL_SELECTORS, queryFirst } from "./selectors";

export interface ExtractedEmail {
  id: string;
  thread_id: string;
  subject: string;
  sender: string;
  sender_name: string;
  body: string;
  timestamp: string;
}

export function extractActiveThread(): ExtractedEmail | null {
  // 1. Extract Subject
  const subjectEl = queryFirst(GMAIL_SELECTORS.subject);
  const subject = subjectEl ? subjectEl.textContent?.trim() || "" : "";
  if (!subject) return null; // Not currently viewing an email thread

  // 2. Extract Sender
  const senderEl = queryFirst(GMAIL_SELECTORS.sender);
  let rawSender = senderEl ? senderEl.textContent?.trim() || "" : "Unknown Sender";
  let senderEmail = senderEl?.getAttribute("email") || "";
  let senderName = rawSender;

  // Parse "Name <email@domain.com>" format if combined
  const emailMatch = rawSender.match(/<([^>]+)>/);
  if (emailMatch) {
    senderEmail = emailMatch[1];
    senderName = rawSender.replace(/<[^>]+>/, "").trim();
  } else if (rawSender.includes("@")) {
    senderEmail = rawSender;
    senderName = rawSender.split("@")[0];
  }

  // 3. Extract Body Text
  const bodyEl = queryFirst(GMAIL_SELECTORS.body);
  const body = bodyEl ? (bodyEl as HTMLElement).innerText?.trim() || "" : "";

  // 4. Derive Thread ID from URL hash or DOM
  let threadId = "thread-active";
  const hashMatch = window.location.hash.match(/[#/]([a-zA-Z0-9_-]{16,})/);
  if (hashMatch) {
    threadId = hashMatch[1];
  } else {
    // Generate deterministic ID from subject + sender
    threadId = "thread-" + Math.abs(hashCode(subject + senderEmail)).toString(16);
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

function hashCode(str: string): number {
  let hash = 0;
  for (let i = 0; i < str.length; i++) {
    hash = (hash << 5) - hash + str.charCodeAt(i);
    hash |= 0;
  }
  return hash;
}
