# Agentic AI ΓÇö Day 7: VS Code, Hand-offs, and Reception Approval (Human-in-the-Loop)

Welcome to **Day 7** of the Agentic AI curriculum. This module transitions our **CarePlus Multi-Speciality Clinic Appointment Agent** out of single-file Google Colab notebooks into a modular, local Python project built for **VS Code**, **LangGraph**, **Pydantic**, and virtual environments.

The project models the operational appointment pipeline for **CarePlus Multi-Speciality Clinic**: separating patient intake from appointment scheduling/persistence using an explicit **Reception Approval** gate (`interrupt()`).

---

## Table of Contents
1. [From Colab to VS Code: Project Setup](#1-from-colab-to-vs-code-project-setup)
2. [Role Split: Intake vs Scheduling](#2-role-split-intake-vs-scheduling)
3. [The Hand-off: Pydantic State Schema](#3-the-hand-off-pydantic-state-schema)
4. [Four-Node Approval Graph Architecture](#4-four-node-approval-graph-architecture)
5. [Testing the Yes & No Approval Paths](#5-testing-the-yes--no-approval-paths)
6. [Break-It-On-Purpose: Interrupt Replay Experiment](#6-break-it-on-purpose-interrupt-replay-experiment)
7. [Running the Application](#7-running-the-application)

---

## 1. From Colab to VS Code: Project Setup

In Days 1ΓÇô6, code lived inside Google Colab notebooks (`Clinic_Appointment_Management_Agent.ipynb`). For standalone local deployments and messaging integrations, the codebase is organized into modular Python files with dedicated virtual environments (`.venv`) and `.env` credential management.

### Project Layout
```text
Day-7/
Γö£ΓöÇΓöÇ .env                # Secret API keys (IGNORED by Git, never committed)
Γö£ΓöÇΓöÇ .env.example        # Sanitized template for environment configuration
Γö£ΓöÇΓöÇ .gitignore          # Excludes .env, .venv/, __pycache__/, and data/*.csv
Γö£ΓöÇΓöÇ requirements.txt    # Dependencies (langchain, langgraph, pydantic, etc.)
Γö£ΓöÇΓöÇ tools.py            # Doctor directory, fee lookup, CSV persistence, fallback extractor
Γö£ΓöÇΓöÇ graph.py            # LangGraph StateGraph, nodes, edges, InMemorySaver checkpointer
Γö£ΓöÇΓöÇ app.py              # Interactive patient & reception approval CLI
Γö£ΓöÇΓöÇ test_graph.py       # Automated test suite for YES, NO, and Pydantic validation flows
Γö£ΓöÇΓöÇ break_it_test.py    # Controlled experiment demonstrating interrupt replay side-effects
Γö£ΓöÇΓöÇ data/
Γöé   ΓööΓöÇΓöÇ .gitkeep        # Keeps data/ folder tracked while ignoring generated CSVs
ΓööΓöÇΓöÇ README.md           # Day 7 documentation and analysis
```

### Git & Secrets Safety
`.gitignore` prevents `.env`, `.venv/`, `__pycache__/`, and runtime `data/*.csv` files from being committed to GitHub.

---

## 2. Role Split: Intake vs Scheduling

Instead of letting a single prompt converse with patients and mutate appointment records without oversight, the workflow splits responsibilities across two nodes separated by a human gate:

1. **Role 1 (Front-Desk Intake):**
   > *"Extracts the patient's name, 10-digit contact number, requested medical speciality, date, and time slot into a validated `AppointmentBooking` draft and attaches the verified doctor and consultation fee."*
2. **Role 2 (Scheduling & Records):**
   > *"Receives reception-approved requests, assigns a sequential Appointment ID (`APT-XXXX`), records the confirmed booking to `data/appointments.csv`, and sends the confirmation back to the patient."*

---

## 3. The Hand-off: Pydantic State Schema

Nodes pass strongly-typed data through `ClinicState` and validate every booking with `AppointmentBooking` before reaching reception:

```python
class AppointmentBooking(BaseModel):
    patient_name: str = Field(min_length=2)
    contact_number: str = Field(default="9876543210")  # validated to 10 digits
    speciality: Literal[
        "dermatologist",
        "general physician",
        "dentist",
        "cardiologist",
        "pediatrician",
    ]
    date: str
    time_slot: str = Field(default="10:00 AM")
    urgent: bool = Field(default=False)
```

### Clinic Doctors & Consultation Fees
| Speciality | Doctor | Consultation Fee |
| :--- | :--- | :--- |
| `dermatologist` | Dr. Priya | Rs 500 |
| `general physician` | Dr. Rahul | Rs 300 |
| `dentist` | Dr. Ananya | Rs 400 |
| `cardiologist` | Dr. Kiran | Rs 800 |
| `pediatrician` | Dr. Sneha | Rs 450 |

---

## 4. Four-Node Approval Graph Architecture

```mermaid
flowchart LR
    START([START]) --> intake["intake<br>(Extract & Lookup Doctor/Fee)"]
    intake --> approval["reception_approval<br>(interrupt)"]
    approval -- "state['approved'] == True" --> sched["scheduling<br>(save_appointment)"]
    approval -- "state['approved'] == False" --> dec["decline<br>(polite reply)"]
    sched --> END_NODE([END])
    dec --> END_NODE
```

1. **`intake`:** Parses the patient message with Groq structured output (or `FallbackStructuredExtractor` offline), attaches the matching doctor and fee from `DOCTORS`.
2. **`reception_approval`:** Halts execution via `interrupt({"question": "Approve this clinic appointment?", "booking": booking_info})` and waits for `Command(resume="yes" | "no")`.
3. **`scheduling`:** Runs only when approved; persists the booking via `save_appointment()` and returns confirmation with the generated `APT-XXXX` ID.
4. **`decline`:** Runs when rejected; sends a polite message without modifying `data/appointments.csv`.

---

## 5. Testing the Yes & No Approval Paths

Run the automated test suite:
```bash
python test_graph.py
```

It verifies:
1. **`test_pydantic_validation_rejected`:** Rejects invalid specialities (e.g., `"astrology"`) and invalid phone numbers (e.g., `"12345"`) via Pydantic `ValidationError`.
2. **`test_yes_approval_path`:** Pauses at `reception_approval`, validates `Dr. Priya` (`Rs 500`), resumes with `"yes"`, confirms the reply, and verifies 1 new row is added to `data/appointments.csv`.
3. **`test_no_decline_path`:** Pauses at `reception_approval`, resumes with `"no"`, confirms polite decline reply, and verifies zero rows are written to `data/appointments.csv`.

---

## 6. Break-It-On-Purpose: Interrupt Replay Experiment

Run the replay experiment:
```bash
python break_it_test.py
```

This experiment intentionally places `save_appointment()` **above** `interrupt()` inside `buggy_reception_approval` to demonstrate:
1. **Premature write:** 1 row is written to `data/break_test_appointments.csv` before reception even approves.
2. **Duplicate write on resume:** Resuming with `Command(resume="yes")` replays the paused node from the top, running `save_appointment()` a second time (`2` rows for 1 request).
3. **Fix:** Keep `interrupt()` nodes idempotent and perform writes only in downstream `scheduling` after approval.

---

## 7. Running the Application

### 1. Create & Activate Virtual Environment
Windows (PowerShell):
```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```
macOS / Linux:
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure Credentials
Copy `.env.example` to `.env` and add your Groq API key:
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
```
*(If no real key is configured, `tools.py` automatically uses `FallbackStructuredExtractor` so tests and CLI still run offline.)*

### 3. Launch CLI
```bash
python app.py
```

Sample interaction:
```text
Patient (or 'quit'): I am Ravi, 9876543210, dermatologist for tomorrow at 10:00 AM

------------------------------------------------------
 [CLINIC RECEPTION APPROVAL REQUEST]
 Patient    : Ravi
 Contact    : 9876543210
 Doctor     : Dr. Priya (dermatologist)
 Date/Time  : tomorrow at 10:00 AM
 Urgent     : False
 Fee        : Rs 500
------------------------------------------------------
RECEPTION: Approve this appointment? (yes / no): yes

Agent: Confirmed, Ravi! Appointment ID: APT-1001 | Dr. Priya (Dermatologist) on tomorrow at 10:00 AM. Consultation Fee: Rs 500.
```
