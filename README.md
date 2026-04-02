# HRMS — Human Resource Management System
### Local Biometric Attendance System for Small Offices

> Built with Django · MySQL · Tailwind CSS · pyzk (ZKTeco protocol)

---

## WHAT THIS SYSTEM DOES

- **Employee Management** — Add, edit, delete, and view all employees with full CRUD
- **Biometric Sync** — Connect to S-B8CB fingerprint device over LAN and download attendance logs
- **Attendance Reports** — Filter daily attendance by date, employee, or department
- **Sync Audit Trail** — Every sync operation is logged with counts and error details
- **Duplicate Prevention** — Re-syncing the device never creates duplicate records
- **Offline-first** — No internet required. Runs entirely on the HR laptop

---

## SYSTEM REQUIREMENTS

| Component        | Requirement                          |
|-----------------|--------------------------------------|
| OS              | Windows 10 / 11                      |
| Python          | 3.10 or higher                       |
| MySQL           | 8.0 or higher                        |
| Network         | HR laptop and device on same LAN     |
| Biometric Device| S-B8CB (ZKTeco-compatible, port 4370)|

---

## NETWORK SETUP

```
[S-B8CB Device]──LAN──[Router]──WiFi──[HR Laptop]
   192.168.1.201          192.168.1.1     192.168.1.105
```

- Fingerprint device is connected to the router via LAN cable
- HR laptop is on the same router via WiFi or LAN
- Both must be on the same subnet (e.g., 192.168.1.x)
- The device uses port **4370** (ZKTeco default protocol)

---

## STEP-BY-STEP INSTALLATION

### STEP 1 — Install Python

1. Download Python 3.10+ from https://www.python.org/downloads/
2. During installation, **check "Add Python to PATH"**
3. Verify: open Command Prompt and run:
   ```
   python --version
   ```

---

### STEP 2 — Install MySQL

1. Download MySQL Community Server from https://dev.mysql.com/downloads/mysql/
2. Install with default settings
3. During setup, set a **root password** — remember it
4. After installation, open **MySQL Command Line Client** or **MySQL Workbench**

---

### STEP 3 — Create the Database and User

Open MySQL Command Line Client and run:

```sql
-- Copy from setup_db.sql, or run it directly:
mysql -u root -p < setup_db.sql
```

Or paste manually:

```sql
CREATE DATABASE IF NOT EXISTS hrms_db CHARACTER SET utf8mb4;
CREATE USER IF NOT EXISTS 'hrms_user'@'127.0.0.1' IDENTIFIED BY 'hrms_pass';
GRANT ALL PRIVILEGES ON hrms_db.* TO 'hrms_user'@'127.0.0.1';
FLUSH PRIVILEGES;
```

> ⚠️ Remember your username and password — you'll need them in Step 5.

---

### STEP 4 — Set Up the Project

Open **Command Prompt** and navigate to where you saved the project:

```cmd
cd C:\Users\YourName\Desktop\hrms_project
```

Create a virtual environment (keeps dependencies isolated):

```cmd
python -m venv venv
venv\Scripts\activate
```

You should see `(venv)` at the start of the prompt.

Install all dependencies:

```cmd
pip install -r requirements.txt
```

> If `mysqlclient` fails to install on Windows, try:
> ```
> pip install mysqlclient --only-binary=:all:
> ```
> Or download the `.whl` file from https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient

---

### STEP 5 — Configure the Project

Open `hrms/settings.py` in VS Code and update the database section:

```python
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.mysql',
        'NAME': 'hrms_db',
        'USER': 'hrms_user',      # ← your MySQL username
        'PASSWORD': 'hrms_pass',  # ← your MySQL password
        'HOST': '127.0.0.1',
        'PORT': '3306',
    }
}
```

Also update the biometric device IP if different from default:

```python
BIOMETRIC_DEVICE_IP = '192.168.1.201'   # ← your device's IP
BIOMETRIC_DEVICE_PORT = 4370             # ← usually 4370 for ZKTeco
```

