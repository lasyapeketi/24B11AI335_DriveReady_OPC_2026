import os
import csv
import uuid
from langgraph.types import Command
from pydantic import ValidationError
from graph import graph, AppointmentBooking

TEST_CSV = "data/appointments.csv"


def count_csv_rows(path: str = TEST_CSV) -> int:
    """Return number of appointment rows in the target CSV file (excluding header)."""
    if not os.path.exists(path):
        return 0
    with open(path, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
        return max(0, len(rows) - 1) if rows else 0


def test_yes_approval_path():
    """Test full YES approval flow: StateGraph reaches scheduling and saves row."""
    initial_rows = count_csv_rows()
    thread_id = f"test-yes-{uuid.uuid4()}"
    config = {"configurable": {"thread_id": thread_id}}

    msg = "I am Ravi, 9876543210, dermatologist for tomorrow at 10:00 AM"
    result = graph.invoke({"message": msg}, config)

    # 1. Assert graph paused at reception approval interrupt
    assert "__interrupt__" in result, "Graph must pause at reception_approval with __interrupt__"
    interrupt_payload = result["__interrupt__"][0].value
    booking = interrupt_payload["booking"]

    assert booking["patient_name"] == "Ravi"
    assert booking["contact_number"] == "9876543210"
    assert booking["doctor_name"] == "Dr. Priya"
    assert booking["speciality"] == "dermatologist"
    assert booking["fee"] == 500

    # 2. Resume with "yes"
    resumed_result = graph.invoke(Command(resume="yes"), config)

    # 3. Assert confirmation reply and CSV row count increased by exactly 1
    assert "Confirmed, Ravi!" in resumed_result["reply"]
    assert "Dr. Priya" in resumed_result["reply"]
    assert "Fee: Rs 500" in resumed_result["reply"]

    final_rows = count_csv_rows()
    assert final_rows == initial_rows + 1, f"Expected 1 new row, got {final_rows - initial_rows}"
    print(" [PASS] test_yes_approval_path succeeded!")


def test_no_decline_path():
    """Test full NO rejection flow: StateGraph reaches decline and does NOT save row."""
    initial_rows = count_csv_rows()
    thread_id = f"test-no-{uuid.uuid4()}"
    config = {"configurable": {"thread_id": thread_id}}

    msg = "I am Sita, 9123456780, cardiologist for Friday at 11:00 AM"
    result = graph.invoke({"message": msg}, config)

    # 1. Assert graph paused at reception approval interrupt
    assert "__interrupt__" in result, "Graph must pause at reception_approval"
    booking = result["__interrupt__"][0].value["booking"]
    assert booking["patient_name"] == "Sita"
    assert booking["doctor_name"] == "Dr. Kiran"
    assert booking["speciality"] == "cardiologist"

    # 2. Resume with "no"
    resumed_result = graph.invoke(Command(resume="no"), config)

    # 3. Assert decline reply and zero rows written
    assert "cannot confirm this appointment slot" in resumed_result["reply"]
    final_rows = count_csv_rows()
    assert final_rows == initial_rows, (
        f"No rows should be added on decline, but rows changed from {initial_rows} to {final_rows}"
    )
    print(" [PASS] test_no_decline_path succeeded!")


def test_pydantic_validation_rejected():
    """Test that invalid specialities and bad phone numbers fail Pydantic validation."""
    try:
        AppointmentBooking(
            patient_name="Alice",
            contact_number="9876543210",
            speciality="astrology",
            date="tomorrow",
            time_slot="10:00 AM",
        )
        assert False, "Pydantic should have raised ValidationError for invalid speciality"
    except ValidationError:
        pass

    try:
        AppointmentBooking(
            patient_name="Alice",
            contact_number="12345",
            speciality="dentist",
            date="tomorrow",
            time_slot="10:00 AM",
        )
        assert False, "Pydantic should have raised ValidationError for invalid contact number"
    except ValidationError:
        pass

    print(" [PASS] test_pydantic_validation_rejected succeeded!")


if __name__ == "__main__":
    print("\n--- Running Day 7 Clinic Approval Graph Automated Tests ---")
    test_pydantic_validation_rejected()
    test_yes_approval_path()
    test_no_decline_path()
    print("\nAll automated tests passed successfully!\n")
