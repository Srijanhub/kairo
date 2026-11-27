/**
 * Kairo Background Service Worker (Manifest V3)
 * STRICTLY STATELESS: State is persisted in chrome.storage.local, never in memory.
 * CONTAINS NO LLM API KEYS AND NO GMAIL SEND CALLS.
 */

const DEFAULT_SETTINGS = {
  backendUrl: "https://kairo-wy6s.onrender.com",
  demoMode: false,
  autoTriage: true,
  checkIntervalMinutes: 5
};

// Lifecycle: Install & Update
chrome.runtime.onInstalled.addListener(async (details) => {
  console.log("[Kairo Service Worker] Installed:", details.reason);
  
  // Set default storage values if not already present
  const stored = await chrome.storage.local.get("kairo_settings");
  if (!stored.kairo_settings) {
    await chrome.storage.local.set({ kairo_settings: DEFAULT_SETTINGS });
  }

  // Setup periodic background alarm for overdue follow-up reminders (Behavior #8)
  chrome.alarms.create("kairo_followup_check", {
    periodInMinutes: DEFAULT_SETTINGS.checkIntervalMinutes
  });

  // Enable side panel on all tabs
  if (chrome.sidePanel && chrome.sidePanel.setPanelBehavior) {
    chrome.sidePanel.setPanelBehavior({ openPanelOnActionClick: true }).catch(() => {});
  }
});

// Periodic Alarm Listener: Checks for overdue follow-up obligations
chrome.alarms.onAlarm.addListener(async (alarm) => {
  if (alarm.name === "kairo_followup_check") {
    console.log("[Kairo Service Worker] Running periodic overdue check alarm...");
    const { kairo_settings } = await chrome.storage.local.get("kairo_settings");
    const backendUrl = (kairo_settings && kairo_settings.backendUrl) || "https://kairo-wy6s.onrender.com";

    try {
      const response = await fetch(`${backendUrl}/api/followups`);
      if (response.ok) {
        const data = await response.json();
        const overdue = (data.followups || []).filter(item => item.is_overdue);
        
        if (overdue.length > 0) {
          // Trigger Chrome Notification
          chrome.notifications && chrome.notifications.create({
            type: "basic",
            iconUrl: "icons/icon48.png",
            title: `Kairo: ${overdue.length} Action Items Overdue`,
            message: `Overdue obligation: ${overdue[0].description} (${overdue[0].email_subject})`,
            priority: 2
          });
        }
      }
    } catch (err) {
      console.warn("[Kairo Service Worker] Follow-up check skipped (backend unreachable)");
    }
  }
});

// Cross-Context Message Router (Content script <-> Popup <-> Side Panel)
chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
  if (request.type === "CHECK_BACKEND_HEALTH") {
    chrome.storage.local.get("kairo_settings").then(async ({ kairo_settings }) => {
      const url = (kairo_settings && kairo_settings.backendUrl) || "https://kairo-wy6s.onrender.com";
      try {
        const res = await fetch(`${url}/api/health`);
        const data = await res.json();
        sendResponse({ connected: true, data });
      } catch (e) {
        sendResponse({ connected: false, error: e.message });
      }
    });
    return true; // Keep message channel open for async response
  }

  if (request.type === "OPEN_SIDEPANEL") {
    if (chrome.sidePanel && chrome.sidePanel.open && sender.tab) {
      chrome.sidePanel.open({ tabId: sender.tab.id }).then(() => {
        sendResponse({ success: true });
      }).catch(err => {
        sendResponse({ success: false, error: err.message });
      });
      return true;
    }
  }

  if (request.type === "BROADCAST_EMAIL_SELECTED") {
    // Save actively viewed email to storage so sidepanel picks it up immediately
    chrome.storage.local.set({ kairo_active_email: request.email });
    sendResponse({ success: true });
  }
});
