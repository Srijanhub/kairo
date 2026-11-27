# Kairo (カイロ) — Autonomous Email Executive Assistant

> *"Acts at the right moment."*  
> An autonomous, multi-agent AI email management executive assistant for Gmail. Kairo ingests emails, dynamically plans actions, extracts obligations and deadlines, resolves calendar conflicts, drafts human-sounding replies, and **never sends anything without explicit human approval**.

---

## 🎯 Core Features & Agentic Behaviors

1. **Dynamic Execution DAG per Email**: The Supervisor agent assesses email complexity. Non-actionable newsletters and cold spam are routed straight to archive; high-priority inquiries trigger a full multi-agent DAG.
2. **Task & Deadline Extraction**: Decomposes multi-request emails into tracked atomic action items with ISO-8601 normalized deadlines for both user and sender.
3. **Agentic RAG with Self-Correction**: Searches historical email threads, corporate docs, and policies in ChromaDB. Automatically rewrites queries with expanded keywords if retrieval similarity falls below threshold.
4. **Calendar Conflict Resolution (MCP)**: Detects calendar holds via standardized tool calls. If a conflict exists (e.g. Thursday 2:00 PM), autonomously re-plans and counter-proposes open slots (e.g. Friday 10:00 AM).
5. **Natural Tone with Unslop Engine**: Integrates anti-slop guidelines (`heydamir/unslop`) to strictly ban AI clichés (*"I hope this email finds you well"*, *"delighted to assist"*, *"furthermore"*). Delivers crisp 2–4 sentence executive replies matching the user's authentic voice.
6. **Critic Reflection Loop (Capped at 2 Rounds)**: A dedicated Critic agent scores drafts 0–100 against brevity, tone, and commitment guardrails, sending targeted critique back to the Drafter.
7. **Code-Enforced Human Approval Gate**: Built directly into LangGraph using `interrupt()` and checkpoint persistence. Outbound sending physically requires a cryptographically verified approval token bound to the exact draft hash.
8. **Dual Memory**: Short-term state in LangGraph checkpoints; long-term episodic memory in ChromaDB + SQLite.

---

## 🏗️ Architecture

- **Extension (MV3)**: Vite + TypeScript + React + Tailwind CSS + Lucide. Runs side panel (`chrome.sidePanel`), popup status, and defensive content scripts on `mail.google.com`. Holds **zero LLM API keys**.
- **Backend (Python)**: FastAPI + LangGraph + ChromaDB + SQLite. Runs locally on free-tier models (Gemini 2.0 Flash & Groq Llama-3.3-70B).

---

## 🚀 Quickstart & Setup

### 1. Backend Setup

```bash
# 1. Clone repository
git clone https://github.com/Trideep091/kairo.git
cd kairo

# 2. Setup virtual environment
python3 -m venv .venv
source .venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
cp .env.example .env
# Optional: Add GEMINI_API_KEY or GROQ_API_KEY (demo mode works 100% offline without keys!)

# 5. Ingest synthetic demo fixtures (40 emails, calendar, docs)
PYTHONPATH=. python3 backend/scripts/ingest_fixtures.py

# 6. Run verification tests
PYTHONPATH=. python3 backend/tests/verify_phase1.py
PYTHONPATH=. python3 backend/tests/test_extraction_pipeline.py
PYTHONPATH=. python3 backend/tests/test_multi_agent_graph.py
```

### 2. Running the Test Suite

- **Phase 1 Verification**: `PYTHONPATH=. .venv/bin/python3 backend/tests/verify_phase1.py`
- **Phase 2 Extraction**: `PYTHONPATH=. .venv/bin/python3 backend/tests/test_extraction_pipeline.py`
- **Phase 3 Multi-Agent Core**: `PYTHONPATH=. .venv/bin/python3 backend/tests/test_multi_agent_graph.py`

---

## 🛡️ Security & Zero-Cost Principles

- **Approval Gate**: Outbound emails cannot be dispatched by prompt injection or autonomous loops. The backend send function requires a valid HMAC approval token generated exclusively through human confirmation.
- **Zero-Cost**: Uses Google Gemini 2.0 Flash & Groq free tiers, local SQLite, and local ChromaDB ONNX embeddings.

---

## 📜 License

MIT License. Designed and built for Hackathon 2026.
