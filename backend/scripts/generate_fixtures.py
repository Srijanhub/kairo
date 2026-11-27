import os
import json
from datetime import datetime

FIXTURES_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "../fixtures"))
os.makedirs(FIXTURES_DIR, exist_ok=True)

# 1. 40 Synthetic Emails
emails = [
    # Demo Email
    {
        "id": "email-001",
        "thread_id": "thread-001",
        "sender": "s.jenkins@vanguard-ventures.com",
        "sender_name": "Sarah Jenkins",
        "recipient": "alex@kairo.ai",
        "subject": "Urgent: Q4 Board Review reschedule & slide deck review",
        "body": "Hi Alex,\n\nGiven the recent Q4 numbers, we need to push our Board Review meeting from Wednesday to Thursday at 2:00 PM. Please confirm if that slot works on your calendar.\n\nAlso, can you review the latest pitch deck draft attached and verify our net retention metrics before the call? We need these numbers locked down by Wednesday 5 PM.\n\nThanks,\nSarah",
        "date": "2026-11-27T09:15:00Z",
        "category": "VIP",
        "priority": 5,
        "status": "unread"
    },
    # VIP & Executive Decisions
    {
        "id": "email-002",
        "thread_id": "thread-002",
        "sender": "david.chen@kairo.ai",
        "sender_name": "David Chen (CEO)",
        "recipient": "alex@kairo.ai",
        "subject": "Action needed: Series B Term Sheet review",
        "body": "Alex, Sequoia just sent over the draft term sheet for our Series B. We have a 48-hour exclusivity window. Please review Section 4 on liquidation preferences and email me your comments before noon tomorrow.",
        "date": "2026-11-27T08:30:00Z",
        "category": "VIP",
        "priority": 5,
        "status": "unread"
    },
    {
        "id": "email-003",
        "thread_id": "thread-003",
        "sender": "rachel.adams@enterprise-client.com",
        "sender_name": "Rachel Adams",
        "recipient": "alex@kairo.ai",
        "subject": "Enterprise contract signature blocked - need legal clarification",
        "body": "Alex, our legal team flagged clause 11.2 regarding data retention. If we can get written confirmation of 30-day purge cycles today, we can execute the $120k agreement before month-end.",
        "date": "2026-11-27T07:45:00Z",
        "category": "VIP",
        "priority": 5,
        "status": "unread"
    },
    {
        "id": "email-004",
        "thread_id": "thread-004",
        "sender": "elena.rostova@advisors.io",
        "sender_name": "Elena Rostova",
        "recipient": "alex@kairo.ai",
        "subject": "Advisory board sync notes & introduction to Stripe VP",
        "body": "Hi Alex, great catching up yesterday. I just introduced you to Patrick at Stripe for the payments partnership. Let me know when you connect so I can share additional context on their roadmap.",
        "date": "2026-11-26T18:20:00Z",
        "category": "VIP",
        "priority": 4,
        "status": "unread"
    },
    # Scheduling & Meeting Negotiations
    {
        "id": "email-005",
        "thread_id": "thread-005",
        "sender": "marcus.vance@designpartner.co",
        "sender_name": "Marcus Vance",
        "recipient": "alex@kairo.ai",
        "subject": "Q1 Brand Refresh & Design System presentation sync",
        "body": "Hi Alex, our creative team has finalized the design tokens and component mockups. Can we schedule a 45-minute review session next Monday afternoon between 2:00 PM and 4:00 PM?",
        "date": "2026-11-26T16:00:00Z",
        "category": "Meeting Request",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-006",
        "thread_id": "thread-006",
        "sender": "tom.hanks@recruiting-partners.com",
        "sender_name": "Tom Hanks",
        "recipient": "alex@kairo.ai",
        "subject": "Interview scheduling: Principal ML Architect finalist",
        "body": "Alex, candidate Maya Patel passed all technical screens with flying colors. We want to schedule her final 45-min Founder Alignment interview for Thursday morning at 10:30 AM. Does that work for you?",
        "date": "2026-11-26T14:15:00Z",
        "category": "Meeting Request",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-007",
        "thread_id": "thread-007",
        "sender": "linda.wu@databank.org",
        "sender_name": "Linda Wu",
        "recipient": "alex@kairo.ai",
        "subject": "Quick demo of Databank API integration",
        "body": "Hey Alex, following up on our chat at AI Summit. Are you free for a 20-minute Zoom call this Friday at 11:00 AM to see the live integration demo?",
        "date": "2026-11-26T11:00:00Z",
        "category": "Meeting Request",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-008",
        "thread_id": "thread-008",
        "sender": "kevin.hart@seedfund.vc",
        "sender_name": "Kevin Hart",
        "recipient": "alex@kairo.ai",
        "subject": "Coffee catch-up in SOMA next week?",
        "body": "Alex! Hope all is well. I'll be in SF next Wednesday and Thursday. Would love to grab 30 mins of coffee around South Park if you have availability.",
        "date": "2026-11-25T19:30:00Z",
        "category": "Meeting Request",
        "priority": 2,
        "status": "unread"
    },
    {
        "id": "email-009",
        "thread_id": "thread-009",
        "sender": "zoe.kravitz@pressrelease.com",
        "sender_name": "Zoe Kravitz",
        "recipient": "alex@kairo.ai",
        "subject": "TechCrunch feature interview scheduling",
        "body": "Hi Alex, we are locking down the editorial calendar for next month's AI Infrastructure feature. Can we do a 30-minute recorded phone interview on Tuesday at 3:00 PM EST?",
        "date": "2026-11-25T15:45:00Z",
        "category": "Meeting Request",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-010",
        "thread_id": "thread-010",
        "sender": "brian.cox@compliance-audit.com",
        "sender_name": "Brian Cox",
        "recipient": "alex@kairo.ai",
        "subject": "SOC2 Type II Audit Kickoff Meeting",
        "body": "Hi Alex, our audit team needs to schedule the official walkthrough with your security leads. Please offer three 1-hour slots during the week of Dec 4th.",
        "date": "2026-11-25T10:10:00Z",
        "category": "Meeting Request",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-011",
        "thread_id": "thread-011",
        "sender": "sophia.lor@growthventures.net",
        "sender_name": "Sophia Lor",
        "recipient": "alex@kairo.ai",
        "subject": "Portfolio CEO Dinner RSVP - Dec 12",
        "body": "Alex, you're cordially invited to our annual Winter Portfolio CEO Dinner on Dec 12 at 7:00 PM in San Francisco. Please reply by Friday to confirm your attendance and dietary restrictions.",
        "date": "2026-11-24T18:00:00Z",
        "category": "Meeting Request",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-012",
        "thread_id": "thread-012",
        "sender": "clark.kent@dailyplanet-tech.com",
        "sender_name": "Clark Kent",
        "recipient": "alex@kairo.ai",
        "subject": "Podcast Invitation: The Autonomous Agent Revolution",
        "body": "Hi Alex, we'd love to host you on episode #142 of our podcast to discuss multi-agent systems and Inbox Zero. Recording takes 45 minutes over Riverside.fm. Are you open to joining in December?",
        "date": "2026-11-24T14:00:00Z",
        "category": "Meeting Request",
        "priority": 2,
        "status": "unread"
    },
    # Multi-Request & Task Delegation
    {
        "id": "email-013",
        "thread_id": "thread-013",
        "sender": "priya.sharma@kairo.ai",
        "sender_name": "Priya Sharma (VP Ops)",
        "recipient": "alex@kairo.ai",
        "subject": "3 action items for new office lease and payroll provider switch",
        "body": "Alex, please tackle these three items by end of week:\n1. Review and sign the sublease agreement with WeWork (attached).\n2. Approve the Gusto migration proposal before Friday 5 PM.\n3. Send over updated emergency contact info for the insurance carrier.",
        "date": "2026-11-27T08:10:00Z",
        "category": "Action Required",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-014",
        "thread_id": "thread-014",
        "sender": "sam.altman-fan@kairo.ai",
        "sender_name": "Carlos Gomez (Lead Eng)",
        "recipient": "alex@kairo.ai",
        "subject": "Database migration checklist & maintenance window approval",
        "body": "Alex, we need your sign-off to execute the Postgres 16 partition migration this Saturday at 2:00 AM UTC. Also, could you notify customer success regarding the 15-minute expected downtime and update the status page?",
        "date": "2026-11-26T20:00:00Z",
        "category": "Action Required",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-015",
        "thread_id": "thread-015",
        "sender": "jessica.alba@cloudpartners.com",
        "sender_name": "Jessica Alba",
        "recipient": "alex@kairo.ai",
        "subject": "GCP credits renewal & joint case study deliverables",
        "body": "Hi Alex, to release the $100k GCP startup credits, Google requires two things: 1) countersigned joint marketing case study draft, and 2) architect review call with their AI specialist. Can you send the signed PDF and propose dates?",
        "date": "2026-11-26T15:30:00Z",
        "category": "Action Required",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-016",
        "thread_id": "thread-016",
        "sender": "nathan.drake@kairo.ai",
        "sender_name": "Nathan Drake (Product)",
        "recipient": "alex@kairo.ai",
        "subject": "User feedback summary: 3 urgent feature requests from beta testers",
        "body": "Hey Alex, beta cohort #4 submitted their review: 1) They need dark mode support, 2) Export to CSV for email triage reports, and 3) Custom keyboard shortcuts. Let me know which ones we should prioritize for v1 launch.",
        "date": "2026-11-25T17:15:00Z",
        "category": "Action Required",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-017",
        "thread_id": "thread-017",
        "sender": "hannah.montana@talentagency.com",
        "sender_name": "Hannah Montana",
        "recipient": "alex@kairo.ai",
        "subject": "Hiring pipeline: 4 engineering candidates require offer approval",
        "body": "Alex, we have 4 candidates waiting on formal compensation packages. Please review the compensation breakdown in the attached sheet and let me know if base salaries match our equity benchmarks.",
        "date": "2026-11-25T11:45:00Z",
        "category": "Action Required",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-018",
        "thread_id": "thread-018",
        "sender": "security-team@kairo.ai",
        "sender_name": "Security Bot",
        "recipient": "alex@kairo.ai",
        "subject": "Action Required: Complete mandatory Q4 security compliance training",
        "body": "This is a reminder that all employees must complete the 15-minute phishing and SOC2 refresher course by November 30, 2026. Please click the link to finish the quiz.",
        "date": "2026-11-24T09:00:00Z",
        "category": "Action Required",
        "priority": 3,
        "status": "unread"
    },
    # Invoices, Billing & Contracts
    {
        "id": "email-019",
        "thread_id": "thread-019",
        "sender": "no-reply-aws@amazon.com",
        "sender_name": "Amazon Web Services",
        "recipient": "alex@kairo.ai",
        "subject": "AWS Budget Alert: Actual spend exceeded 85% of monthly threshold",
        "body": "Your AWS account exceeded $4,250 of your $5,000 monthly forecast. Primary drivers: Amazon Bedrock API calls and EC2 GPU instances in us-east-1. Review CloudWatch metrics to adjust capacity.",
        "date": "2026-11-27T06:00:00Z",
        "category": "Billing",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-020",
        "thread_id": "thread-020",
        "sender": "billing@openai.com",
        "sender_name": "OpenAI Accounts",
        "recipient": "alex@kairo.ai",
        "subject": "Invoice #INV-2026-8819 for API usage",
        "body": "Your invoice for $1,420.50 for the period Nov 1 - Nov 25 has been automatically billed to credit card ending in 4022. You can view itemized token usage on the developer dashboard.",
        "date": "2026-11-26T04:00:00Z",
        "category": "Billing",
        "priority": 2,
        "status": "unread"
    },
    {
        "id": "email-021",
        "thread_id": "thread-021",
        "sender": "renewals@figma.com",
        "sender_name": "Figma Renewals",
        "recipient": "alex@kairo.ai",
        "subject": "Figma Enterprise annual renewal quote for 15 seats",
        "body": "Hi Alex, your team's Figma subscription expires on Dec 15. Attached is the renewal quote with our multi-year discount. Please countersign before Dec 1 to lock in the 15% rate reduction.",
        "date": "2026-11-25T13:00:00Z",
        "category": "Billing",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-022",
        "thread_id": "thread-022",
        "sender": "docusign@docusign.net",
        "sender_name": "DocuSign System",
        "recipient": "alex@kairo.ai",
        "subject": "Please DocuSign: Mutual Non-Disclosure Agreement with Snowflake Inc.",
        "body": "Snowflake Legal has sent you 'Mutual NDA - Kairo & Snowflake' for review and electronic signature. Please review clauses on confidentiality duration and sign.",
        "date": "2026-11-24T16:20:00Z",
        "category": "Action Required",
        "priority": 4,
        "status": "unread"
    },
    # Engineering & Product Updates
    {
        "id": "email-023",
        "thread_id": "thread-023",
        "sender": "notifications@github.com",
        "sender_name": "GitHub Actions",
        "recipient": "alex@kairo.ai",
        "subject": "[Failed] Run #481: Build & integration test suite on main branch",
        "body": "Workflow 'CI/CD Pipeline' failed on commit 4a9f812. Failure in test_agent_interrupt_gate: AssertionError: checkpoint was not persisted. See attached log trace.",
        "date": "2026-11-27T08:50:00Z",
        "category": "Engineering",
        "priority": 4,
        "status": "unread"
    },
    {
        "id": "email-024",
        "thread_id": "thread-024",
        "sender": "alerts@sentry.io",
        "sender_name": "Sentry Alerts",
        "recipient": "alex@kairo.ai",
        "subject": "Issue Alert: RateLimitExceeded in GroqFallbackRouter",
        "body": "Sentry captured 24 events in the last 15 minutes: HTTP 429 Too Many Requests from api.groq.com. Handled gracefully by exponential backoff, but slot utilization reached 94%.",
        "date": "2026-11-27T07:10:00Z",
        "category": "Engineering",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-025",
        "thread_id": "thread-025",
        "sender": "devops@kairo.ai",
        "sender_name": "Kairo DevOps",
        "recipient": "alex@kairo.ai",
        "subject": "Scheduled Database Maintenance Notice: Sunday 03:00 AM PST",
        "body": "Our infrastructure team will perform rolling OS security updates on primary replica DB nodes this Sunday between 03:00 and 04:00 AM PST. No write downtime is expected.",
        "date": "2026-11-26T12:00:00Z",
        "category": "Engineering",
        "priority": 2,
        "status": "unread"
    },
    {
        "id": "email-026",
        "thread_id": "thread-026",
        "sender": "victor.von@kairo.ai",
        "sender_name": "Victor Von (QA)",
        "recipient": "alex@kairo.ai",
        "subject": "Chrome Extension MV3 manifest audit & permissions review",
        "body": "Alex, completed security scan of our manifest.json. Verified minimal host permissions for mail.google.com and localhost. Content scripts have zero external CDN scripts.",
        "date": "2026-11-25T16:00:00Z",
        "category": "Engineering",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-027",
        "thread_id": "thread-027",
        "sender": "release-bot@kairo.ai",
        "sender_name": "Release Bot",
        "recipient": "alex@kairo.ai",
        "subject": "Release v1.2.0 deployed to staging environment",
        "body": "Changelog for v1.2.0: 1) LangGraph interrupt approval gate, 2) ChromaDB tone matching, 3) SSE trace stream endpoint. Smoke test status: 100% passing.",
        "date": "2026-11-24T22:00:00Z",
        "category": "Engineering",
        "priority": 2,
        "status": "unread"
    },
    # Newsletters & Digests
    {
        "id": "email-028",
        "thread_id": "thread-028",
        "sender": "digest@tldr.tech",
        "sender_name": "TLDR Tech",
        "recipient": "alex@kairo.ai",
        "subject": "TLDR: Google announces Gemini 2.0, DeepSeek releases open-weights",
        "body": "Daily tech digest: DeepSeek drops 671B model, open-weights benchmark gains, and Chrome MV3 migration best practices for developers. Read the full summary inside.",
        "date": "2026-11-27T05:30:00Z",
        "category": "Newsletter",
        "priority": 1,
        "status": "unread"
    },
    {
        "id": "email-029",
        "thread_id": "thread-029",
        "sender": "newsletter@latent.space",
        "sender_name": "Latent Space",
        "recipient": "alex@kairo.ai",
        "subject": "The Architecture of Modern AI Agents: State Machines vs Loops",
        "body": "In this deep dive, swyx and Alessio analyze why LangGraph and deterministic DAG state machines are replacing naive autonomous loops in enterprise production.",
        "date": "2026-11-26T08:00:00Z",
        "category": "Newsletter",
        "priority": 2,
        "status": "unread"
    },
    {
        "id": "email-030",
        "thread_id": "thread-030",
        "sender": "news@ycombinator.com",
        "sender_name": "Hacker News Digest",
        "recipient": "alex@kairo.ai",
        "subject": "Top HN Stories: Local AI agents, SQLite at the edge, Unslop writing",
        "body": "1. SQLite is all you need for agent checkpoints (412 points)\n2. Why executive emails must be under 4 sentences (290 points)\n3. Model Context Protocol reference implementation (615 points)",
        "date": "2026-11-25T07:00:00Z",
        "category": "Newsletter",
        "priority": 1,
        "status": "unread"
    },
    {
        "id": "email-031",
        "thread_id": "thread-031",
        "sender": "updates@producthunt.com",
        "sender_name": "Product Hunt Daily",
        "recipient": "alex@kairo.ai",
        "subject": "Top Products of the Day: Kairo Inbox Assistant trending #1",
        "body": "Check out today's top launches in Artificial Intelligence, Developer Tools, and Productivity. Upvote your favorite indie maker tools.",
        "date": "2026-11-24T08:30:00Z",
        "category": "Newsletter",
        "priority": 1,
        "status": "unread"
    },
    {
        "id": "email-032",
        "thread_id": "thread-032",
        "sender": "digest@morningbrew.com",
        "sender_name": "Morning Brew",
        "recipient": "alex@kairo.ai",
        "subject": "Markets rally on rate cut optimism, Tech giants invest in AI clusters",
        "body": "Good morning. Stocks climbed to record highs while semiconductor manufacturers forecast strong cloud enterprise demand into 2027.",
        "date": "2026-11-23T11:00:00Z",
        "category": "Newsletter",
        "priority": 1,
        "status": "unread"
    },
    # Ambiguous & Vague Inquiries
    {
        "id": "email-033",
        "thread_id": "thread-033",
        "sender": "mark.twain@oldcolleague.net",
        "sender_name": "Mark Twain",
        "recipient": "alex@kairo.ai",
        "subject": "Quick thought on that thing we talked about",
        "body": "Hey Alex, had a flash of inspiration on the problem we discussed. Do you think it's still worth pursuing this quarter? Let me know.",
        "date": "2026-11-26T21:40:00Z",
        "category": "Ambiguous",
        "priority": 2,
        "status": "unread"
    },
    {
        "id": "email-034",
        "thread_id": "thread-034",
        "sender": "greg.house@curious-ventures.com",
        "sender_name": "Greg House",
        "recipient": "alex@kairo.ai",
        "subject": "Status update?",
        "body": "Alex, any updates on this yet?",
        "date": "2026-11-25T18:10:00Z",
        "category": "Ambiguous",
        "priority": 2,
        "status": "unread"
    },
    {
        "id": "email-035",
        "thread_id": "thread-035",
        "sender": "lisa.cuddy@consulting-corp.com",
        "sender_name": "Lisa Cuddy",
        "recipient": "alex@kairo.ai",
        "subject": "Call me when you can",
        "body": "Need to talk about something confidential. Ring my cell when you have 5 minutes free.",
        "date": "2026-11-24T17:05:00Z",
        "category": "Ambiguous",
        "priority": 3,
        "status": "unread"
    },
    {
        "id": "email-036",
        "thread_id": "thread-036",
        "sender": "arthur.dent@galaxy-media.co",
        "sender_name": "Arthur Dent",
        "recipient": "alex@kairo.ai",
        "subject": "Fwd: check this out",
        "body": "See forwarded link below. Thoughts on applying this pattern to our stack?",
        "date": "2026-11-23T14:50:00Z",
        "category": "Ambiguous",
        "priority": 2,
        "status": "unread"
    },
    # Cold Outreach & Spam
    {
        "id": "email-037",
        "thread_id": "thread-037",
        "sender": "john.sales@dev-outsourcing-global.biz",
        "sender_name": "John Smith",
        "recipient": "alex@kairo.ai",
        "subject": "Cut your development costs by 70% with offshore engineers",
        "body": "Dear CEO, I noticed Kairo is hiring React and Python developers. We have pre-vetted senior engineers ready to start immediately at $22/hour. Can I send you resumes?",
        "date": "2026-11-27T03:15:00Z",
        "category": "Spam",
        "priority": 1,
        "status": "unread"
    },
    {
        "id": "email-038",
        "thread_id": "thread-038",
        "sender": "seo-ninja@boost-rankings-fast.info",
        "sender_name": "SEO Ninja",
        "recipient": "alex@kairo.ai",
        "subject": "Guaranteed #1 Google ranking for kairo.ai",
        "body": "Hello webmaster, I found 14 critical SEO errors on kairo.ai that are killing your traffic. Reply YES to get a free 10-page audit report.",
        "date": "2026-11-26T02:00:00Z",
        "category": "Spam",
        "priority": 1,
        "status": "unread"
    },
    {
        "id": "email-039",
        "thread_id": "thread-039",
        "sender": "b2b-leads@demand-gen-rocket.agency",
        "sender_name": "Rocket Leads",
        "recipient": "alex@kairo.ai",
        "subject": "10,000 verified enterprise B2B founder leads for $99",
        "body": "Supercharge your outbound sales! Instant download of 10k verified founder emails with phone numbers and LinkedIn URLs. Click here to claim your discount.",
        "date": "2026-11-25T01:30:00Z",
        "category": "Spam",
        "priority": 1,
        "status": "unread"
    },
    {
        "id": "email-040",
        "thread_id": "thread-040",
        "sender": "congratulations@lottery-winner-corp.xyz",
        "sender_name": "Prize Notification",
        "recipient": "alex@kairo.ai",
        "subject": "URGENT: Claim your $500 Amazon Gift Card reward",
        "body": "You have been selected as our preferred user of the week. Confirm your email address within 24 hours to receive your gift voucher.",
        "date": "2026-11-24T00:10:00Z",
        "category": "Spam",
        "priority": 1,
        "status": "unread"
    }
]

