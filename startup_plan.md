# DesignDesk Startup Plan

The DesignDesk application requires a MySQL database and a Flask backend to function. This plan covers the verification of the database and the startup of the backend server.

## Status Overview
- **Database**: MySQL is verified and running. Database `db_workbench_app` exists and contains all required tables.
- **Backend**: Flask server has been started and is successfully running on [http://localhost:3000](http://localhost:3000).
- **Frontend**: Served automatically by Flask from the `designdesk_app` directory.

---

## 1. Database Verification
- **MySQL Service Status**: `Running` (Service: `MySQL80`)
- **Database Verified**: `db_workbench_app`
- **Tables Confirmed**:
  - `users` (Users and credentials)
  - `projects` (Active project details, budgets, progress)
  - `inquiries` (Submitted client leads)
  - `messages` (Messaging system logs)
  - `milestones` (Milestone progress tracking)
  - `payments` (Financial payment transactions)
  - `project_expenses` (Project expense ledger)
  - `inventory` (Studio inventory assets)
  - `files` (Uploaded files & layouts)

---

## 2. Backend Startup
- **Cwd**: `d:\MY PROJECT\SEM 2\flask_backend`
- **Command Run**: `python app.py`
- **Background Command ID**: `ee60eef9-1fb3-4a3b-8fe2-9afeba283627`
- **Server Port**: `3000`
- **Debug Mode**: Enabled (`debug=True`)

---

## Accessing the Application
You can now access the running application directly in your browser:
- **Main Landing Page**: [http://localhost:3000/](http://localhost:3000/) or [http://localhost:3000/index.html](http://localhost:3000/index.html)
- **Designer Dashboard**: [http://localhost:3000/designer.html](http://localhost:3000/designer.html)
- **Client Workspace**: [http://localhost:3000/client.html](http://localhost:3000/client.html)
- **Authentication**: [http://localhost:3000/auth.html](http://localhost:3000/auth.html)
