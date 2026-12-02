from typing import Literal
from typing_extensions import TypedDict
from pydantic import BaseModel, Field, field_validator
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import interrupt
from tools import llm, DOCTORS, save_appointment, FallbackStructuredExtractor


# -------------------------------------------------------------
# 1. Pydantic Hand-off Schema
# -------------------------------------------------------------
class AppointmentBooking(BaseModel):
    """A clinic appointment request extracted from a patient's message."""
    patient_name: str = Field(min_length=2, description="Patient's first or full name")
    contact_number: str = Field(default="9876543210", description="Patient's 10-digit mobile number")
    speciality: Literal[
        "dermatologist",
        "general physician",
        "dentist",
        "cardiologist",
        "pediatrician",
    ] = Field(description="Medical speciality requested by the patient")
    date: str = Field(description="Preferred appointment date as stated by the patient")
    time_slot: str = Field(default="10:00 AM", description="Preferred appointment time slot")
    urgent: bool = Field(default=False, description="True if the patient requested an urgent/priority slot")

    @field_validator("contact_number")
    @classmethod
    def validate_phone(cls, value: str) -> str:
        digits = "".join(ch for ch in value if ch.isdigit())
        if len(digits) != 10:
            raise ValueError("Contact number must be a valid 10-digit mobile number.")
        return digits


# -------------------------------------------------------------
# 2. Graph State
# -------------------------------------------------------------
class ClinicState(TypedDict, total=False):
    message: str       # Patient's raw chat message
    booking: dict      # Validated structured draft prepared by Intake
    approved: bool     # Decision recorded by Reception Approval node
    reply: str         # Final response back to the patient


# -------------------------------------------------------------
# 3. Structured Extractor Configuration
# -------------------------------------------------------------
if llm is not None:
    extractor = llm.with_structured_output(AppointmentBooking)
else:
    extractor = FallbackStructuredExtractor(AppointmentBooking)


# -------------------------------------------------------------
# 4. Graph Nodes
# -------------------------------------------------------------
def intake(state: ClinicState) -> dict:
    """Front-Desk Intake Node: Parses patient request and prepares a draft appointment."""
    booking_obj = extractor.invoke(state["message"])
    booking_dict = booking_obj.model_dump()

    doc_info = DOCTORS[booking_dict["speciality"]]
    booking_dict["doctor_name"] = doc_info["doctor_name"]
    booking_dict["fee"] = doc_info["fee"]

    return {"booking": booking_dict}


def reception_approval(state: ClinicState) -> dict:
    """Reception Approval Node: Pauses execution and requests human confirmation."""
    booking_info = state.get("booking", {})
    decision = interrupt({
        "question": "Approve this clinic appointment?",
        "booking": booking_info,
    })
    is_approved = str(decision).strip().lower() in ("yes", "y", "approve", "approved", "true")
    return {"approved": is_approved}


def scheduling(state: ClinicState) -> dict:
    """Scheduling & Records Node: Saves approved appointment and confirms with ID."""
    b = dict(state.get("booking", {}))
    appointment_id = save_appointment(b)
    b["appointment_id"] = appointment_id
    return {
        "booking": b,
        "reply": (
            f"Confirmed, {b['patient_name']}! Appointment ID: {appointment_id} | "
            f"{b['doctor_name']} ({b['speciality'].title()}) on {b['date']} at {b['time_slot']}. "
            f"Consultation Fee: Rs {b['fee']}."
        ),
    }


def decline(state: ClinicState) -> dict:
    """Decline Node: Polite response when reception does not approve the slot."""
    b = state.get("booking", {})
    patient_name = b.get("patient_name", "Patient")
    return {
        "reply": (
            f"Sorry {patient_name}, we cannot confirm this appointment slot right now. "
            "Our clinic reception will contact you shortly with alternative timings."
        )
    }


# -------------------------------------------------------------
# 5. Conditional Routing Logic
# -------------------------------------------------------------
def after_approval(state: ClinicState) -> str:
    """Route to scheduling on approval; route to decline on rejection."""
    return "scheduling" if state.get("approved", False) else "decline"


# -------------------------------------------------------------
# 6. Graph Assembly & Compilation
# -------------------------------------------------------------
builder = StateGraph(ClinicState)

builder.add_node("intake", intake)
builder.add_node("reception_approval", reception_approval)
builder.add_node("scheduling", scheduling)
builder.add_node("decline", decline)

builder.add_edge(START, "intake")
builder.add_edge("intake", "reception_approval")
builder.add_conditional_edges(
    "reception_approval",
    after_approval,
    {"scheduling": "scheduling", "decline": "decline"},
)
builder.add_edge("scheduling", END)
builder.add_edge("decline", END)

# Compile with InMemorySaver to persist state across human-in-the-loop interrupts
graph = builder.compile(checkpointer=InMemorySaver())
