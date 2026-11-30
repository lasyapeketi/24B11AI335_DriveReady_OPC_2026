# 🏥 CarePlus – AI-Powered Clinic Appointment Management Agent

An intelligent, AI-powered clinic assistant designed to simplify appointment scheduling and clinic information management through natural language conversations.

CarePlus helps patients check doctor availability, book appointments, reschedule or cancel existing appointments, and get answers to frequently asked questions. It uses AI agents and workflow orchestration to provide a smooth, conversational experience in **English and Telugu**.

## ✨ Key Features

### 📅 Appointment Management
- Check doctor availability and available time slots.
- Book appointments with doctors.
- View existing appointment details.
- Reschedule appointments based on availability.
- Cancel appointments with patient confirmation.
- Generate and provide unique Appointment IDs.
- Prevent double booking by checking slot availability.

### 🤖 AI-Powered Conversational Assistant
- Understands patient requests using Large Language Models (LLMs).
- Supports multi-turn conversations.
- Remembers conversation context.
- Asks follow-up questions when required information is missing.
- Responds in English or Telugu based on the patient's language.

### 🧠 Intelligent Query Classification
Automatically classifies incoming messages into four categories:

- **Appointment:** Booking, availability, rescheduling, cancellation and appointment details.
- **FAQ:** Clinic timings, consultation fees, doctor specialities and clinic policies.
- **Medical:** Medical-related queries are redirected with a safe response.
- **Other:** General greetings and unrelated conversations.

### 📚 RAG-Based FAQ System
- Uses ChromaDB for vector-based information retrieval.
- Retrieves relevant information from the clinic's FAQ knowledge base.
- Answers questions about clinic policies, consultation fees, payment methods and required documents.
- Reduces unsupported or invented responses by grounding FAQ answers in stored information.

### 🔄 Intelligent Workflow Orchestration
- Uses LangGraph to manage the conversation workflow.
- Routes queries to the appropriate specialized agent.
- Maintains conversation state across multiple interactions.
- Uses conditional routing to handle different patient intents.

### 🛡️ Safety and Validation
- Validates patient information using Pydantic.
- Requires a valid 10-digit contact number.
- Checks availability before confirming appointments.
- Requires confirmation before cancellation.
- Does not provide medical diagnoses, prescriptions or treatment recommendations.

## 👨‍⚕️ Clinic Information

The project uses a sample multi-speciality clinic named **CarePlus Multi-Speciality Clinic**.

| Doctor | Speciality | Consultation Fee |
|---|---|---:|
| Dr. Priya | Dermatologist | ₹500 |
| Dr. Rahul | General Physician | ₹300 |
| Dr. Ananya | Dentist | ₹400 |
| Dr. Kiran | Cardiologist | ₹800 |
| Dr. Sneha | Pediatrician | ₹450 |

**Clinic Timings:** Monday to Saturday, 9:00 AM – 8:00 PM.

**Sunday:** Closed.

*Note: Doctor information, fees, schedules and clinic policies are sample project data.*

## 🛠️ Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| LangChain | LLM integration and agent creation |
| LangGraph | Workflow orchestration and conditional routing |
| Groq | LLM inference |
| GPT-OSS-120B | Language model |
| Pydantic | Data validation and structured outputs |
| Google Sheets | Appointment and doctor schedule storage |
| gspread | Google Sheets integration |
| ChromaDB | Vector database for FAQ retrieval |
| Google Colab | Development and execution environment |

## ⚙️ System Workflow

1. Patient sends a message in English or Telugu.
2. The intent classifier identifies the type of request.
3. LangGraph routes the request to the appropriate handler.
4. The Appointment Agent handles scheduling operations, or the FAQ Agent retrieves relevant clinic information.
5. The required tools interact with Google Sheets or the FAQ knowledge base.
6. The assistant generates a response and maintains conversation context.

## 🚀 Getting Started

### Prerequisites

- Python 3.10+
- Google Account
- Groq API Key
- Google Colab
- Google Sheets access

### Step 1: Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <YOUR_PROJECT_FOLDER>
```

### Step 2: Open the Notebook

Upload or open `Clinic_Appointment_Management_Agent.ipynb` in Google Colab.

### Step 3: Install Dependencies

Run the installation cells in the notebook.

Main dependencies include:

```bash
pip install langchain langchain-groq langgraph
pip install chromadb
pip install gspread
pip install pydantic
```

### Step 4: Configure Groq API Key

1. Generate an API key from the Groq Console.
2. Open Google Colab.
3. Navigate to the Secrets section.
4. Add a secret named `GROQ_API_KEY`.
5. Store your API key as its value.
6. Enable notebook access to the secret.

**Important:** Never upload your API key or other credentials to GitHub.

### Step 5: Configure Google Sheets

- Authenticate your Google account when prompted.
- Allow the notebook to access Google Sheets.
- The notebook creates or accesses a spreadsheet named `CarePlus Clinic Appointments`.
- It maintains separate worksheets for doctor schedules and appointments.

### Step 6: Run the Notebook

Execute the notebook cells in order, ensuring that the required dependencies, Google Sheets setup, clinic tools and FAQ knowledge base are initialized before running the final integrated agent.

Run the final interactive chat cell to communicate with the clinic assistant.

## 💬 Example Conversations

**1. Checking Doctor Availability**

Patient:
> Is Dr. Priya available tomorrow?

Assistant:
> Let me check Dr. Priya's available appointment slots for tomorrow.

**2. Booking an Appointment**

Patient:
> I want to book an appointment with a dermatologist.

Assistant:
> Sure! May I know your preferred date and time?

**3. Clinic FAQ**

Patient:
> What are your clinic timings?

Assistant:
> CarePlus Clinic is open Monday to Saturday from 9:00 AM to 8:00 PM.

**4. Medical Safety**

Patient:
> What medicine should I take for a fever?

Assistant:
> I cannot provide medical advice or prescriptions, but I can help you book an appointment with a doctor.

**5. Telugu Language Support**

Patient:
> రేపు డాక్టర్ అపాయింట్మెంట్ కావాలి.

Assistant:
> తప్పకుండా! మీకు ఏ స్పెషలిస్ట్ డాక్టర్‌తో అపాయింట్మెంట్ కావాలి?

## 📂 Project Structure

```text
Clinic-Appointment-Management-Agent/
│
├── Clinic_Appointment_Management_Agent.ipynb
│
└── README.md
```

## 🔮 Future Enhancements

- Develop a web-based patient interface.
- Integrate WhatsApp for appointment booking and reminders.
- Add automated appointment notifications.
- Integrate online payment facilities.
- Add doctor and receptionist dashboards.
- Implement role-based authentication.
- Integrate a real clinic management database.
- Add multilingual support for additional regional languages.

## 🎯 Project Objective

The primary objective of CarePlus is to reduce manual appointment scheduling efforts, improve patient communication and make clinic information more accessible through an intelligent conversational AI system.

## ⚠️ Disclaimer

CarePlus is an educational project prototype that uses sample clinic information and schedules. It is not a production-ready healthcare management system. It does not provide medical diagnoses, prescriptions or treatment recommendations.

## 👩‍💻 Author

**Lasya**

Developed as an AI Agent development project.

---

⭐ If you find this project interesting, consider giving the repository a star!
