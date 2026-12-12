# 🧪 Medical Laboratory Automation & Diagnostic Support System

A backend-focused web application built with **Flask** to automate medical laboratory workflows, manage role-based operations, record patient test results, and provide automated preliminary disease diagnosis subject to physician verification.

> **Project Focus:** This project prioritizes **backend architecture, role-based access control (RBAC), relational database modeling, and business logic** over frontend UI/UX styling.

🔗 **Live Demo:** [https://laboratory-287y.onrender.com](https://laboratory-287y.onrender.com)

---

## 🔑 Demo Credentials

You can test the full administrative workflow using the following demo account (which allows creating staff/physician accounts to test other roles):

- **Role:** Administrator
- **Username:** `Bushra_1`
- **Password:** `PASS!!word123`

*(Note: Free-tier hosting may take ~30–50 seconds to wake up on the very first request).*

---

## ⚙️ Core Workflow & Features

### 1. Role-Based Access Control (RBAC)
- **Administrator:** Full system oversight with privileges to create and manage staff accounts.
- **Laboratory Staff:** Authorized to register new patients, assign laboratory tests, and input quantitative test results.
- **Doctor:** Reviews automated diagnostic suggestions based on lab results and holds final authority to **confirm or reject** the diagnosis.

### 2. Patient & Test Management
- **Patient Records:** Structured storage of patient profiles linked to their historical and current laboratory visits.
- **Reference Range Engine:** Tracks laboratory tests with defined normal reference intervals (`Low` and `High` thresholds) to evaluate abnormal readings.

### 3. Automated Preliminary Diagnosis & Verification
- **Diagnostic Decision Logic:** Features an automated diagnosis trigger that evaluates a patient's test results against clinical thresholds to suggest potential conditions.
- **Human-in-the-Loop Verification:** Ensures clinical accuracy by requiring a physician to explicitly validate (confirm or rule out) the system's preliminary diagnosis.

### 4. Security & Cloud Persistence
- **Authentication:** Secure login, password hashing (`Flask-Bcrypt`), session management (`Flask-Login`), and mandatory initial password change workflows for newly created staff accounts.
- **Serverless Cloud Database:** Migrated from local SQLite to **PostgreSQL (Neon)** for reliable, persistent data storage across deployments.

---

## 🛠️ Tech Stack

- **Backend Framework:** Python 3, Flask
- **Database & ORM:** PostgreSQL (Neon), SQLAlchemy, Flask-Migrate
- **Security:** Flask-Login, Flask-Bcrypt, Environment Variable Configuration
- **Frontend:** HTML5, CSS3, Jinja2 Templates, CKEditor (Minimalist functional UI)
- **Deployment:** Render (CI/CD integrated with GitHub)

---

## 🚀 Local Setup & Installation

1. **Clone the repository:**
   ```bash
   git clone https://github.com
   cd Laboratory
   ```

2. **Create and activate a virtual environment:**
   ```bash
   python -m venv .venv
   # Windows:
   .venv\Scripts\activate
   # macOS/Linux:
   source .venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables:**
   ```bash
   export SECRET_KEY="your-secret-key"
   export DATABASE_URL="your-postgresql-connection-string"
   ```

5. **Run the application:**
   ```bash
   python run.py
   ```
   *(Note: Update `run.py` if your main entry script has a different filename).*

---

## 👩‍💻 Author

**Bushra Alkawi**  
- GitHub: [@Bushra-Alkawi](https://github.com)