# 2. Sent History for Tone Modeling (Alex Rivera's Authentic Style)
sent_history = [
    {
        "id": "sent-001",
        "recipient": "s.jenkins@vanguard-ventures.com",
        "subject": "Re: Q3 Board Deck & Retention Metrics",
        "body": "Sarah,\n\nAttaching the revised Q3 slide deck with net retention broken down by cohort. NRR is holding strong at 118%.\n\nLooking forward to tomorrow's sync.\n\nBest,\nAlex",
        "date": "2026-10-14T17:30:00Z"
    },
    {
        "id": "sent-002",
        "recipient": "david.chen@kairo.ai",
        "subject": "Re: Series B Financial Model Updates",
        "body": "David,\n\nReviewed the updated model. The burn multiple improves to 1.1x under the moderate hiring plan, which aligns with board expectations.\n\nI'll prepare the summary slide for our partner meeting.\n\nThanks,\nAlex",
        "date": "2026-10-20T19:10:00Z"
    },
    {
        "id": "sent-003",
        "recipient": "carlos.gomez@kairo.ai",
        "subject": "Re: Staging deployment status",
        "body": "Carlos,\n\nLGTM on the schema migration plan. Let's run the dry run on staging tonight before greenlighting production.\n\nAppreciate the diligence.\n\nBest,\nAlex",
        "date": "2026-11-02T15:00:00Z"
    },
    {
        "id": "sent-004",
        "recipient": "marcus.vance@designpartner.co",
        "subject": "Re: Design tokens review",
        "body": "Marcus,\n\nMonday at 2:30 PM works on my end. Sent an invite with Zoom details.\n\nLet's focus the first 20 minutes specifically on the mobile navigation transitions.\n\nBest,\nAlex",
        "date": "2026-11-10T14:20:00Z"
    },
    {
        "id": "sent-005",
        "recipient": "priya.sharma@kairo.ai",
        "subject": "Re: Gusto migration approval",
        "body": "Priya,\n\nApproved. Let's proceed with the Gusto migration starting next pay period.\n\nPlease ensure direct deposit data is verified with banking before cutting over.\n\nThanks,\nAlex",
        "date": "2026-11-15T11:45:00Z"
    },
    {
        "id": "sent-006",
        "recipient": "rachel.adams@enterprise-client.com",
        "subject": "Re: Data retention clause confirmation",
        "body": "Rachel,\n\nConfirming that Kairo purges all customer-deleted data within 30 days, backed by our SOC2 Type II controls.\n\nI've asked our legal team to send the formal addendum for your review.\n\nBest regards,\nAlex",
        "date": "2026-11-18T16:40:00Z"
    },
    {
        "id": "sent-007",
        "recipient": "kevin.hart@seedfund.vc",
        "subject": "Re: Coffee in SF",
        "body": "Kevin,\n\nGreat to hear from you. Thursday at 10 AM at Blue Bottle on Mint Plaza works well for me.\n\nLet me know if that time suits you.\n\nBest,\nAlex",
        "date": "2026-11-20T09:15:00Z"
    },
    {
        "id": "sent-008",
        "recipient": "tom.hanks@recruiting-partners.com",
        "subject": "Re: Candidate feedback - ML Architect",
        "body": "Tom,\n\nMaya is an exceptional fit. I've approved the offer package at the upper band. Let's aim to get the written letter out by 5 PM.\n\nThanks,\nAlex",
        "date": "2026-11-22T18:00:00Z"
    }
]

