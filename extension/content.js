/**
 * Kairo Content Script (Gmail & Demo DOM Integration)
 * DEFENSIVE SELECTORS: Isolates DOM queries, injects action triggers and priority badges.
 * ZERO LLM API KEYS AND ZERO DIRECT GMAIL SENDS.
 */

console.log("[Kairo] Content script injected on", window.location.href);

// Listen for messages from the web page (e.g. demo.html) or background script
window.addEventListener("message", (event) => {
  if (event.data && event.data.type === "KAIRO_PROCESS_EMAIL") {
    console.log("[Kairo] Received email event from page:", event.data.email);
    chrome.runtime.sendMessage({
      type: "BROADCAST_EMAIL_SELECTED",
      email: event.data.email
    });
  }
});
