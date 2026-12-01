# 🚆 RailCare Assistant & Admin Dashboard — Simple Project Guide

Welcome! This document explains how the **RailCare Assistant** and **Admin Dashboard** work in simple, easy-to-understand language. Whether you are a developer, project manager, or administrator, this guide breaks down the system architecture, how the dashboard operates, how the database is structured, and how data flows through the application.

---

## 💡 1. What is this project?

The **RailCare** system is a smart, automated passenger assistance platform designed for Pune Metro. It helps passengers get instant help in three languages (**English, Hindi, and Marathi**) through two communication channels:

1. 💬 **WhatsApp Text Chat**: Passengers can send text messages on WhatsApp to ask about train timings, ticket fares, station routes, or lodge complaints.
2. 📞 **AI Voice Calling**: Passengers can call a phone number and talk directly to an AI voice assistant that understands spoken English, Hindi, or Marathi.

It also includes a **React Admin Dashboard** where metro staff and managers can view real-time statistics, manage passenger tickets, inspect chat/call transcripts, and monitor AI operational costs.

---

## 🏗️ 2. System Architecture

The project is split into two main parts:

```mermaid
graph TD
    A[📱 Passenger via WhatsApp / Voice Call] -->|Sends Message / Call| B[⚡ FastAPI Backend Service - railcare-api]
    B -->|Check Cache / Query AI| C[🤖 AI Engine & LangChain]
    B -->|Read & Write Data| D[(🗄️ Database - SQLite / PostgreSQL)]
    E[💻 Admin Staff] -->|Opens Dashboard in Browser| F[🎨 Admin Dashboard Frontend - React + Vite]
    F -->|REST API Requests| B
```

### Key Technologies Used:
- **Frontend ([`admin-dashboard`](/Users/ronitjoshi/railcare/admin-dashboard)):** Built with **React 18**, **TypeScript**, **Vite**, **Tailwind CSS**, and **Recharts**.
- **Backend ([`railcare-api`](/Users/ronitjoshi/railcare/railcare-api)):** Built with **Python 3.13**, **FastAPI**, **SQLAlchemy**, and **Uvicorn**.
- **AI & NLP:** Powered by **LangChain**, **OpenRouter (GPT-4o-mini / Gemini)**, and **Sarvam AI** (for Indian language speech recognition and voice synthesis).
- **Database:** **SQLite** (for easy zero-config local development) or **PostgreSQL** (for production deployments).

---

## 🖥️ 3. Detailed Guide to the Admin Dashboard

The **Admin Dashboard** is the command center for Metro operational staff. It is divided into 7 key sections:

```
┌────────────────────────────────────────────────────────────────────────┐
│                        RailCare Command Centre                    │
├───────────────┬────────────────────────────────────────────────────────┤
│ 📊 Dashboard  │  Passenger Care Command Centre                         │
│ 👥 Users      │  [ Passengers: 8 ] [ Conversations: 115 ]              │
│ 💬 Chats      │                                                        │
│ 🎟️ Tickets    │  Intent Mix:                                           │
│ 📜 Logs       │  • Complaints: 38%  • Enquiries: 38%                   │
│ 💰 Cost Audit │  • Suggestions: 12% • Appreciation: 12%               │
└───────────────┴────────────────────────────────────────────────────────┘
```

### 1. 🌐 Public Landing Page (`/`)
- **Who sees it:** Any passenger or public user.
- **What it shows:** 
  - Live system status badge (*System operational*).
  - Total tickets resolved this month.
  - Supported languages (English, Hindi, Marathi).
  - Active network station count (28 stations).
  - 7-day ticket resolution activity chart.

### 2. 🔐 Admin Login (`/login`)
- Secure login form requiring administrator credentials (`username` and `password`).
- Upon successful login, receives a secure **JSON Web Token (JWT)** that authorizes all subsequent admin API requests.

