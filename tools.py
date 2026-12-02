import csv
import os
import re
from dotenv import load_dotenv

# Load secret environment variables from .env
load_dotenv()

# CarePlus Multi-Speciality Clinic directory & consultation fees (in rupees)
DOCTORS = {
    "dermatologist":     {"doctor_name": "Dr. Priya",  "fee": 500, "default_slot": "10:00 AM"},
    "general physician": {"doctor_name": "Dr. Rahul",  "fee": 300, "default_slot": "09:30 AM"},
    "dentist":           {"doctor_name": "Dr. Ananya", "fee": 400, "default_slot": "10:00 AM"},
    "cardiologist":      {"doctor_name": "Dr. Kiran",  "fee": 800, "default_slot": "10:00 AM"},
    "pediatrician":      {"doctor_name": "Dr. Sneha",  "fee": 450, "default_slot": "09:30 AM"},
}

CONSULTATION_FEES = {spec: info["fee"] for spec, info in DOCTORS.items()}

SPECIALITY_ALIASES = {
    "priya": "dermatologist",
    "skin": "dermatologist",
    "dermatology": "dermatologist",
    "rahul": "general physician",
    "general": "general physician",
    "physician": "general physician",
    "fever": "general physician",
    "ananya": "dentist",
    "dental": "dentist",
    "tooth": "dentist",
    "kiran": "cardiologist",
    "heart": "cardiologist",
    "cardiology": "cardiologist",
    "sneha": "pediatrician",
    "child": "pediatrician",
    "kids": "pediatrician",
    "pediatric": "pediatrician",
}


def _next_appointment_id(path: str) -> str:
    """Generate the next sequential appointment ID (e.g. APT-1001) for the target CSV."""
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        return "APT-1001"
    with open(path, "r", encoding="utf-8") as f:
        rows = list(csv.reader(f))
    data_rows = max(0, len(rows) - 1)
    return f"APT-{1001 + data_rows}"


def save_appointment(booking: dict, path: str = "data/appointments.csv") -> str:
    """Append one approved clinic appointment to the CSV records file and return its ID."""
    os.makedirs(os.path.dirname(path) if os.path.dirname(path) else ".", exist_ok=True)
    is_new = not os.path.exists(path) or os.path.getsize(path) == 0
    fieldnames = [
        "appointment_id",
        "patient_name",
        "contact_number",
        "doctor_name",
        "speciality",
        "date",
        "time_slot",
        "urgent",
        "fee",
        "status",
    ]

    appointment_id = booking.get("appointment_id") or _next_appointment_id(path)
    booking["appointment_id"] = appointment_id

    record = {
        "appointment_id": appointment_id,
        "patient_name": booking.get("patient_name", ""),
        "contact_number": booking.get("contact_number", ""),
        "doctor_name": booking.get("doctor_name", ""),
        "speciality": booking.get("speciality", ""),
        "date": booking.get("date", ""),
        "time_slot": booking.get("time_slot", ""),
        "urgent": booking.get("urgent", False),
        "fee": booking.get("fee", 0),
        "status": booking.get("status", "Confirmed"),
    }

    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if is_new:
            writer.writeheader()
        writer.writerow(record)

    return appointment_id


class FallbackStructuredExtractor:
    """Offline/fallback extractor when GROQ_API_KEY is a placeholder or unavailable."""

    def __init__(self, schema):
        self.schema = schema

    def invoke(self, message: str):
        msg = message.lower()

        # Detect speciality (by canonical name or doctor/alias)
        speciality = None
        for spec in DOCTORS:
            if spec in msg:
                speciality = spec
                break
        if not speciality:
            for alias, mapped_spec in SPECIALITY_ALIASES.items():
                if alias in msg:
                    speciality = mapped_spec
                    break
        if not speciality:
            speciality = "unknown"

        # Detect patient name
        patient_name = "Patient"
        name_match = re.search(
            r"(?:i am|i'm|my name is|name is|this is)\s+([a-zA-Z]+)",
            message,
            re.IGNORECASE,
        )
        if name_match:
            patient_name = name_match.group(1).capitalize()
        else:
            first_word = message.strip().split()[0].rstrip(",.!") if message.strip() else ""
            if first_word.isalpha() and first_word.lower() not in (
                "hi", "hello", "hey", "book", "need", "i", "please", "want", "appointment"
            ):
                patient_name = first_word.capitalize()

        # Detect 10-digit contact number (or any explicit phone digits if invalid)
        phone_match = re.search(r"\b\d{10}\b", msg)
        if phone_match:
            contact_number = phone_match.group(0)
        else:
            short_phone = re.search(r"(?:phone|number|contact|mobile|call)\s*(?:is|:)?\s*(\d+)", msg)
            contact_number = short_phone.group(1) if short_phone else "9876543210"

        # Detect date
        date_match = re.search(
            r"(?:for|on|by)\s+([0-9]{1,2}(?:st|nd|rd|th)?\s+[a-zA-Z]+|[a-zA-Z]+\s+[0-9]{1,2}|tomorrow|today|friday|monday|tuesday|wednesday|thursday|saturday)",
            msg,
            re.IGNORECASE,
        )
        if date_match:
            date = date_match.group(1)
        elif "tomorrow" in msg:
            date = "tomorrow"
        elif "today" in msg:
            date = "today"
        else:
            date = "tomorrow"

        # Detect time slot
        time_match = re.search(r"\b(\d{1,2}(?::\d{2})?\s*(?:am|pm))\b", msg, re.IGNORECASE)
        if time_match:
            raw_time = time_match.group(1).upper().replace("AM", " AM").replace("PM", " PM")
            raw_time = re.sub(r"\s+", " ", raw_time).strip()
            if ":" not in raw_time:
                parts = raw_time.split()
                raw_time = f"{parts[0]}:00 {parts[1]}"
            time_slot = raw_time
        else:
            time_slot = DOCTORS.get(speciality, {}).get("default_slot", "10:00 AM")

        # Detect urgency
        urgent = any(word in msg for word in ("urgent", "priority", "emergency", "same-day", "asap"))

        return self.schema(
            patient_name=patient_name,
            contact_number=contact_number,
            speciality=speciality,
            date=date,
            time_slot=time_slot,
            urgent=urgent,
        )


# Initialize ChatGroq LLM if a real API key is configured
groq_api_key = os.getenv("GROQ_API_KEY", "")
is_real_key = bool(groq_api_key and not groq_api_key.startswith("gsk_your_groq"))

if is_real_key:
    try:
        from langchain_groq import ChatGroq
        llm = ChatGroq(model="openai/gpt-oss-120b", temperature=0.2, max_retries=3)
    except Exception:
        llm = None
else:
    llm = None