**How to find your device's IP:**
- Log into your router at `http://192.168.1.1` → connected devices
- Or check the device's network settings menu directly on the device screen

---

### STEP 6 — Run Database Migrations

```cmd
python manage.py makemigrations
python manage.py migrate
```

This creates all the database tables automatically.

---

### STEP 7 — Create Admin Account (optional)

```cmd
python manage.py createsuperuser
```

Follow the prompts. Access admin panel at: `http://localhost:8000/admin/`

---

### STEP 8 — Start the Server

```cmd
python manage.py runserver
```

Open your browser and go to:
```
http://localhost:8000
```

You will be redirected to the Dashboard automatically.

---

## HOW TO USE THE SYSTEM

### Adding Employees

1. Click **Add Employee** in the sidebar
2. Fill in: Name, Email, Department, Position, and **Fingerprint ID**
3. The **Fingerprint ID must match the User ID in the biometric device**
   - On the device: go to Menu → User Management → View Users
   - Each user has a numeric ID — use that exact number
4. Click **Add Employee**

---

### Syncing Attendance

1. Make sure the biometric device is **powered on** and **connected to the LAN**
2. Make sure the HR laptop is on the **same network** as the device
3. On the Dashboard, click **"Sync Attendance"**
4. Wait for the sync to complete (usually 5–15 seconds)
5. Success message shows: how many records were fetched, inserted, and skipped

The system will **never create duplicates** — you can sync as many times as you want safely.

---

### Testing Device Connection

Before syncing, click **"Test Device"** on the dashboard.
- ✅ Green = device is reachable, ready to sync
- ❌ Red = device unreachable — check power, LAN cable, network

---

### Viewing Attendance Reports

- Go to **Daily Report** in the sidebar
- Filter by date, employee, or department
- Use the quick buttons: Today, Yesterday, etc.

---

## PROJECT FILE STRUCTURE

```
hrms_project/
│
├── hrms/                          ← Django project configuration
│   ├── settings.py                ← All settings (DB, device IP, timezone)
│   ├── urls.py                    ← Root URL routing
│   └── wsgi.py
│
├── employees/                     ← Employee management app
│   ├── models.py                  ← Employee + Department database models
│   ├── views.py                   ← CRUD views (list, add, edit, delete)
│   ├── forms.py                   ← Employee form with department autocreation
│   ├── urls.py                    ← Employee URL patterns
│   └── templates/employees/
│       ├── employee_list.html
│       ├── employee_form.html
│       ├── employee_detail.html
│       └── employee_confirm_delete.html
│
├── attendance/                    ← Attendance + biometric integration app
│   ├── models.py                  ← AttendanceLog + SyncLog models
│   ├── views.py                   ← Dashboard, sync, report views
│   ├── biometric.py               ← ⭐ Core device communication logic
│   ├── urls.py                    ← Attendance URL patterns
│   └── templates/attendance/
│       ├── attendance_report.html
│       ├── employee_history.html
│       └── sync_logs.html
│
├── templates/
│   ├── base.html                  ← Shared layout (sidebar, nav, styles)
│   └── dashboard.html             ← Main dashboard page
│
├── setup_db.sql                   ← MySQL setup script
├── requirements.txt               ← Python dependencies
└── manage.py                      ← Django management commands
```

---

## DATABASE SCHEMA

### employees_employee

| Column         | Type         | Notes                                     |
|----------------|--------------|-------------------------------------------|
| id             | INT PK       | Auto-increment primary key                |
| name           | VARCHAR(150) | Employee full name                        |
| email          | VARCHAR(254) | Unique email address                      |
| department_id  | INT FK       | FK → employees_department                 |
| position       | VARCHAR(100) | Job title                                 |
| fingerprint_id | INT UNIQUE   | Must match biometric device User ID       |
| phone          | VARCHAR(20)  | Optional phone number                     |
| date_joined    | DATE         | Auto-set on creation                      |
| is_active      | BOOLEAN      | Soft-disable without deleting             |