### 3. 📊 Command Centre / Dashboard Overview (`/admin`)
- **Key Metrics (KPI Cards):**
  - **Passengers:** Count of unique registered passengers.
  - **Conversations:** Total volume split by **WhatsApp Chat vs. Voice Calls**.
  - **Messages Today:** Volume of inbound/outbound messages.
  - **Open Tickets & Resolution Rate:** Percentage of resolved passenger complaints.
- **Charts & Visualizations:**
  - **7-Day Activity Chart:** An interactive purple area graph showing daily conversation trends.
  - **Intent Mix Pie Chart:** Visual breakdown of user messages into **Complaints**, **Enquiries**, **Suggestions**, and **Appreciation**.
  - **Recent Interactions List:** Live feed of the latest classified passenger messages.

### 4. 👥 Users Page (`/admin/users`)
- Directory of all passengers who have contacted RailCare.
- Displays passenger names, WhatsApp numbers, preferred language, registration date, and conversation counts.

### 5. 💬 Conversations & Calls Page (`/admin/conversations`)
- Displays full chat message threads and voice call logs.
- Shows whether a conversation happened via **Chat** or **Voice Call**.
- For voice calls, displays call duration (in seconds), detected spoken language, and call completion reason.

### 6. 🎟️ Tickets Page (`/admin/tickets`)
- Issue management table for handling passenger grievances and feedback.
- Each ticket has a unique reference token like `PM-8921` or `PM-3105`.
- **Status Workflow:** 
  $$\text{Pending} \longrightarrow \text{Approved} \longrightarrow \text{Resolved} \quad (\text{or Rejected})$$
- **Automatic Notification:** When an admin changes a ticket status to **Approved** or **Resolved**, the system automatically sends a WhatsApp message to the passenger in their preferred language (English, Hindi, or Marathi)!

### 7. 📜 Classification Logs Page (`/admin/logs`)
- Filterable audit table showing raw passenger messages alongside the AI's classification tags (e.g. *UPI Payment Failure*, *Lost Item*, *Train Timings*).

### 8. 💰 Cost Audit Page (`/admin/cost-audit`)
- Transparent cost monitoring page for AI usage.
- Tracks how much money is spent on LLM tokens (input/output), Speech-to-Text (STT), and Text-to-Speech (TTS).
- Highlights **Saved Costs** achieved by answering frequent queries from the fast local QA cache instead of calling external AI models.

---

## 🗄️ 4. Detailed Guide to the Database

The database stores all application data cleanly across 10 tables. Here is what each table does in simple terms:

```mermaid
erDiagram
    users ||--o{ conversations : "has many"
    conversations ||--o{ messages : "contains"
    conversations ||--o{ category_logs : "generates"
    conversations ||--o| call_sessions : "tracks"
    category_logs ||--o| complaint_tracking : "creates ticket"
    admin_users {
        int id PK
        string username
        string hashed_password
    }
    users {
        int id PK
        string whatsapp_number
        string name
    }
    conversations {
        int id PK
        int user_id FK
        string channel
        string status
        string preferred_language
    }
    messages {
        int id PK
        int conversation_id FK
        string role
        text content
    }
    category_logs {
        int id PK
        int conversation_id FK
        array categories
        string subcategory
    }
    complaint_tracking {
        int id PK
        string token UK
        string status
    }
```

### Database Tables Breakdown:

