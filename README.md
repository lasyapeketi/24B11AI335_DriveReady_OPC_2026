Clinic Appointment Management Agent

An AI-powered Clinic Appointment Management Agent built with LangChain, LangGraph, Groq (langchain-groq), Pydantic, ChromaDB (RAG), and Google Sheets (gspread) inside a step-by-step Jupyter/Colab notebook (Clinic_Appointment_Management_Agent.ipynb).

Designed for CarePlus Multi-Speciality Clinic (fictional clinic data), the agent handles multi-turn patient conversations in English and Telugu to check doctor availability, book appointments, reschedule or cancel existing bookings, look up appointment details, and answer clinic FAQs.

Features
Check Doctor Availability (check_availability) — View specialists, consultation fees, and open dates/time slots stored in Google Sheets (supports relative dates like today and tomorrow).
Book Appointment (book_appointment) — Collects patient name, 10-digit contact number, doctor/speciality, date, and time slot; validates input with Pydantic (AppointmentInput); prevents double booking; generates an Appointment ID (APT-XXXX); and updates both Google Sheets tabs.
Reschedule Appointment (reschedule_appointment) — Finds an active appointment by Appointment ID, patient name, or contact number, verifies availability on the new date/time, frees the old slot, and books the new slot.
Cancel Appointment (cancel_appointment) — Confirms with the patient, marks the appointment as Cancelled, and restores the doctor's slot to Available.
View Appointment Details (view_appointment) — Retrieves appointment records by Appointment ID, patient name, or 10-digit mobile number.
Clinic FAQ Assistant (search_faq) — Uses ChromaDB vector search (RAG) for clinic policies (opening hours, fees, cancellation/rescheduling rules, payment methods, documents, parking, and follow-up discounts).
Safety & Guardrails — Politely refuses medical diagnoses, prescriptions, or treatment advice (medical intent route) and never fabricates doctor availability.
Bilingual & Stateful — Matches English or Telugu automatically and maintains multi-turn context per session via LangGraph's InMemorySaver.
Tech Stack
LLM: Groq (openai/gpt-oss-120b) via langchain-groq and openai
Orchestration & Memory: LangChain (create_agent, @tool) & LangGraph (StateGraph, conditional routing, InMemorySaver)
Validation & Structured Outputs: Pydantic (BaseModel, field_validator, with_structured_output)
Primary Database: Google Sheets via gspread
RAG Vector Store: ChromaDB (careplus_clinic_faq collection)
Environment: Google Colab (using Colab Secrets for GROQ_API_KEY and Google OAuth for Sheets)
Clinic Directory (Fictional Data)

Opening Hours: Monday – Saturday, 9:00 AM to 8:00 PM (Closed on Sundays)

Doctor	Speciality	Consultation Fee	Consultation Days	Time Slots
Dr. Priya	Dermatologist	Rs 500	Mon – Sat	10:00 AM, 11:30 AM, 04:00 PM, 05:30 PM
Dr. Rahul	General Physician	Rs 300	Mon – Sat	09:30 AM, 11:00 AM, 05:00 PM, 06:30 PM
Dr. Ananya	Dentist	Rs 400	Mon – Sat	10:00 AM, 12:00 PM, 04:30 PM, 06:00 PM
Dr. Kiran	Cardiologist	Rs 800	Mon, Wed, Fri, Sat	10:00 AM, 11:00 AM, 12:00 PM
Dr. Sneha	Pediatrician	Rs 450	Mon – Sat	09:30 AM, 11:00 AM, 04:00 PM, 05:30 PM
Architecture (Day 6 LangGraph Workflow)
Google Sheets Schema (CarePlus Clinic Appointments)
Doctors worksheet: doctor_name, speciality, fee, date, time_slot, status (Available / Booked)
Appointments worksheet: appointment_id, patient_name, contact_number, doctor_name, speciality, date, time_slot, fee, status (Confirmed / Rescheduled / Cancelled)
Notebook Progression
Section	Concepts Covered
Day 1	Original workshop intro (Groq LLM initialization, basic system prompt, prompt guard test)
Day 2	OpenAI-compatible Groq client, Python dictionaries, JSON, typed functions, @log_call decorator, chat loop
Day 3	LangChain ChatPromptTemplate, MessagesPlaceholder, StrOutputParser, conversation history, automated CSV evaluation
Day 4	Google Sheets (gspread) setup & seeding, Pydantic validation, @tool definitions, create_agent tool calling
Day 5	ChromaDB RAG (search_faq) for clinic policies & InMemorySaver thread-based memory
Day 6	Structured intent classification, LangGraph StateGraph conditional routing, integrated multi-turn agent & end-to-end tests
How to Run (Google Colab)
Upload Clinic_Appointment_Management_Agent.ipynb to Google Colab.
Open the Secrets (key icon) tab in the left sidebar and add:
Name: GROQ_API_KEY
Value: your Groq API key (enable notebook access).
Run the cells in top-to-bottom order (Days 4 and 5 must run before the final Day 6 workflow).
In Day 4, complete the Google authentication prompt so gspread can create and update the "CarePlus Clinic Appointments" spreadsheet in your Google Drive.
Example Conversation

Patient: Hi, I want to book an appointment with a dermatologist.
Agent: Sure! We have Dr. Priya (Dermatologist, Rs 500). Would you like me to check her available slots for a specific date?
Patient: Yes, tomorrow.
Agent: Available slots for Dr. Priya tomorrow are: 10:00 AM, 11:30 AM, 04:00 PM, and 05:30 PM. Which time would you prefer?
Patient: Book 10:00 AM.
Agent: May I have your name and 10-digit contact number to confirm the booking?
Patient: My name is Ravi and my number is 9876543210.
Agent: Your appointment is confirmed! ID: APT-1003 | Doctor: Dr. Priya (Dermatologist) | Time: 10:00 AM | Fee: Rs 500.