### attendance_attendancelog

| Column       | Type         | Notes                                       |
|--------------|--------------|---------------------------------------------|
| id           | INT PK       | Auto-increment primary key                  |
| employee_id  | INT FK       | FK → employees_employee                     |
| timestamp    | DATETIME     | Exact scan time from device                 |
| device_id    | VARCHAR(50)  | Device identifier (e.g., "S-B8CB")          |
| status       | VARCHAR(20)  | check-in / check-out / break-out / etc.     |
| raw_user_id  | INT          | Original user_id from device (for debugging)|
| UNIQUE       |              | (employee_id, timestamp) — no duplicates    |

### attendance_synclog

| Column           | Type         | Notes                             |
|------------------|--------------|-----------------------------------|
| id               | INT PK       | Auto-increment                    |
| synced_at        | DATETIME     | When sync ran (auto)              |
| records_fetched  | INT          | Total records from device         |
| records_inserted | INT          | New records added to DB           |
| records_skipped  | INT          | Duplicates or unmapped IDs        |
| status           | VARCHAR(10)  | success / partial / failed        |
| error_message    | TEXT         | Error detail if sync failed       |
| device_ip        | VARCHAR(50)  | IP used during sync               |

---

## TROUBLESHOOTING

### "Cannot reach device" on sync

1. Is the device powered ON?
2. Is the LAN cable plugged into the device AND the router?
3. Is the HR laptop on the SAME network (same router)?
4. Can you ping the device? Open CMD and run:
   ```
   ping 192.168.1.201
   ```
   If no reply → network issue. Check cables and device IP.
5. Is the IP correct? Check `settings.py` → `BIOMETRIC_DEVICE_IP`
6. Some devices need the password set to `0` (default). Check device settings.

---

### "pyzk not installed"

```cmd
pip install pyzk
```

---

### "mysqlclient install fails"

On Windows, install from a pre-built wheel:
1. Go to: https://www.lfd.uci.edu/~gohlke/pythonlibs/#mysqlclient
2. Download the `.whl` matching your Python version
3. Install: `pip install mysqlclient‑2.x.x‑cpXX‑win_amd64.whl`

---

### Fingerprint ID not mapping to employee

The error "No employee found for fingerprint_id=X" means:
- An employee scanned their fingerprint but their device User ID doesn't exist in your HR database
- Solution: In the HRMS, edit the employee and set their **Fingerprint ID** to match exactly what the device shows for that user

---

### Timezone issues (timestamps look wrong)

In `settings.py`, ensure:
```python
TIME_ZONE = 'Asia/Kolkata'
USE_TZ = True
```

---

## DAILY WORKFLOW FOR HR

```
Morning:
  1. Open browser → http://localhost:8000
  2. Dashboard shows yesterday's sync status

After lunch or end of day:
  3. Click "Sync Attendance"
  4. Check the summary message
  5. Go to Daily Report to review attendance

Weekly:
  6. Check Sync History for any failed syncs
  7. Review employees with no attendance this week
```

---

## SECURITY NOTES

- This system runs on `localhost` — only accessible from the HR laptop
- No login is required by default (add Django auth if needed)
- Change the `SECRET_KEY` in `settings.py` before going live
- Use a strong MySQL password

---

## ADDING DJANGO LOGIN (Optional)

If you want to protect the HRMS with a username/password login:

1. Add to `settings.py`:
   ```python
   LOGIN_URL = '/admin/login/'
   LOGIN_REDIRECT_URL = '/attendance/dashboard/'
   ```

2. Wrap views with `@login_required` decorator in each `views.py`

3. Create users via: `python manage.py createsuperuser`

---

*Built for local office use. No cloud. No subscriptions. All data stays on your laptop.*
