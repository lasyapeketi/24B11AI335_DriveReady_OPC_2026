"""
Break-It-On-Purpose Experiment (Day 7 Lab - Clinic Appointment Agent)

Objective:
Move `save_appointment` ABOVE `interrupt()` in the reception approval node,
approve once, and count the rows in the CSV file. Explain why duplicates occur,
and confirm why persistence must strictly happen in the downstream `scheduling`
node AFTER approval.
"""

import os
import csv
import uuid
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt, Command
from tools import save_appointment
from graph import ClinicState, intake, after_approval, decline

BREAK_CSV = "data/break_test_appointments.csv"


def count_rows(path: str = BREAK_CSV) -> int:
    if not os.path.exists(path):
        return 0
    with open(path, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
        return max(0, len(rows) - 1) if rows else 0


def buggy_reception_approval(state: ClinicState) -> dict:
    """
    INTENTIONALLY BUGGY NODE:
    save_appointment() is executed BEFORE interrupt()!
    """
    b = dict(state.get("booking", {}))

    # BUG: Side effect executed before reception approval!
    print("   [!] Executing save_appointment() inside buggy_reception_approval...")
    save_appointment(b, path=BREAK_CSV)

    # Pause graph and request human confirmation
    decision = interrupt({
        "question": "Approve this clinic appointment?",
        "booking": b,
    })

    return {"approved": str(decision).strip().lower() in ("yes", "y")}


def buggy_scheduling(state: ClinicState) -> dict:
    b = state.get("booking", {})
    return {
        "reply": (
            f"Confirmed, {b['patient_name']}! {b['doctor_name']} ({b['speciality']}) "
            f"on {b['date']} at {b['time_slot']}."
        )
    }


def run_break_experiment():
    print("=" * 70)
    print(" EXPERIMENT: Break It On Purpose (Moving save_appointment above interrupt)")
    print("=" * 70)

    # 1. Clean up old test file
    if os.path.exists(BREAK_CSV):
        os.remove(BREAK_CSV)

    # 2. Build the intentionally flawed graph
    builder = StateGraph(ClinicState)
    builder.add_node("intake", intake)
    builder.add_node("buggy_reception_approval", buggy_reception_approval)
    builder.add_node("buggy_scheduling", buggy_scheduling)
    builder.add_node("decline", decline)

    builder.add_edge(START, "intake")
    builder.add_edge("intake", "buggy_reception_approval")
    builder.add_conditional_edges(
        "buggy_reception_approval",
        after_approval,
        {"scheduling": "buggy_scheduling", "decline": "decline"},
    )
    builder.add_edge("buggy_scheduling", END)
    builder.add_edge("decline", END)

    buggy_graph = builder.compile(checkpointer=InMemorySaver())

    # 3. Step 1: Initial invocation (up to interrupt)
    thread_id = f"break-test-{uuid.uuid4()}"
    config = {"configurable": {"thread_id": thread_id}}
    msg = "I am Ravi, 9876543210, dermatologist for tomorrow at 10:00 AM"

    print("\n--- Step 1: Invoking graph until interrupt() ---")
    res1 = buggy_graph.invoke({"message": msg}, config)

    rows_at_pause = count_rows()
    print(f"-> Graph reached interrupt: {'__interrupt__' in res1}")
    print(f"-> Row count in file BEFORE reception even approved: {rows_at_pause} row(s)")
    assert rows_at_pause == 1, "save_appointment executed prematurely before reception answered!"

    # 4. Step 2: Resume with 'yes'
    print("\n--- Step 2: Resuming graph with Command(resume='yes') ---")
    res2 = buggy_graph.invoke(Command(resume="yes"), config)
    rows_after_resume = count_rows()

    print(f"-> Graph completed with reply: {res2['reply']}")
    print(f"-> Row count in file AFTER resuming and approving once: {rows_after_resume} row(s)")
    assert rows_after_resume == 2, "Appointment row was duplicated due to node replay on resume!"

    # 5. Root Cause Explanation
    print("\n" + "=" * 70)
    print(" EXPLANATION OF WHAT HAPPENED:")
    print("=" * 70)
    print("1. PREMATURE WRITE:")
    print("   When graph.invoke() ran, buggy_reception_approval executed save_appointment()")
    print("   BEFORE interrupt(). The appointment was written to disk before reception even")
    print("   reviewed the slot! If reception declined ('no'), a ghost appointment would")
    print("   already exist in the clinic schedule.")
    print()
    print("2. DUPLICATE WRITE ON RESUME:")
    print("   When graph.invoke(Command(resume='yes')) is called, LangGraph loads the")
    print("   checkpoint and RE-EXECUTES the paused node from its first line!")
    print("   Because save_appointment() was placed above interrupt(), it ran a SECOND time")
    print("   during node replay, double-booking the same patient in the CSV file.")
    print()
    print("3. ARCHITECTURAL FIX:")
    print("   Keep nodes idempotent before interrupt(). Never execute irreversible")
    print("   side-effects (database writes, slot locking, SMS confirmations) before or")
    print("   inside an interrupt node. All persistence must happen in the downstream")
    print("   'scheduling' node reached ONLY when state['approved'] == True.")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    run_break_experiment()
