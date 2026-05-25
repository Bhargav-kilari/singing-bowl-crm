# 🎵 Singing Bowl Outreach CRM

A **full-stack lead generation and Gmail outreach dashboard** for businesses selling singing bowls. Built with Flask, SQLite, and a modern dark-theme SaaS UI.

---

## ✨ Features

| Feature | Description |
|---|---|
| **Lead Management** | Add, view, search, filter, and delete leads |
| **Gmail Outreach** | Send professional HTML emails with one click |
| **Live Search** | Filter leads instantly by company, email, platform, or status |
| **Stats Dashboard** | Real-time stats cards with animated counters |
| **Responsive Design** | Works on desktop, tablet, and mobile |
| **Dark SaaS UI** | Premium gold & dark theme with smooth animations |
| **Toast Notifications** | Success/error feedback for all actions |
| **Delete Confirmation** | Modal popup prevents accidental deletions |
| **PDF Attachment** | Optionally attach a product presentation PDF to emails |

---

## 🚀 Quick Start

### 1. Clone / Navigate to project folder
```bash
cd singing-bowl-crm
```

### 2. Create a Python virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
```bash
# Copy the example file
copy .env.example .env       # Windows
cp .env.example .env         # Mac/Linux

# Then open .env and fill in your details
```

### 5. Run the Flask app
```bash
python app.py
```

Open your browser at: **http://localhost:5000**

---

## 📧 Gmail App Password Setup

> **Important:** You must use a **Gmail App Password**, NOT your regular Gmail password.

### Steps:
1. Go to your [Google Account Security settings](https://myaccount.google.com/security)
2. Enable **2-Step Verification** (required)
3. Search for **"App Passwords"** in the search bar
4. Click **App Passwords**
5. Under "Select app", choose **Mail**
6. Under "Select device", choose **Other (Custom name)** → type `SingingBowlCRM`
7. Click **Generate**
8. Copy the **16-character password** (e.g., `abcd efgh ijkl mnop`)
9. Paste it into your `.env` file as `GMAIL_PASSWORD=abcd efgh ijkl mnop`

---

## ⚙️ Environment Variables

Edit the `.env` file with your credentials:

```env
SECRET_KEY=your-strong-secret-key
GMAIL_USER=your_email@gmail.com
GMAIL_PASSWORD=xxxx xxxx xxxx xxxx
SENDER_NAME=Your Name
PDF_ATTACHMENT_PATH=C:/path/to/presentation.pdf
```

| Variable | Description |
|---|---|
| `SECRET_KEY` | Flask session secret key |
| `GMAIL_USER` | Your Gmail address |
| `GMAIL_PASSWORD` | Gmail App Password (16 chars) |
| `SENDER_NAME` | Name shown in "From" field |
| `PDF_ATTACHMENT_PATH` | Optional path to PDF to attach |

---

## 📂 Project Structure

```
singing-bowl-crm/
│
├── app.py              ← Flask routes & app setup
├── database.py         ← SQLite CRUD operations
├── email_sender.py     ← Gmail SMTP email sending
├── requirements.txt    ← Python dependencies
├── .env.example        ← Environment variable template
├── README.md           ← This file
│
├── templates/
│   ├── layout.html     ← Base layout (sidebar, navbar, modal)
│   └── index.html      ← Main dashboard page
│
├── static/
│   ├── css/
│   │   └── style.css   ← All styles (dark theme, animations)
│   ├── js/
│   │   └── script.js   ← All JavaScript (AJAX, toasts, search)
│   └── images/
│
└── instance/
    └── leads.db        ← SQLite database (auto-created)
```

---

## 🧪 Testing the Application

### Add Sample Leads

1. Open the app at http://localhost:5000
2. Use the **"Add New Lead"** form on the right panel
3. Fill in:
   - **Company Name**: `Zen Wellness Studio`
   - **Email**: `contact@zenwellness.com`
   - **Platform**: `Etsy`
   - **Status**: `New`
4. Click **"Add Lead"**

### Test Email Sending

1. Ensure `.env` is configured with valid Gmail credentials
2. Add a lead with your own email address for testing
3. Click the **📧 envelope icon** on that lead row
4. A toast notification will confirm success or show the error

### Test Search & Filter

- Type in the **search bar** to filter by company or email
- Use the **Platform** dropdown to filter by source
- Use the **Status** dropdown to filter by lead stage

---

## 🛠️ API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Main dashboard |
| POST | `/add_lead` | Add a new lead |
| POST | `/delete_lead/<id>` | Delete a lead (returns JSON) |
| POST | `/send_email/<id>` | Send outreach email (returns JSON) |
| GET | `/api/leads` | Get all leads as JSON |

---

## 📦 Dependencies

```
Flask==3.0.3
python-dotenv==1.0.1
```

All email functionality uses Python's built-in `smtplib` and `email` modules — no extra dependencies needed!

---

## 🎨 UI Features

- **Dark SaaS theme** with gold (#f0c040) accent color
- **Glassmorphism** navbar with backdrop blur
- **Count-up animations** on stat cards
- **Smooth row entrance** animations on table load
- **Toast notifications** (top-right) for all actions
- **Modal confirmation** before delete
- **Loading spinners** on action buttons
- **Live client-side search** — no page reload
- **Responsive** sidebar that collapses on mobile

---

## 📄 License

This project is built for educational/internship purposes.

---

*Built with ❤️ using Flask + Vanilla JS + SQLite*
