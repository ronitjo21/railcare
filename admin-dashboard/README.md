# RailCare - Admin Dashboard

This is the React frontend for the RailCare admin dashboard.

## Prerequisites

- Node.js (v18 or higher)
- npm or yarn

## Getting Started

1.  **Install dependencies:**

    ```bash
    npm install
    ```

2.  **Run the development server:**

    Make sure the FastAPI backend is running on `http://localhost:8000`.

    ```bash
    npm run dev
    ```

    The admin dashboard will be available at `http://localhost:5174`.

## Environment Variables

The API base URL is configured in the `.env` file:

- `VITE_API_BASE_URL`: The base URL for the admin API (e.g., `http://localhost:8000/api/v1/admin`)

The UI uses port **5174** with strict port selection so it does not collide with the source code analyzer on 5173. API requests use the Vite `/api` proxy to the backend on port 8000. Start the backend with `.venv/bin/python -m uvicorn app.main:app --host 127.0.0.1 --port 8000` from `../railcare-api`.
