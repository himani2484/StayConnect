# StayConnect - Hostel Management System 🏠

StayConnect is a comprehensive full-stack web application designed to streamline hostel operations, bridge the communication gap between students, parents, and hostel administrators, and digitize daily logs like gate entries, complaints, and notices.

---

## 🚀 Features

### 👤 Admin Panel
- **Student Database:** Manage and view all registered hostellers.
- **Notice & Announcements:** Post or update central hostel notices with optional file attachments.
- **Entry/Exit Management:** Add, edit, and delete gate entry logs for students.
- **Complaint Resolver:** Track student grievances and update status (Pending/Resolved) with inline replies.
- **Parent Query Desk:** Address specific concerns raised by parents.

### 🎓 Student Portal
- **Central Records:** View the entire hosteller list/records.
- **Digital Complaints:** File complaints with an optional image upload (e.g., maintenance issues) and chat on thread.
- **Resource Sharing:** Upload and access academic or hostel resources shared by peers.
- **Gate Pass Logs:** Monitor personal past entry and exit records.

### 👥 Parent Portal
- **Child Tracking:** Exclusively view the gate entry/exit logs of their own child using linked usernames.
- **Direct Queries:** Raise direct queries to the hostel warden/admin and view official responses.

---

## 🛠️ Tech Stack

- **Backend Framework:** Python (Flask)
- **Database:** SQLite (SQLAlchemy ORM)
- **Frontend:** HTML5, CSS3 (No JavaScript architecture)
- **Security:** Werkzeug Password Hashing (`scrypt`)
- **Automation:** APScheduler (Auto-cleanup logs older than 6 months)
- **Mailing:** Flask-Mail (OTP-based secure Registration & Password Reset)

---

## 🏃‍♂️ How to Run the Project Locally

### 1. Prerequisites
Make sure you have **Python 3.x** installed on your system.

### 2. Clone/Extract the Project
Navigate to your project root directory:
```bash
cd "D:\StayConnect"
```

### 3. Activate the Virtual Environment
Open PowerShell and run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned
.\venv\Scripts\Activate.ps1
```

### 4. Install Dependencies
*(Ensure your virtual environment is active)*
```bash
pip install flask flask_sqlalchemy flask_mail pytz apscheduler werkzeug
```

### 5. Run the Application
Start the Flask server:
```bash
python app.py
```
Open your browser and navigate to: `http://127.0.0.1:5000`

---

## 🔒 Default Credentials (For Evaluation)
- **Admin Username:** `admin`
- **Admin Password:** `admin123`