# 3. Calendar Events (Deliberate Thursday 2:00 PM Conflict for Demo!)
calendar_events = [
    {
        "id": "cal-001",
        "title": "Executive 1:1 with VP Engineering (Conflict!)",
        "start_time": "2026-11-27T14:00:00",
        "end_time": "2026-11-27T15:30:00",
        "attendees": "alex@kairo.ai, carlos.gomez@kairo.ai",
        "location": "Room 4A / Google Meet"
    },
    {
        "id": "cal-002",
        "title": "Weekly Company All-Hands",
        "start_time": "2026-11-27T10:00:00",
        "end_time": "2026-11-27T11:00:00",
        "attendees": "team@kairo.ai",
        "location": "Main Stage"
    },
    {
        "id": "cal-003",
        "title": "Available Open Slot (Recommended Re-Plan)",
        "start_time": "2026-11-28T10:00:00",
        "end_time": "2026-11-28T11:30:00",
        "attendees": "alex@kairo.ai",
        "location": "Open Slot"
    },
    {
        "id": "cal-004",
        "title": "Product Roadmap Sync",
        "start_time": "2026-11-28T14:00:00",
        "end_time": "2026-11-28T15:00:00",
        "attendees": "alex@kairo.ai, nathan.drake@kairo.ai",
        "location": "Google Meet"
    },
    {
        "id": "cal-005",
        "title": "Investor Pipeline Review",
        "start_time": "2026-11-26T11:00:00",
        "end_time": "2026-11-26T12:00:00",
        "attendees": "alex@kairo.ai, david.chen@kairo.ai",
        "location": "Boardroom"
    }
]

