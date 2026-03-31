# ⬡ CYBER TANK — GH Raisoni College of Engineering & Management

> **The Shark Tank of Cybersecurity** — A full-stack event website with registration, PPT uploads, and admin dashboard.

---

## 📁 Project Structure

```
cybertank/
├── app.py                   # Flask backend (all routes, models, logic)
├── requirements.txt         # Python dependencies
├── Procfile                 # For Render / Railway deployment
├── .gitignore
├── README.md
├── instance/
│   └── cybertank.db         # SQLite database (auto-created)
├── static/
│   ├── css/
│   │   └── style.css        # Global cyberpunk stylesheet
│   └── uploads/
│       └── ppts/            # Uploaded PPT files (auto-created)
└── templates/
    ├── base.html             # Nav, particles, flash messages
    ├── index.html            # Home / landing page
    ├── register.html         # Live registration form
    ├── register_success.html # Post-registration confirmation
    ├── submit_ppt.html       # PPT upload page
    ├── ppt_success.html      # Post-upload confirmation
    ├── admin_login.html      # Admin password gate
    ├── admin_dashboard.html  # Stats, revenue, recent regs
    ├── admin_registrations.html  # Full registration table + actions
    └── admin_ppts.html       # PPT submissions + download/review
```

---

## 🚀 Local Setup

### 1. Clone / download the project
```bash
git clone https://github.com/YOUR_USERNAME/cybertank.git
cd cybertank
```

### 2. Create virtual environment
```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run the app
```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## 🔑 Admin Access

- URL: `http://localhost:5000/admin/login`
- Default Password: `cybertank@admin2024`

> ⚠️ **Change the admin password** in `app.py` before going live:
> ```python
> ADMIN_PASSWORD = 'your-secure-password-here'
> ```

---

## 📊 Admin Features

| Feature | URL |
|---|---|
| Dashboard (stats, revenue) | `/admin` |
| All Registrations | `/admin/registrations` |
| Filter by status | `/admin/registrations?status=pending` |
| Change registration status | Click dropdown in table |
| Delete registration | Delete button in table |
| View PPT submissions | `/admin/ppts` |
| Download PPT files | Download button on each card |
| Mark PPT as reviewed | Review button on each card |
| Revenue stats (live) | Auto-loaded on dashboard |

---

## 💰 Entry Fees

| Type | Fee |
|---|---|
| Solo (1 member) | ₹149 |
| Duo (2 members) | ₹249 |
| Team (3–4 members) | ₹399 |

Prize Pool: **₹25,000** + Certificates for ALL participants

---

## 🌐 Deploy to Render (Free Hosting)

### 1. Push to GitHub (see below)

### 2. Create account at [render.com](https://render.com)

### 3. New → Web Service → Connect your GitHub repo

### 4. Settings:
- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn app:app`
- **Environment:** Python 3

### 5. Click Deploy — your site will be live!

> Note: On Render free tier, SQLite works but files reset on redeploy. For production use PostgreSQL (Render provides it free).

---

## 🐙 Push to GitHub

```bash
# Initialize git (if not already)
git init

# Add all files
git add .

# First commit
git commit -m "🚀 Initial commit - CYBER TANK full-stack app"

# Add your GitHub remote
git remote add origin https://github.com/YOUR_USERNAME/cybertank.git

# Push
git push -u origin main
```

---

## ⚙️ Configuration

Edit `app.py` to change:

```python
app.config['SECRET_KEY'] = 'change-this-in-production'
ADMIN_PASSWORD = 'cybertank@admin2024'   # Change this!
```

---

## 📱 Pages

| Page | URL | Description |
|---|---|---|
| Home | `/` | Landing page with event info & live counter |
| Register | `/register` | Registration form with team type selection |
| Submit PPT | `/submit-ppt` | Drag & drop PPT/PDF upload |
| Admin Login | `/admin/login` | Password-protected admin gate |
| Admin Dashboard | `/admin` | Stats, revenue, recent registrations |
| Admin Registrations | `/admin/registrations` | Full table with filter + actions |
| Admin PPTs | `/admin/ppts` | All submitted PPTs with download |

---

## 🛡️ Tech Stack

- **Backend:** Python + Flask + SQLAlchemy
- **Database:** SQLite (local) / PostgreSQL (production)
- **Frontend:** Vanilla HTML + CSS (Orbitron, Rajdhani, Share Tech Mono fonts)
- **Hosting:** Render / Railway / Any Python host

---

*Built for GH Raisoni College of Engineering & Management, Nagpur — CSE Cybersecurity Department*
