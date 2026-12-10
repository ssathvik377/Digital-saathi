# Digital Saathi – Digital Literacy Portal for Senior Citizens

**Digital Saathi** is an accessible, senior-friendly web application built with **Python Flask**, **SQLite**, **Bootstrap 5**, **Chart.js**, **Font Awesome**, and the **Web Speech API** (Text-to-Speech & Speech Recognition).

## Key Accessibility & Senior-First Features

- **Large, Comfortable Typography**: Minimum `18px` body text (`Atkinson Hyperlegible`), with 1-tap switching to `Large (22px)` and `Biggest (26px)` persisted in SQLite.
- **High-Contrast Mode**: Dedicated Black/White/Yellow high-contrast theme for low-vision comfort.
- **Voice Assistance (Web Speech API)**:
  - **Read Page / Step Aloud** with adjustable Slow / Normal speaking pace.
  - **Voice Helper** using Speech Recognition plus 1-tap spoken command chips for browsers without mic support.
- **Guided Step-by-Step Modules**:
  1. Smartphone Basics
  2. WhatsApp & Video Calls
  3. Safe Digital Payments (UPI)
  4. Online Safety & Scam Shield
  5. Everyday Helpful Services
- **Safe Practice Phone Simulator**: Hands-on interactive practice screen inside every lesson (no real money or real settings affected).
- **Scam Message Checker & Helplines**: Check suspicious SMS/WhatsApp texts and view key India helplines (`1930`, `14567`, `112`).
- **Progress Dashboard (Chart.js)**: High-contrast visual charts, plain-text summary tables, and a printable Certificate of Confidence.

## Project Structure

```text
DigitalSaathi/
├── app.py                  # Flask application factory & entry point
├── database.py             # SQLite schema & seeded curriculum/glossary
├── services.py             # Progress analytics, scam checker, voice intent engine
├── requirements.txt        # Python dependencies
├── routes/
│   ├── __init__.py
│   ├── main.py             # HTML page routes
│   └── api.py              # REST API endpoints (/api/*)
├── static/
│   ├── css/style.css       # Senior-first design system & high-contrast theme
│   └── js/
│       ├── accessibility.js
│       ├── lesson.js
│       ├── practice.js
│       └── progress.js
├── templates/              # Accessible Jinja2 HTML5 templates
└── tests/
    └── test_app.py         # Automated Flask + SQLite test suite
```

## How to Run

1. Navigate to `DigitalSaathi` and install dependencies (Flask 3.1.3):
   ```powershell
   cd DigitalSaathi
   pip install -r requirements.txt
   ```
2. Start the server:
   ```powershell
   python app.py
   ```
3. Open `http://127.0.0.1:5000` in Chrome, Edge, or any modern browser.

## Run Tests

```powershell
python -m unittest discover -s tests -v
```
