/**
 * Isolated Defensive Gmail DOM Selectors
 * Gmail frequently updates obfuscated CSS classes.
 * Each DOM target defines a priority cascade of selectors with semantic and aria fallbacks.
 */

export const GMAIL_SELECTORS = {
  // Email / Thread Subject
  subject: [
    "#kairo-email-subject",                         // Demo page fixture
    "h2.hP",                                       // Classic Gmail active thread title
    "[data-thread-perm-id] h2",                     // Permanent thread container
    "div[role='main'] h2",                         // Semantic main container heading
    "div.ha h2",                                   // Header area
    "span.bqe"                                     // Subject in list view preview
  ],

  // Sender Name & Email Address
  sender: [
    "#kairo-email-sender",                          // Demo page fixture
    "span.gD",                                     // Standard Gmail sender name span
    "span[email]",                                 // Any element carrying email attribute
    "span[data-hovercard-id]",                     // Contact hovercard trigger
    "div.gE.iv.gt span.gD",                        // Detailed message header
    "div[role='listitem']:last-child span.gD"      // Latest message in thread
  ],

  // Email Body Text
  body: [
    "#kairo-email-body",                            // Demo page fixture
    "div.a3s.aiL",                                 // Standard Gmail message content body
    "div.ii.gt div.a3s",                           // Expanded message wrapper
    "div[role='listitem']:last-child div.a3s",     // Latest message body in thread
    "div.adP"                                      // Inner text block
  ],

  // Toolbar Action Bar for Button Injection
  toolbar: [
    "#kairo-thread-container",                      // Demo page header container
    "div[role='toolbar']",                         // Main Gmail action bar
    "div.G-Ni.J-J5-Ji",                            // Top navigation toolbar
    "div.ha",                                      // Email subject header container
    "div.ade"                                      // Message action button group
  ],

  // Reply Compose Box for Draft Insertion
  replyBox: [
    "#kairo-reply-box",                             // Demo page textarea
    "div[role='textbox'][aria-label*='Reply' i]",  // Gmail inline reply textarea
    "div[role='textbox'][aria-label*='Message' i]",// Gmail compose body
    "div.editable[aria-label*='Reply' i]",         // Rich text editable container
    "div.Am.Al.editable",                          // Obfuscated reply contenteditable
    "textarea.reply-box"                           // Generic fallback
  ],

  // Inbox Thread Rows for Priority Badge Injection
  inboxRow: [
    "tr.zA",                                       // Standard Gmail inbox row
    "div[role='row'][tabindex='-1']",              // Virtual list row
    ".email-row"                                   // Generic row fallback
  ]
};

/**
 * Executes a selector fallback chain on a given root element.
 * Returns the first matching element found, or null.
 */
export function queryFirst(selectors: string[], root: Document | Element = document): Element | null {
  for (const selector of selectors) {
    try {
      const el = root.querySelector(selector);
      if (el) return el;
    } catch (e) {
      // Ignore invalid or deprecated syntax in older engines
    }
  }
  return null;
}
