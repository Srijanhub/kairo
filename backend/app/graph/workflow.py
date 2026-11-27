import sqlite3
import os
from typing import Dict, Any, Literal
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
from backend.app.config import settings
from backend.app.graph.state import AgentState
from backend.app.agents.triage import triage_node
from backend.app.agents.supervisor import supervisor_planner_node
from backend.app.agents.rag_agent import rag_node
from backend.app.agents.calendar_agent import calendar_node
from backend.app.agents.drafter import drafter_node
from backend.app.agents.critic import critic_node
from backend.app.agents.approval import approval_gate_node
from backend.app.memory.db import get_db_path

def archive_node(state: AgentState) -> Dict[str, Any]:
    """Terminal node for low-priority informational or spam emails."""
    email_id = state.get("email", {}).get("id")
    conn = sqlite3.connect(get_db_path())
    cursor = conn.cursor()
    cursor.execute("UPDATE emails SET status='archived' WHERE id=?", (email_id,))
    conn.commit()
    conn.close()

    trace_events = list(state.get("trace_events", []))
    trace_events.append({
        "agent": "Archive Handler",
        "action": "email_archived",
        "data": {"status": "archived", "rationale": "Automated digest or spam routed away from inbox"},
        "timestamp": 0
    })
    return {
        "approval_status": "archived",
        "current_step": "archived",
        "trace_events": trace_events
    }

# Routing Condition Functions
def route_after_supervisor(state: AgentState) -> Literal["archive", "rag", "drafter"]:
    plan = state.get("plan", [])
    if "archive" in plan:
        return "archive"
    if state.get("replan_done", False):
        return "drafter"
    return "rag"

def route_after_calendar(state: AgentState) -> Literal["supervisor", "drafter"]:
    conflict = state.get("calendar_conflict", False)
    replan_done = state.get("replan_done", False)
    # If conflict detected and haven't re-planned yet, route back to supervisor
    if conflict and not replan_done:
        return "supervisor"
    return "drafter"

def route_after_critic(state: AgentState) -> Literal["drafter", "approval"]:
    passed = state.get("critic_passed", True)
    round_num = state.get("critic_round", 1)
    if not passed and round_num < settings.MAX_CRITIC_ROUNDS:
        return "drafter"
    return "approval"

def build_email_graph(checkpointer=None):
    """Assembles the LangGraph StateGraph connecting all specialized agents."""
    builder = StateGraph(AgentState)

    # 1. Add all Agent Nodes
    builder.add_node("triage", triage_node)
    builder.add_node("supervisor", supervisor_planner_node)
    builder.add_node("rag", rag_node)
    builder.add_node("calendar", calendar_node)
    builder.add_node("drafter", drafter_node)
    builder.add_node("critic", critic_node)
    builder.add_node("approval", approval_gate_node)
    builder.add_node("archive", archive_node)

    # 2. Add Edges
    builder.add_edge(START, "triage")
    builder.add_edge("triage", "supervisor")
    
    # Conditional edge from supervisor (plan routing & replan resumption)
    builder.add_conditional_edges(
        "supervisor",
        route_after_supervisor,
        {"archive": "archive", "rag": "rag", "drafter": "drafter"}
    )
    
    builder.add_edge("rag", "calendar")

    # Conditional edge from calendar (conflict re-planning)
    builder.add_conditional_edges(
        "calendar",
        route_after_calendar,
        {"supervisor": "supervisor", "drafter": "drafter"}
    )

    builder.add_edge("drafter", "critic")

    # Conditional edge from critic (reflection loop)
    builder.add_conditional_edges(
        "critic",
        route_after_critic,
        {"drafter": "drafter", "approval": "approval"}
    )

    builder.add_edge("approval", END)
    builder.add_edge("archive", END)

    if checkpointer:
        return builder.compile(checkpointer=checkpointer)
    return builder.compile()

def get_compiled_graph():
    os.makedirs(os.path.dirname(settings.SQLITE_DB_PATH), exist_ok=True)
    db_conn = sqlite3.connect(settings.SQLITE_DB_PATH, check_same_thread=False)
    checkpointer = SqliteSaver(db_conn)
    return build_email_graph(checkpointer=checkpointer)