| Table Name | Description & Purpose | Important Fields |
| :--- | :--- | :--- |
| `admin_users` | Stores administrator accounts authorized to log into the web dashboard. | `id`, `username`, `hashed_password`, `created_at` |
| `users` | Stores passenger profiles who interact with the chatbot or call helpline. | `id`, `whatsapp_number`, `name`, `created_at` |
| `conversations` | Tracks each chat session or phone call session belonging to a passenger. | `id`, `user_id`, `channel` (*chat/call*), `status` (*active/closed*), `preferred_language` (*english/hindi/marathi*), `feedback_rating` |
| `messages` | Stores individual message transcripts (user questions and AI responses). | `id`, `conversation_id`, `role` (*user/assistant*), `content`, `created_at` |
| `category_logs` | Records the AI classification for each inbound passenger query. | `id`, `user_id`, `conversation_id`, `categories` (*complaint/enquiry/suggestion/appreciation*), `subcategory`, `message` |
| `complaint_tracking` | Manages ticket tokens generated for complaints or suggestions. | `id`, `category_log_id`, `user_id`, `conversation_id`, `token` (*e.g., PM-8921*), `category`, `status` (*pending/approved/resolved/rejected*) |
| `call_sessions` | Stores metadata for AI voice calling sessions. | `id`, `conversation_id`, `provider_call_id`, `status`, `direction`, `started_at`, `ended_at`, `detected_languages` |
| `response_source_log` | Records cost audit data for every AI operation to track token expenses & cache savings. | `id`, `source` (*cache/llm*), `operation` (*llm/tts/stt*), `input_units`, `output_units`, `actual_cost_inr`, `uncached_cost_inr` |
| `qa_cache` | Stores frequently asked questions and answers so the system doesn't need to re-query the AI. | `id`, `normalized_question`, `answer`, `language`, `hit_count` |
| `tts_audio_cache` | Caches synthesized voice clips for fast audio response in phone calls. | `id`, `cache_key`, `text`, `language`, `audio` (binary wave), `hit_count` |

---

## 🔄 5. Step-by-Step Data Flow Scenario

Let's follow what happens when a passenger sends a complaint on WhatsApp:

1. **Step 1 (Passenger Message):** A passenger texts: *"My money was deducted via UPI at Civil Court station, but ticket was not generated."*
2. **Step 2 (Backend Ingestion):** FastAPI receives the message via WhatsApp Webhook.
3. **Step 3 (User & Conversation Lookup):** The system checks if the user exists in `users`. If not, it creates a user record and opens a row in `conversations`.
4. **Step 4 (Cache & AI Processing):**
   - The backend checks `qa_cache`. Since this is a specific complaint (not a generic FAQ), it forwards the message to the AI engine.
   - The AI classifies the message intent as a **Complaint** under subcategory *"UPI Ticket Payment Failure"*.
5. **Step 5 (Ticket Token Generation):**
   - The backend creates a `category_logs` entry.
   - It generates a unique ticket token **`PM-8921`** in `complaint_tracking` with status `pending`.
   - The AI generates a polite response in Marathi containing the ticket token.
6. **Step 6 (Database Storage):** The message, response, category classification, ticket, and token cost log (`response_source_log`) are saved to the database.
7. **Step 7 (Dashboard Real-time View):**
   - An admin logged into the dashboard sees `PM-8921` appear on the **Tickets Page** and **Command Centre**.
8. **Step 8 (Resolution & Notification):**
   - The admin resolves the payment issue and clicks **"Resolve"** on the dashboard.
   - The dashboard calls `PATCH /api/v1/admin/tickets/1`.
   - The backend updates the ticket status to `resolved` and **automatically sends a WhatsApp text** to the passenger:
     > *"Good news! Your complaint (ticket PM-8921) has been resolved. Thank you for your patience."*

---

## 🚀 6. How to Run the Project Locally

### 1. Start the Backend Service
```bash
cd railcare-api
# Run backend on port 8000 using Python venv
PYTHONPATH=. .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
```
- **Backend API:** [http://localhost:8000](http://localhost:8000)
- **API Documentation:** [http://localhost:8000/docs](http://localhost:8000/docs)

### 2. Start the Admin Dashboard Frontend
```bash
cd admin-dashboard
npm run dev
```
- **Dashboard URL:** [http://localhost:5173/](http://localhost:5173/)
- **Default Admin Credentials:** Username: `admin` | Password: `admin123`

---

## 🎯 Summary
The RailCare project combines an intelligent **multilingual AI chatbot/voice assistant** with a **rich administrator dashboard** and a **structured SQL database**. It ensures passengers get quick assistance while giving metro management full control over ticket resolution, conversation history, and operational costs!