# 4. Knowledge Documents & Policies (for Agentic RAG)
docs = [
    {
        "id": "doc-001",
        "title": "Q4 Board Review Protocol & Metric Definitions",
        "content": "Kairo Q4 Board Review Guidelines:\n- All slide decks must be distributed to board members 24 hours prior to the session.\n- Net Retention Rate (NRR) for Q4 is calculated at 118% across Enterprise tiers (up from 112% in Q3).\n- Gross Margins: 78.4% on software subscriptions, excluding model inference compute costs.\n- Key Attendees: Sarah Jenkins (Vanguard Ventures), David Chen (CEO), Alex Rivera (CTO/COO).",
        "category": "Governance"
    },
    {
        "id": "doc-002",
        "title": "Corporate Travel & Expense Reimbursement Policy",
        "content": "Expense limits: Flights under 5 hours must be economy class. Meals capped at $75/day. Hotel stays up to $300/night in tier-1 cities (SF, NYC, London). All expenses above $500 require prior VP written approval.",
        "category": "Policy"
    },
    {
        "id": "doc-003",
        "title": "Vendor Security & Non-Disclosure (NDA) Protocol",
        "content": "Standard NDA terms: Confidentiality term is 3 years from disclosure date. Governing law must remain State of California. Any vendor requesting customer PII access must furnish a current SOC2 Type II report.",
        "category": "Legal"
    },
    {
        "id": "doc-004",
        "title": "Executive Communication & Outbound SLA Guidelines",
        "content": "Inbound communications from Tier-1 Board Members or Enterprise customers with ARR > $50k carry a strict 4-hour response SLA during business hours. Outbound replies must be direct, polite, and actionable.",
        "category": "Operations"
    }
]

# Write files
with open(os.path.join(FIXTURES_DIR, "emails.json"), "w", encoding="utf-8") as f:
    json.dump(emails, f, indent=2)

with open(os.path.join(FIXTURES_DIR, "sent_history.json"), "w", encoding="utf-8") as f:
    json.dump(sent_history, f, indent=2)

with open(os.path.join(FIXTURES_DIR, "calendar_events.json"), "w", encoding="utf-8") as f:
    json.dump(calendar_events, f, indent=2)

with open(os.path.join(FIXTURES_DIR, "docs.json"), "w", encoding="utf-8") as f:
    json.dump(docs, f, indent=2)

print(f"Generated {len(emails)} emails, {len(sent_history)} sent emails, {len(calendar_events)} calendar events, and {len(docs)} docs in {FIXTURES_DIR}")
