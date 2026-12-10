"""Database management, schema initialization, and educational seed data for Digital Saathi."""

import json
import os
import sqlite3
from datetime import date, timedelta

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "digital_saathi.db")


def get_db_connection(db_path=None):
    """Create and return a SQLite connection with Row factory enabled."""
    path = db_path or os.environ.get("DIGITAL_SAATHI_DB") or DEFAULT_DB_PATH
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db(db_path=None):
    """Create database tables if they do not exist and seed initial educational content."""
    conn = get_db_connection(db_path)
    try:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS learners (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL DEFAULT 'Friend',
                font_scale TEXT NOT NULL DEFAULT 'normal',
                high_contrast INTEGER NOT NULL DEFAULT 0,
                speech_rate REAL NOT NULL DEFAULT 0.9,
                language TEXT NOT NULL DEFAULT 'en',
                voice_language TEXT NOT NULL DEFAULT 'en',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS modules (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                subtitle TEXT NOT NULL,
                icon TEXT NOT NULL,
                color_theme TEXT NOT NULL,
                sort_order INTEGER NOT NULL
            );

            CREATE TABLE IF NOT EXISTS lessons (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                module_id INTEGER NOT NULL,
                slug TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                summary TEXT NOT NULL,
                duration_minutes INTEGER NOT NULL,
                sort_order INTEGER NOT NULL,
                steps_json TEXT NOT NULL,
                quiz_json TEXT NOT NULL,
                FOREIGN KEY (module_id) REFERENCES modules(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS lesson_progress (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                lesson_id INTEGER NOT NULL,
                completed INTEGER NOT NULL DEFAULT 0,
                last_step INTEGER NOT NULL DEFAULT 0,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (learner_id, lesson_id),
                FOREIGN KEY (learner_id) REFERENCES learners(id) ON DELETE CASCADE,
                FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                lesson_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                percentage INTEGER NOT NULL,
                attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (learner_id) REFERENCES learners(id) ON DELETE CASCADE,
                FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS activity_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                activity_date TEXT NOT NULL,
                points INTEGER NOT NULL DEFAULT 0,
                description TEXT NOT NULL,
                FOREIGN KEY (learner_id) REFERENCES learners(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS glossary (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                term TEXT UNIQUE NOT NULL,
                simple_meaning TEXT NOT NULL,
                real_life_example TEXT NOT NULL,
                icon TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS assessment_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                score INTEGER NOT NULL,
                total INTEGER NOT NULL,
                percentage INTEGER NOT NULL,
                passed INTEGER NOT NULL DEFAULT 0,
                answers_json TEXT NOT NULL DEFAULT '{}',
                attempted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (learner_id) REFERENCES learners(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS certificates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL UNIQUE,
                certificate_id TEXT NOT NULL UNIQUE,
                download_token TEXT NOT NULL UNIQUE,
                student_name TEXT NOT NULL,
                course_name TEXT NOT NULL DEFAULT 'Digital Literacy for Senior Citizens',
                final_score INTEGER NOT NULL,
                issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (learner_id) REFERENCES learners(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS password_resets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id INTEGER NOT NULL,
                token_hash TEXT NOT NULL,
                expires_at TIMESTAMP NOT NULL,
                used INTEGER NOT NULL DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (learner_id) REFERENCES learners(id) ON DELETE CASCADE
            );

            CREATE TABLE IF NOT EXISTS admins (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS lesson_videos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                lesson_id INTEGER NOT NULL,
                language_code TEXT NOT NULL,
                youtube_id TEXT NOT NULL,
                title TEXT NOT NULL,
                channel_name TEXT NOT NULL DEFAULT '',
                has_subtitles INTEGER NOT NULL DEFAULT 1,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE (lesson_id, language_code),
                FOREIGN KEY (lesson_id) REFERENCES lessons(id) ON DELETE CASCADE
            );
            """
        )

        # Ensure existing databases get multilingual & authentication columns safely
        learner_cols = {row["name"] for row in conn.execute("PRAGMA table_info(learners)").fetchall()}
        if "language" not in learner_cols:
            conn.execute("ALTER TABLE learners ADD COLUMN language TEXT NOT NULL DEFAULT 'en'")
        if "voice_language" not in learner_cols:
            conn.execute("ALTER TABLE learners ADD COLUMN voice_language TEXT NOT NULL DEFAULT 'en'")
        if "email" not in learner_cols:
            conn.execute("ALTER TABLE learners ADD COLUMN email TEXT")
        if "mobile" not in learner_cols:
            conn.execute("ALTER TABLE learners ADD COLUMN mobile TEXT")
        if "password_hash" not in learner_cols:
            conn.execute("ALTER TABLE learners ADD COLUMN password_hash TEXT")
        if "is_guest" not in learner_cols:
            conn.execute("ALTER TABLE learners ADD COLUMN is_guest INTEGER NOT NULL DEFAULT 0")

        conn.execute(
            "CREATE UNIQUE INDEX IF NOT EXISTS idx_learners_email ON learners(LOWER(email)) WHERE email IS NOT NULL"
        )

        # Ensure default guest profile exists for introductory exploration
        existing_learner = conn.execute("SELECT id, email, password_hash FROM learners WHERE id = 1").fetchone()
        if not existing_learner:
            conn.execute(
                "INSERT INTO learners (id, name, font_scale, high_contrast, speech_rate, language, voice_language, is_guest) VALUES (1, ?, ?, ?, ?, ?, ?, 1)",
                ("Saathi Learner", "normal", 0, 0.9, "en", "en"),
            )
        elif not existing_learner["email"] and not existing_learner["password_hash"]:
            conn.execute("UPDATE learners SET is_guest = 1 WHERE id = 1")

        # Ensure at least one separate administrator account exists
        admin_count = conn.execute("SELECT COUNT(*) AS cnt FROM admins").fetchone()["cnt"]
        if admin_count == 0:
            from werkzeug.security import generate_password_hash
            admin_email = os.environ.get("DIGITAL_SAATHI_ADMIN_EMAIL", "admin@digitalsaathi.org").strip().lower()
            admin_pass = os.environ.get("DIGITAL_SAATHI_ADMIN_PASS", "Admin@Saathi2026")
            conn.execute(
                "INSERT INTO admins (name, email, password_hash) VALUES (?, ?, ?)",
                ("Portal Administrator", admin_email, generate_password_hash(admin_pass, method="pbkdf2:sha256", salt_length=16)),
            )

        # Seed modules and lessons if empty, and ensure 6th + 5 expanded modules exist
        module_count = conn.execute("SELECT COUNT(*) AS cnt FROM modules").fetchone()["cnt"]
        if module_count == 0:
            _seed_curriculum(conn)
        _ensure_sixth_module(conn)
        _ensure_expanded_modules(conn)
        _ensure_lesson_videos(conn)

        # Seed glossary if empty
        glossary_count = conn.execute("SELECT COUNT(*) AS cnt FROM glossary").fetchone()["cnt"]
        if glossary_count == 0:
            _seed_glossary(conn)

        # Seed gentle sample activity for first-time chart visual if completely empty
        activity_count = conn.execute("SELECT COUNT(*) AS cnt FROM activity_log").fetchone()["cnt"]
        if activity_count == 0:
            today = date.today()
            conn.execute(
                "INSERT INTO activity_log (learner_id, activity_date, points, description) VALUES (?, ?, ?, ?)",
                (1, (today - timedelta(days=2)).isoformat(), 10, "Joined Digital Saathi"),
            )

        conn.commit()
    finally:
        conn.close()


def _seed_curriculum(conn):
    """Populate 5 beginner-friendly modules and structured step-by-step lessons."""
    modules_data = [
        (
            "smartphone-basics",
            "Smartphone Basics",
            "Learn how to touch, zoom, adjust volume, connect to Wi-Fi, and make text easy to read.",
            "fa-solid fa-mobile-screen-button",
            "navy",
            1,
        ),
        (
            "whatsapp-calling",
            "WhatsApp & Video Calls",
            "Send messages, record voice notes, share family photos, and make clear video calls.",
            "fa-brands fa-whatsapp",
            "green",
            2,
        ),
        (
            "upi-payments",
            "Safe Digital Payments (UPI)",
            "Understand QR codes, check your balance safely, and learn the golden rules of UPI PIN.",
            "fa-solid fa-indian-rupee-sign",
            "teal",
            3,
        ),
        (
            "online-safety",
            "Online Safety & Scam Shield",
            "Spot fake messages, protect your OTP, block strangers, and stay safe from phone scams.",
            "fa-solid fa-shield-halved",
            "crimson",
            4,
        ),
        (
            "essential-services",
            "Everyday Helpful Services",
            "Use Google Maps for directions, check train status, and store documents safely.",
            "fa-solid fa-compass",
            "amber",
            5,
        ),
    ]

    module_ids = {}
    for slug, title, subtitle, icon, color_theme, sort_order in modules_data:
        cur = conn.execute(
            "INSERT INTO modules (slug, title, subtitle, icon, color_theme, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
            (slug, title, subtitle, icon, color_theme, sort_order),
        )
        module_ids[slug] = cur.lastrowid

    lessons_data = [
        # Module 1: Smartphone Basics
        {
            "module_slug": "smartphone-basics",
            "slug": "touch-and-buttons",
            "title": "Understanding Touch, Volume & Screen Brightness",
            "summary": "Master gentle tapping, scrolling, and the side buttons on any smartphone.",
            "duration_minutes": 4,
            "sort_order": 1,
            "steps": [
                {
                    "title": "Gentle Tap vs. Long Press",
                    "body": "A smartphone screen responds to the warmth of your fingertip. You do not need to press hard. A quick, light tap opens an app or button. Holding your finger down for 2 seconds (Long Press) shows extra options.",
                    "tip": "Keep your finger flat and dry when tapping. Pressing too hard does not make it faster.",
                    "simulator_type": "phone_controls",
                    "simulator_prompt": "Try the practice phone on the right: tap the Volume Up button or Brightness slider to see how easy it is!",
                },
                {
                    "title": "Scrolling Up and Down",
                    "body": "To read further down a page, place your finger near the bottom of the screen and gently slide it upward, just like pushing a piece of paper up on a table. To go back up, slide your finger downward.",
                    "tip": "Move slowly so your eyes can follow the text comfortably.",
                    "simulator_type": "phone_controls",
                    "simulator_prompt": "Use the practice phone controls to adjust Text Size so reading feels effortless.",
                },
                {
                    "title": "Side Buttons Explained",
                    "body": "Look at the edge of your phone. The longer button controls Volume (top half makes sound louder, bottom half makes it quieter). The shorter button locks or wakes up your screen.",
                    "tip": "If your screen goes black during a pause, press the short Power button once to wake it up.",
                    "simulator_type": "phone_controls",
                    "simulator_prompt": "Practice toggling Wi-Fi and adjusting Brightness on the sample phone.",
                },
            ],
            "quiz": [
                {
                    "id": "q1",
                    "question": "How should you tap an app icon on a smartphone?",
                    "options": [
                        "Press as hard as possible with your fingernail",
                        "Give a light, gentle tap with the pad of your fingertip",
                        "Tap five times very fast",
                    ],
                    "correct_index": 1,
                    "explanation": "Touchscreens sense light contact from your fingertip pad. A gentle single tap works best!",
                },
                {
                    "id": "q2",
                    "question": "What happens if your screen goes dark while you are resting?",
                    "options": [
                        "The phone is broken permanently",
                        "It went to sleep to save battery; press the side Power button once to wake it",
                        "All your photos were deleted",
                    ],
                    "correct_index": 1,
                    "explanation": "Phones dim and sleep automatically to save battery. One short press on the Power button wakes it right up.",
                },
            ],
        },
        {
            "module_slug": "smartphone-basics",
            "slug": "wifi-and-large-text",
            "title": "Connecting to Home Wi-Fi & Making Text Bigger",
            "summary": "Connect safely to Wi-Fi at home and make every word on your phone comfortable to read.",
            "duration_minutes": 5,
            "sort_order": 2,
            "steps": [
                {
                    "title": "What is Wi-Fi?",
                    "body": "Wi-Fi is wireless internet inside your home or a relative's house. Using home Wi-Fi saves your mobile data pack and makes video calls clearer.",
                    "tip": "Look for the fan-shaped Wi-Fi symbol in your Quick Settings when you swipe down from the top of the screen.",
                    "simulator_type": "phone_controls",
                    "simulator_prompt": "Tap the Wi-Fi button on the practice phone to turn it ON and connect.",
                },
                {
                    "title": "Entering a Wi-Fi Password Safely",
                    "body": "When you tap your home Wi-Fi name for the first time, it asks for a password. Ask a trusted family member for the router password. You only need to type it once—the phone remembers it next time!",
                    "tip": "Tap the little 'Eye' icon next to the password box so you can clearly see the letters you are typing.",
                    "simulator_type": "phone_controls",
                    "simulator_prompt": "Check that Wi-Fi shows 'Connected' in green on the practice screen.",
                },
                {
                    "title": "Making Phone Text Bigger",
                    "body": "You never have to squint! Open Settings (the gear icon), tap 'Display', and choose 'Font Size'. Slide it to Large or Extra Large so messages and buttons are easy to read.",
                    "tip": "You can also change text size right here in Digital Saathi using the A+ button at the top!",
                    "simulator_type": "phone_controls",
                    "simulator_prompt": "Try the Font Size slider inside the practice phone screen.",
                },
            ],
            "quiz": [
                {
                    "id": "q1",
                    "question": "Which icon represents Settings on almost every smartphone?",
                    "options": [
                        "A gear or cogwheel icon",
                        "A shopping cart icon",
                        "A trash can icon",
                    ],
                    "correct_index": 0,
                    "explanation": "The gear/cogwheel icon always opens Settings, where you can enlarge text and check Wi-Fi.",
                },
                {
                    "id": "q2",
                    "question": "Do you need to enter your home Wi-Fi password every single day?",
                    "options": [
                        "Yes, every hour",
                        "No, your phone remembers it after the first time",
                        "Yes, every time you unlock the screen",
                    ],
                    "correct_index": 1,
                    "explanation": "Once connected, your phone remembers your trusted home Wi-Fi automatically.",
                },
            ],
        },
        # Module 2: WhatsApp & Calling
        {
            "module_slug": "whatsapp-calling",
            "slug": "whatsapp-calls-and-voice",
            "title": "Making Voice & Video Calls on WhatsApp",
            "summary": "See your children and grandchildren face-to-face on video calls and send easy voice messages.",
            "duration_minutes": 5,
            "sort_order": 1,
            "steps": [
                {
                    "title": "Opening a Family Chat",
                    "body": "Tap the green WhatsApp icon. You will see a list of people you talked to recently. Tap a family member's name to open their chat screen.",
                    "tip": "If you do not see someone, tap the green message button at the bottom-right to search your saved contacts.",
                    "simulator_type": "whatsapp_sim",
                    "simulator_prompt": "Try the WhatsApp Practice Phone: tap a quick reply or start a pretend video call!",
                },
                {
                    "title": "Phone Icon vs. Video Camera Icon",
                    "body": "At the top-right of the chat screen, there are two buttons. The Video Camera icon starts a face-to-face Video Call. The Telephone icon starts a regular Voice Call without video.",
                    "tip": "Hold the phone slightly away from your face during a video call so your loved ones can see your whole smile.",
                    "simulator_type": "whatsapp_sim",
                    "simulator_prompt": "Tap the Video Call button on the practice phone to see what a call screen looks like.",
                },
                {
                    "title": "Sending a Voice Message Instead of Typing",
                    "body": "If typing small letters feels tiring, use the Microphone button at the bottom-right! Press and hold the microphone, speak clearly ('Hello, I reached home safely'), and lift your finger to send.",
                    "tip": "If you make a mistake while holding, slide your finger to the left toward 'Cancel' before lifting.",
                    "simulator_type": "whatsapp_sim",
                    "simulator_prompt": "Click 'Send Voice Note' on the practice phone to test sending a friendly voice clip.",
                },
            ],
            "quiz": [
                {
                    "id": "q1",
                    "question": "What is the easiest way to send a message without typing on the small keyboard?",
                    "options": [
                        "Turn off the phone",
                        "Hold the Microphone button to record a voice message",
                        "Delete the app",
                    ],
                    "correct_index": 1,
                    "explanation": "Holding the Microphone icon lets you speak naturally instead of typing.",
                },
                {
                    "id": "q2",
                    "question": "Which icon at the top of a WhatsApp chat starts a face-to-face Video Call?",
                    "options": [
                        "The Video Camera icon",
                        "The Paperclip icon",
                        "The Magnifying Glass icon",
                    ],
                    "correct_index": 0,
                    "explanation": "The Video Camera icon starts a video call; the Phone handset icon starts an audio-only call.",
                },
            ],
        },
        {
            "module_slug": "whatsapp-calling",
            "slug": "sharing-photos-and-blocking",
            "title": "Sharing Photos & Handling Unknown Messages",
            "summary": "Send photos to family safely and ignore or block messages from strangers.",
            "duration_minutes": 4,
            "sort_order": 2,
            "steps": [
                {
                    "title": "Sending a Photo Safely",
                    "body": "Inside your family chat, tap the Camera or Paperclip icon near the bottom box. Select 'Gallery', tap the photo you want to share, and tap the green Send arrow.",
                    "tip": "Always double-check the person's name at the top before tapping Send so photos go to the right person.",
                    "simulator_type": "whatsapp_sim",
                    "simulator_prompt": "Use the 'Send Greeting' button in the practice chat to see your message appear.",
                },
                {
                    "title": "Forwarding Carefully (Avoid Rumors)",
                    "body": "If a message says 'Forwarded many times' or asks you to send it to 10 people for good luck or free gifts, DO NOT forward it. Many viral forwards contain false health advice or scam links.",
                    "tip": "When unsure about a health or bank message, ask your family or check with a trusted source first.",
                    "simulator_type": "whatsapp_sim",
                    "simulator_prompt": "Practice spotting safe vs suspicious messages in our Scam Shield tool too.",
                },
                {
                    "title": "Blocking Unknown Numbers",
                    "body": "If a stranger keeps messaging or calling you on WhatsApp, tap their number at the top of the chat, scroll down, and tap 'Block'. They will no longer be able to call or message you.",
                    "tip": "Blocking someone is completely private and keeps your phone peaceful.",
                    "simulator_type": "whatsapp_sim",
                    "simulator_prompt": "Review the chat header in the simulator to see where contact options live.",
                },
            ],
            "quiz": [
                {
                    "id": "q1",
                    "question": "A stranger sends a WhatsApp message offering a free prize if you click a link. What should you do?",
                    "options": [
                        "Click the link immediately",
                        "Forward it to all family groups",
                        "Do not click the link; delete or block the unknown number",
                    ],
                    "correct_index": 2,
                    "explanation": "Never click links from strangers offering free prizes. Blocking the sender keeps you safe.",
                },
            ],
        },
        # Module 3: UPI & Digital Payments
        {
            "module_slug": "upi-payments",
            "slug": "upi-golden-rules",
            "title": "Understanding UPI & The Golden PIN Rules",
            "summary": "Learn how UPI works in simple terms and the #1 rule that protects your bank money.",
            "duration_minutes": 5,
            "sort_order": 1,
            "steps": [
                {
                    "title": "What is UPI?",
                    "body": "UPI (Unified Payments Interface) lets you pay shops, utility bills, or family directly from your bank account using apps like BHIM, Google Pay, or PhonePe—without carrying cash.",
                    "tip": "Think of UPI like writing a quick digital cheque that only you can sign with your secret PIN.",
                    "simulator_type": "upi_sim",
                    "simulator_prompt": "Try our safe Practice UPI Screen on the right—no real money is ever used here!",
                },
                {
                    "title": "Golden Rule: PIN is ONLY for Sending Money",
                    "body": "Remember this forever: You NEVER need to enter your UPI PIN to RECEIVE money! If someone says 'Enter your PIN to get a refund or prize', it is 100% a scam trying to take money out of your account.",
                    "tip": "Receiving money happens automatically. Entering your PIN ALWAYS takes money OUT.",
                    "simulator_type": "upi_sim",
                    "simulator_prompt": "Test the 'Receive vs Pay' safety check inside the practice UPI trainer.",
                },
                {
                    "title": "Checking Amount & Shop Name Before Paying",
                    "body": "When scanning a shopkeeper's QR code, always check TWO things before entering your PIN: 1) Does the shop name on screen match the real shop? 2) Is the Rupee amount correct (e.g., ₹150, not ₹1500)?",
                    "tip": "Take your time. Never rush just because someone behind you is waiting.",
                    "simulator_type": "upi_sim",
                    "simulator_prompt": "Try verifying the shop name and amount in the practice QR payment box.",
                },
            ],
            "quiz": [
                {
                    "id": "q1",
                    "question": "Someone calls saying they sent you ₹2,000 by mistake and asks you to enter your UPI PIN to receive/accept it. Is this safe?",
                    "options": [
                        "Yes, enter the PIN quickly",
                        "NO! You NEVER enter a UPI PIN to receive money",
                        "Share your PIN over the phone with them",
                    ],
                    "correct_index": 1,
                    "explanation": "Entering your UPI PIN always SENDS money out. You never enter a PIN to receive money.",
                },
                {
                    "id": "q2",
                    "question": "Before typing your UPI PIN at a grocery shop, what should you check?",
                    "options": [
                        "Only the time of day",
                        "The shopkeeper's name on screen and the exact Rupee amount",
                        "Nothing, just type fast",
                    ],
                    "correct_index": 1,
                    "explanation": "Always verify both the receiver's name and the exact Rupee amount before entering your PIN.",
                },
            ],
        },
        # Module 4: Online Safety & Scam Shield
        {
            "module_slug": "online-safety",
            "slug": "otp-and-scam-calls",
            "title": "Protecting Your OTP & Spotting Fake Calls",
            "summary": "Recognize common bank, KYC, and parcel scams before they can trick you.",
            "duration_minutes": 6,
            "sort_order": 1,
            "steps": [
                {
                    "title": "What is an OTP (One-Time Password)?",
                    "body": "An OTP is a temporary 4-digit or 6-digit secret number sent to your phone by SMS. It works like a one-time house key for your bank or government account. NEVER read an OTP aloud to anyone on the phone.",
                    "tip": "Real bank employees, police, and electricity boards NEVER ask for your OTP over the phone.",
                    "simulator_type": "scam_sim",
                    "simulator_prompt": "Try testing sample suspicious messages in the Scam Detector on the right!",
                },
                {
                    "title": "Beware of Urgency & Fear",
                    "body": "Scammers try to scare you with urgent messages like: 'Your bank account will be blocked in 2 hours!', 'Your electricity will be cut tonight!', or 'Update KYC right now!'. Pause, take a deep breath, and do not click the link.",
                    "tip": "If you are worried about your bank or electricity bill, call the official number printed on your passbook or paper bill—never the number inside an SMS.",
                    "simulator_type": "scam_sim",
                    "simulator_prompt": "Click one of the sample SMS cards to see why it is safe or dangerous.",
                },
                {
                    "title": "Never Install 'Screen Sharing' Apps for Strangers",
                    "body": "If a caller asks you to download an app like AnyDesk, TeamViewer, or QuickSupport to 'fix' a problem or 'verify' your pension, hang up immediately. Those apps let strangers see and control your phone!",
                    "tip": "Only let trusted family members help you with phone settings in person.",
                    "simulator_type": "scam_sim",
                    "simulator_prompt": "Remember: Cyber Crime Helpline in India is 1930 if someone ever tricks you.",
                },
            ],
            "quiz": [
                {
                    "id": "q1",
                    "question": "A caller says 'I am calling from your bank. Tell me the 6-digit OTP on your phone or your card will stop working.' What should you do?",
                    "options": [
                        "Read the OTP politely",
                        "Hang up immediately and never share the OTP",
                        "Send a screenshot of the SMS",
                    ],
                    "correct_index": 1,
                    "explanation": "Banks NEVER ask for your OTP. Hanging up immediately protects your savings.",
                },
                {
                    "id": "q2",
                    "question": "If you receive an SMS saying your electricity will be cut tonight unless you click a link, what is the safest action?",
                    "options": [
                        "Click the link and pay immediately",
                        "Ignore the link and check your bill on your official electricity office number or paper bill",
                        "Share your debit card number on the link",
                    ],
                    "correct_index": 1,
                    "explanation": "Fake urgency SMS links are a very common scam. Always verify through official paper bills or offices.",
                },
            ],
        },
        # Module 5: Essential Services
        {
            "module_slug": "essential-services",
            "slug": "maps-and-documents",
            "title": "Using Google Maps & Keeping Documents Handy",
            "summary": "Find nearby clinics or pharmacies with Maps and understand DigiLocker safely.",
            "duration_minutes": 4,
            "sort_order": 1,
            "steps": [
                {
                    "title": "Finding Nearby Places with Google Maps",
                    "body": "Open the colorful pin icon (Google Maps). Tap the microphone inside the search box and say 'Pharmacy near me' or 'Hospital near me'. Maps will show nearby places, distance, and whether they are open now.",
                    "tip": "You can tap 'Directions' and then 'Start' to hear spoken turn-by-turn walking or driving directions.",
                    "simulator_type": "services_sim",
                    "simulator_prompt": "Try tapping a quick service search on the practice screen!",
                },
                {
                    "title": "Saving Important Numbers & Health Info",
                    "body": "Save your doctor's clinic, nearest pharmacy, and two family emergency contacts with clear names like 'Dr. Sharma Clinic' or 'Son - Emergency'. Adding 'ICE' (In Case of Emergency) helps others assist you quickly.",
                    "tip": "Practice calling a saved contact once so you feel confident finding their name.",
                    "simulator_type": "services_sim",
                    "simulator_prompt": "Test looking up an emergency helpline or medical search in the practice card.",
                },
                {
                    "title": "Official Government Portals & DigiLocker",
                    "body": "Official government websites in India usually end in '.gov.in' or '.nic.in'. DigiLocker is an official app where you can safely keep digital copies of your Aadhaar, PAN, or driving license without carrying paper folders everywhere.",
                    "tip": "Ask a family member to help set up DigiLocker once, and never share your DigiLocker PIN.",
                    "simulator_type": "services_sim",
                    "simulator_prompt": "Look for '.gov.in' at the end of web addresses to confirm a government site is genuine.",
                },
            ],
            "quiz": [
                {
                    "id": "q1",
                    "question": "How can you check if an Indian government website is genuine?",
                    "options": [
                        "It has lots of flashing prize banners",
                        "Its web address usually ends with .gov.in or .nic.in",
                        "It asks for your ATM PIN on WhatsApp",
                    ],
                    "correct_index": 1,
                    "explanation": "Official Indian government portals use .gov.in or .nic.in domains.",
                },
            ],
        },
    ]

    for item in lessons_data:
        conn.execute(
            """
            INSERT INTO lessons (module_id, slug, title, summary, duration_minutes, sort_order, steps_json, quiz_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                module_ids[item["module_slug"]],
                item["slug"],
                item["title"],
                item["summary"],
                item["duration_minutes"],
                item["sort_order"],
                json.dumps(item["steps"]),
                json.dumps(item["quiz"]),
            ),
        )


def _seed_glossary(conn):
    """Populate plain-language explanations of common tech words."""
    terms = [
        (
            "OTP (One-Time Password)",
            "A temporary 4 or 6 digit secret code sent to your phone by SMS to prove it is really you.",
            "Like a one-time locker key. Never tell your OTP to anyone on a phone call.",
            "fa-solid fa-key",
        ),
        (
            "Wi-Fi",
            "Wireless internet connection inside a home, clinic, or office that connects your phone without cables.",
            "Using home Wi-Fi lets you make clear video calls without using up your mobile SIM data.",
            "fa-solid fa-wifi",
        ),
        (
            "QR Code",
            "A square black-and-white patterned box that your phone camera scans to open a payment or website.",
            "At a vegetable shop, scanning the shop's QR code fills in the shop name automatically.",
            "fa-solid fa-qrcode",
        ),
        (
            "UPI PIN",
            "A secret 4 or 6 digit number you choose to approve sending money from your bank account.",
            "You ONLY enter your UPI PIN when paying money out—never to receive money.",
            "fa-solid fa-lock",
        ),
        (
            "App (Application)",
            "A helpful tool installed on your phone, shown as a small picture button on your home screen.",
            "WhatsApp, Camera, Calculator, and Google Maps are all apps.",
            "fa-solid fa-border-all",
        ),
        (
            "Link (Web Link)",
            "Blue or underlined text that takes you to a website when you tap it.",
            "Only tap links sent by people you know and trust, never from unknown prize messages.",
            "fa-solid fa-link",
        ),
    ]
    for term, meaning, example, icon in terms:
        conn.execute(
            "INSERT INTO glossary (term, simple_meaning, real_life_example, icon) VALUES (?, ?, ?, ?)",
            (term, meaning, example, icon),
        )


def _ensure_sixth_module(conn):
    """Idempotently add the 6th learning category (Internet Search & Email) without altering existing modules."""
    mod = conn.execute("SELECT id FROM modules WHERE slug = 'internet-communication'").fetchone()
    if not mod:
        cur = conn.execute(
            "INSERT INTO modules (slug, title, subtitle, icon, color_theme, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
            (
                "internet-communication",
                "Internet Search & Email Basics",
                "Search safely with Google Voice, read emails carefully, and avoid suspicious attachments.",
                "fa-solid fa-envelope-open-text",
                "navy",
                6,
            ),
        )
        mod_id = cur.lastrowid
    else:
        mod_id = mod["id"]

    # Ensure clean 1-6 category display order matching redesigned homepage
    order_map = {
        "smartphone-basics": 1,
        "whatsapp-calling": 2,
        "internet-communication": 3,
        "upi-payments": 4,
        "online-safety": 5,
        "essential-services": 6,
    }
    for slug, order in order_map.items():
        conn.execute("UPDATE modules SET sort_order = ? WHERE slug = ?", (order, slug))

    lesson = conn.execute("SELECT id FROM lessons WHERE slug = 'search-and-email'").fetchone()
    if not lesson:
        steps = [
            {
                "title": "Searching Safely with Your Voice",
                "body": "You do not need to type long questions in Google! Tap the colorful microphone icon inside the Google search bar and ask naturally, like 'Weather today' or 'Nearest railway station'.",
                "tip": "Look for websites you recognize at the top, and skip links marked 'Sponsored' when looking for official services.",
                "simulator_type": "services_sim",
                "simulator_prompt": "Use the practice phone on the right to try safe everyday searches!",
            },
            {
                "title": "Understanding Your Email Inbox",
                "body": "Email works like digital postal mail. Your Inbox holds messages from banks, doctors, or airlines. Each email shows who sent it and a short Subject line telling you what it is about.",
                "tip": "Always check the sender's real email address—not just the display name—before trusting an email.",
                "simulator_type": "scam_sim",
                "simulator_prompt": "Practice spotting safe notifications vs suspicious messages.",
            },
            {
                "title": "Never Open Unknown Attachments",
                "body": "If an unexpected email says 'Your prize receipt is attached' or asks you to download a file from a stranger, do not open it. Delete the email or ask a trusted family member.",
                "tip": "Official banks never ask for your password or OTP by email.",
                "simulator_type": "scam_sim",
                "simulator_prompt": "Test checking messages calmly before clicking anything.",
            },
        ]
        quiz = [
            {
                "id": "q1",
                "question": "How can you search on Google without typing small letters?",
                "options": [
                    "Tap the microphone icon in the search bar and speak your question",
                    "Turn off Wi-Fi",
                    "Share your bank password",
                ],
                "correct_index": 0,
                "explanation": "Tapping the microphone icon lets you speak your search naturally in your own language.",
            },
            {
                "id": "q2",
                "question": "What should you do if an unknown sender emails an unexpected file attachment promising a prize?",
                "options": [
                    "Download and open it immediately",
                    "Do not open it; delete the email safely",
                    "Reply with your ATM PIN",
                ],
                "correct_index": 1,
                "explanation": "Unknown attachments can harm your device or steal details. Deleting them keeps you safe.",
            },
        ]
        conn.execute(
            """
            INSERT INTO lessons (module_id, slug, title, summary, duration_minutes, sort_order, steps_json, quiz_json)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                mod_id,
                "search-and-email",
                "Using Google Search & Safe Email Basics",
                "Ask Google questions by voice and read emails safely without opening risky attachments.",
                4,
                1,
                json.dumps(steps),
                json.dumps(quiz),
            ),
        )


def _ensure_expanded_modules(conn):
    """Idempotently add the 5 new courses (7-11) and their 10 beginner-friendly lessons without touching existing courses."""
    expanded_courses = [
        {
            "slug": "digital-health-services",
            "title": "Digital Health Services",
            "subtitle": "Book doctor appointments online, view prescriptions safely, and join tele-consultations.",
            "icon": "fa-solid fa-heart-pulse",
            "color_theme": "crimson",
            "sort_order": 7,
            "lessons": [
                {
                    "slug": "online-doctor-booking",
                    "title": "Booking Doctor Appointments & Video Consults",
                    "summary": "Schedule a clinic visit or phone video checkup from home without waiting in long lines.",
                    "duration_minutes": 5,
                    "sort_order": 1,
                    "steps": [
                        {
                            "title": "Choosing Verified Hospital or Clinic Portals",
                            "body": "Always use your trusted hospital's official app or an official portal such as eSanjeevani (.gov.in). Avoid booking from random pop-up ads or forwarded WhatsApp links.",
                            "tip": "Save your regular family clinic's phone number and official portal so you only open the real page.",
                            "simulator_type": "health_sim",
                            "simulator_prompt": "Use the practice phone to check a verified doctor appointment slot.",
                        },
                        {
                            "title": "Picking a Comfortable Date and Time Slot",
                            "body": "Select your doctor's department (like General Medicine or Eye Care), tap an open morning slot such as 10:30 AM, and enter your registered mobile number to receive a booking SMS.",
                            "tip": "Read your confirmation SMS aloud with Voice Assist so you do not miss the clinic room or time.",
                            "simulator_type": "health_sim",
                            "simulator_prompt": "Tap 'Book 10:30 AM Consult' on the practice screen to try a safe booking.",
                        },
                        {
                            "title": "Preparing for a Calm Video Consultation",
                            "body": "Sit in a well-lit room 5 minutes before your call, keep your latest medicine strips nearby, and wait for the clinic's official call or video link inside the health app.",
                            "tip": "Never share bank OTPs or ATM PINs for a doctor appointment—consultation fees show clearly upfront.",
                            "simulator_type": "health_sim",
                            "simulator_prompt": "Verify the hospital badge on the practice phone screen.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "Which website should you trust to book a tele-consultation safely?",
                            "options": [
                                "An unknown forwarded prize link",
                                "Your regular hospital's official app or eSanjeevani (.gov.in)",
                                "Any caller asking for your ATM PIN",
                            ],
                            "correct_index": 1,
                            "explanation": "Official hospital portals and government health sites like .gov.in keep your health details safe.",
                        },
                        {
                            "id": "q2",
                            "question": "What should you keep handy beside you before a doctor video call?",
                            "options": [
                                "Your current medicine strips and past reports",
                                "Your bank debit card CVV",
                                "Nothing at all",
                            ],
                            "correct_index": 0,
                            "explanation": "Having your medicine strips and past reports nearby helps your doctor review everything clearly.",
                        },
                    ],
                },
                {
                    "slug": "digital-health-records",
                    "title": "Saving Prescriptions & Lab Reports Safely",
                    "summary": "Keep ABHA health records, lab PDFs, and daily medicine reminders organized in one place.",
                    "duration_minutes": 4,
                    "sort_order": 2,
                    "steps": [
                        {
                            "title": "Downloading Official Lab Reports as PDF",
                            "body": "When a pathology lab texts you a report notification, open the official lab portal, enter your patient ID or birth year, and tap Download PDF to save a crisp copy on your phone.",
                            "tip": "Tap the zoom (+ / pinch) gesture on any PDF to make test numbers large and easy to read.",
                            "simulator_type": "health_sim",
                            "simulator_prompt": "Try downloading the sample Health Report PDF on the practice phone.",
                        },
                        {
                            "title": "Taking a Clear Photo of Paper Prescriptions",
                            "body": "Hold your camera steady over a handwritten prescription in bright daylight so all medicine names and timings are clear. Put it inside a 'Health' album so you can find it fast.",
                            "tip": "A clear photo means you can still show your doctor every medicine even if you forget the paper folder.",
                            "simulator_type": "health_sim",
                            "simulator_prompt": "Practice checking your digital prescription summary.",
                        },
                        {
                            "title": "Understanding ABHA & Privacy Safety",
                            "body": "India's ABHA Health ID lets authorized hospitals view your medical history only after you approve with a consent code. Always verify which doctor is requesting your records before saying yes.",
                            "tip": "Keep your emergency allergy and blood group details noted inside your Health profile.",
                            "simulator_type": "health_sim",
                            "simulator_prompt": "Test verifying official health records safely.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "Why is saving a clear photo or PDF of your prescription helpful?",
                            "options": [
                                "It helps you show medicines to your doctor anytime even without the paper sheet",
                                "It automatically drains the battery",
                                "It shares your bank balance publicly",
                            ],
                            "correct_index": 0,
                            "explanation": "Keeping a digital copy in a Health folder ensures you always have your prescription during visits.",
                        },
                    ],
                },
            ],
        },
        {
            "slug": "online-shopping-delivery",
            "title": "Online Shopping & Delivery",
            "subtitle": "Order groceries, medicines, and essentials from trusted apps with Cash on Delivery safety.",
            "icon": "fa-solid fa-bag-shopping",
            "color_theme": "amber",
            "sort_order": 8,
            "lessons": [
                {
                    "slug": "safe-online-ordering",
                    "title": "Ordering Essentials & Checking Seller Ratings",
                    "summary": "Pick trusted products, compare customer reviews, and avoid fake deep-discount scam sites.",
                    "duration_minutes": 5,
                    "sort_order": 1,
                    "steps": [
                        {
                            "title": "Using Official Stores & Checking Seller Reviews",
                            "body": "Shop only inside well-known, official shopping or pharmacy apps downloaded from Play Store or App Store. Look for products with 4+ stars and verified buyer photos.",
                            "tip": "If an unknown website offers a ₹50,000 phone for ₹999, close the page immediately—that is always a trap.",
                            "simulator_type": "shopping_sim",
                            "simulator_prompt": "Compare a trusted 4.8-star item vs an unsafe ad on the practice phone.",
                        },
                        {
                            "title": "Checking Delivery Address & Pack Quantity",
                            "body": "Before tapping Checkout, read the item count (e.g., 1 kg Rice or 1 Bottle), expiry date note if shown, and verify your flat number and landmark carefully.",
                            "tip": "Checking quantity and total price before ordering prevents ordering 10 packs by mistake.",
                            "simulator_type": "shopping_sim",
                            "simulator_prompt": "Review the safe cart summary inside the practice phone.",
                        },
                        {
                            "title": "Choosing Cash on Delivery When Starting Out",
                            "body": "As a beginner, selecting Cash on Delivery (COD) lets you inspect the sealed parcel at your door before handing over cash or scanning the delivery person's official QR code.",
                            "tip": "Never click links claiming your parcel is stuck unless they come from the official app you ordered from.",
                            "simulator_type": "shopping_sim",
                            "simulator_prompt": "Practice selecting Cash on Delivery on the trainer phone.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "If an unknown link advertises a brand-new refrigerator for 90% off (₹1,500), what should you do?",
                            "options": [
                                "Enter your debit card details quickly",
                                "Close the link—unbelievable discounts from unknown websites are scams",
                                "Send ₹500 booking money via UPI",
                            ],
                            "correct_index": 1,
                            "explanation": "Scammers lure shoppers with fake 90% discounts. Stick to official, trusted apps.",
                        },
                        {
                            "id": "q2",
                            "question": "Which payment option is safest when practicing your very first online order?",
                            "options": [
                                "Sending cash to an unknown personal number",
                                "Cash on Delivery (COD) at your doorstep",
                                "Sharing your ATM PIN on chat",
                            ],
                            "correct_index": 1,
                            "explanation": "Cash on Delivery lets you receive the parcel first and pay safely at your door.",
                        },
                    ],
                },
                {
                    "slug": "tracking-and-returns",
                    "title": "Tracking Orders, OTP Delivery & Easy Returns",
                    "summary": "Check live parcel status inside your app and know when to share a Delivery OTP.",
                    "duration_minutes": 4,
                    "sort_order": 2,
                    "steps": [
                        {
                            "title": "Checking 'My Orders' Inside the Official App",
                            "body": "Open the shopping app and tap 'My Orders'. You will see clear steps such as Ordered -> Packed -> Out for Delivery, along with today's arrival window.",
                            "tip": "Ignore random SMS links about 'customs fees' or 'address update ₹5 payment'—always check inside the app instead.",
                            "simulator_type": "shopping_sim",
                            "simulator_prompt": "Tap 'Select COD' or 'Trusted Store' on the shopping trainer.",
                        },
                        {
                            "title": "Delivery OTP vs Bank OTP",
                            "body": "Some trusted apps send a parcel Delivery Code when the rider reaches your gate. Share that code ONLY after the delivery agent stands in front of you with your box—never read Bank OTPs.",
                            "tip": "Always inspect the package label for your name before giving any delivery confirmation code.",
                            "simulator_type": "shopping_sim",
                            "simulator_prompt": "Review safe parcel verification rules.",
                        },
                        {
                            "title": "Requesting a Return or Refund Smoothly",
                            "body": "If an item arrives damaged or the wrong size, open 'My Orders', choose the item, tap 'Return / Replace', pick a pickup day, and let the agent collect it cleanly.",
                            "tip": "Take two clear photos of the damaged item right when opening it so returns are approved smoothly.",
                            "simulator_type": "shopping_sim",
                            "simulator_prompt": "Practice confirming safe delivery & return habits.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "When an SMS says your parcel needs a ₹5 fee paid via an unknown link, where should you check first?",
                            "options": [
                                "Click the SMS link right away",
                                "Open 'My Orders' directly inside your official shopping app",
                                "Call the unknown number and share your card details",
                            ],
                            "correct_index": 1,
                            "explanation": "Checking 'My Orders' inside the official app reveals the true status without risking fake payment links.",
                        },
                    ],
                },
            ],
        },
        {
            "slug": "maps-navigation",
            "title": "Maps & Navigation",
            "subtitle": "Search nearby clinics, hear spoken turn-by-turn routes, and share live location with family.",
            "icon": "fa-solid fa-map-location-dot",
            "color_theme": "teal",
            "sort_order": 9,
            "lessons": [
                {
                    "slug": "spoken-maps-directions",
                    "title": "Finding Places & Hearing Spoken Directions",
                    "summary": "Use Google Maps voice search and large Start button for stress-free navigation.",
                    "duration_minutes": 4,
                    "sort_order": 1,
                    "steps": [
                        {
                            "title": "Searching by Voice Instead of Typing",
                            "body": "Open the colorful pin app (Google Maps). Tap the microphone button at the top search box and say 'Nearest Pharmacy', 'SBI Bank near me', or your destination's full name.",
                            "tip": "You can check distance, closing time, and star ratings right below each place before stepping out.",
                            "simulator_type": "maps_sim",
                            "simulator_prompt": "Tap 'Nearest Pharmacy' on the Maps practice phone to view a route.",
                        },
                        {
                            "title": "Choosing Walk, Auto/Car, or Bus Route",
                            "body": "After tapping Directions, pick the Car, Walking person, or Train/Bus icon at the top. Maps calculates the fastest route and shows how many minutes it will take.",
                            "tip": "Walking mode guides you gently along footpaths and safe crossings.",
                            "simulator_type": "maps_sim",
                            "simulator_prompt": "Tap 'Start Voice Guidance' on the Maps trainer.",
                        },
                        {
                            "title": "Turning On Spoken Turn-by-Turn Guidance",
                            "body": "Tap the big blue 'Start' button and keep your phone volume up. A calm voice will say 'Turn right in 200 meters' so you do not have to stare down at your screen.",
                            "tip": "Make sure GPS / Location is switched ON in your quick settings panel for accurate dots.",
                            "simulator_type": "maps_sim",
                            "simulator_prompt": "Practice toggling voice directions on the phone simulator.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "How does Google Maps guide you without needing to read small street names while walking or riding?",
                            "options": [
                                "By tapping 'Start' for spoken turn-by-turn voice instructions",
                                "By turning off phone sound completely",
                                "By switching on Airplane Mode",
                            ],
                            "correct_index": 0,
                            "explanation": "Spoken turn-by-turn guidance announces turns aloud clearly ahead of time.",
                        },
                        {
                            "id": "q2",
                            "question": "Which phone setting must be turned ON so Maps knows your current position?",
                            "options": [
                                "Alarm Clock",
                                "Location (GPS)",
                                "Flashlight",
                            ],
                            "correct_index": 1,
                            "explanation": "Location (GPS) lets Maps place the blue dot accurately on your street.",
                        },
                    ],
                },
                {
                    "slug": "live-location-sharing",
                    "title": "Sharing Live Location & Saving 'Home'",
                    "summary": "Save your Home address once and let trusted family see when you arrive safely.",
                    "duration_minutes": 4,
                    "sort_order": 2,
                    "steps": [
                        {
                            "title": "Saving Your 'Home' Address Once",
                            "body": "In Google Maps, tap 'Saved' -> 'Home' and store your flat or house address. Next time you want to return from anywhere, just tap 'Home' once—no typing needed!",
                            "tip": "Ask a family member to double-check the pin on your street gate the first time.",
                            "simulator_type": "maps_sim",
                            "simulator_prompt": "Try tapping 'Save Home Pin' on the practice screen.",
                        },
                        {
                            "title": "Sharing Live Location with Family During Travel",
                            "body": "When taking a cab or visiting a new hospital, tap the blue dot on the map or use WhatsApp's paperclip -> Location -> 'Share live location' for 1 hour so your children can see your safe arrival.",
                            "tip": "Only share your live location with close family contacts, never in public groups or with strangers.",
                            "simulator_type": "maps_sim",
                            "simulator_prompt": "Tap 'Share Live Location' to practice safe family sharing.",
                        },
                        {
                            "title": "Stopping Location Sharing Anytime",
                            "body": "Once you reach home safely, live sharing stops automatically after the timer ends—or tap 'Stop Sharing' immediately for peace of mind.",
                            "tip": "You stay in complete control of who sees your trip and for how long.",
                            "simulator_type": "maps_sim",
                            "simulator_prompt": "Test checking your location sharing status.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "With whom should you share your Live Location during a solo trip?",
                            "options": [
                                "Only trusted close family members",
                                "Everyone in unknown public groups",
                                "Random telemarketers",
                            ],
                            "correct_index": 0,
                            "explanation": "Share live location strictly with trusted family members and stop it whenever you choose.",
                        },
                    ],
                },
            ],
        },
        {
            "slug": "digital-documents-cloud",
            "title": "Digital Documents & Cloud Storage",
            "subtitle": "Protect family photos and keep important Aadhaar, bank, and pension PDFs backed up safely.",
            "icon": "fa-solid fa-cloud-arrow-up",
            "color_theme": "navy",
            "sort_order": 10,
            "lessons": [
                {
                    "slug": "cloud-photo-backup",
                    "title": "Backing Up Family Photos Safely in the Cloud",
                    "summary": "Understand what cloud storage means and keep cherished memories safe even if a phone is changed.",
                    "duration_minutes": 5,
                    "sort_order": 1,
                    "steps": [
                        {
                            "title": "What Is 'Cloud Storage' in Simple Words?",
                            "body": "Cloud storage works like a private digital bank locker on the internet (such as Google Photos or Google Drive). Even if your phone is lost or upgraded, signing into your account restores your photos.",
                            "tip": "Only your email address and password unlock your private cloud locker—others cannot view your files.",
                            "simulator_type": "cloud_sim",
                            "simulator_prompt": "Tap 'Back Up Family Photo' inside the practice phone.",
                        },
                        {
                            "title": "Turning On Automatic Photo Backup over Wi-Fi",
                            "body": "Inside Google Photos -> Profile icon -> Photo settings -> Backup, turn ON Backup and choose 'Only over Wi-Fi' so your memories save cleanly without spending mobile SIM data.",
                            "tip": "Free accounts include generous starter space (15 GB in Google Drive/Photos) for thousands of photos and PDFs.",
                            "simulator_type": "cloud_sim",
                            "simulator_prompt": "Toggle Wi-Fi Cloud Sync on the practice trainer.",
                        },
                        {
                            "title": "Finding Photos Quickly by Typing Words",
                            "body": "No need to scroll endlessly through 1,000 photos! Tap Search inside Google Photos and type 'Diwali', 'Temple', or '2024' to find those memories in seconds.",
                            "tip": "Mark favorite pictures with the Star/Heart icon to build a quick Grandchildren album.",
                            "simulator_type": "cloud_sim",
                            "simulator_prompt": "Practice inspecting backed-up photos and files.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "Why is turning on Cloud Backup helpful if you buy a new phone or lose your old phone?",
                            "options": [
                                "Your backed-up photos and files can be restored safely when you sign into your account",
                                "It permanently deletes every photo",
                                "It posts private photos to newspapers",
                            ],
                            "correct_index": 0,
                            "explanation": "Cloud backup safely keeps a private online copy of your photos tied to your account.",
                        },
                        {
                            "id": "q2",
                            "question": "Which setting saves your mobile SIM data when backing up lots of photos?",
                            "options": [
                                "Backup only over Wi-Fi",
                                "Deleting the Photos app",
                                "Turning screen brightness to maximum",
                            ],
                            "correct_index": 0,
                            "explanation": "Backing up over home Wi-Fi keeps your mobile data balance intact.",
                        },
                    ],
                },
                {
                    "slug": "organizing-digital-docs",
                    "title": "Organizing Aadhaar, Pension & Warranty PDFs",
                    "summary": "Create neat digital folders and share view-only links safely without exposing passwords.",
                    "duration_minutes": 4,
                    "sort_order": 2,
                    "steps": [
                        {
                            "title": "Creating Simple Folders by Topic",
                            "body": "In Google Drive or Phone Files, tap '+' -> New Folder and name folders clearly: 'ID Cards', 'Medical', and 'Pension & Bank'. Put each PDF in its matching folder.",
                            "tip": "Give files clear names like 'Aadhaar_2025.pdf' instead of 'IMG_9921.pdf' so you recognize them at once.",
                            "simulator_type": "cloud_sim",
                            "simulator_prompt": "Tap 'Save Pension PDF' to see neat folder organization.",
                        },
                        {
                            "title": "Official DigiLocker for Government Documents",
                            "body": "DigiLocker pulls official copies of Aadhaar, PAN, Driving License, and Vehicle RC directly from government servers—accepted legally at airports, railways, and banks.",
                            "tip": "Never save your ATM PIN, netbanking password, or CVV inside plain text files or photos.",
                            "simulator_type": "cloud_sim",
                            "simulator_prompt": "Inspect your clean Digital Folder status on the practice phone.",
                        },
                        {
                            "title": "Checking Who Can View a Shared File",
                            "body": "When emailing or WhatsApping a document to a clinic or bank, send the PDF attachment cleanly—never share 'Anyone with link can Edit' access on your whole Drive folder.",
                            "tip": "Keep sharing limited strictly to the single PDF needed right then.",
                            "simulator_type": "cloud_sim",
                            "simulator_prompt": "Review safe folder habits inside the simulator.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "Which personal secret should you NEVER write down in a plain photo or notes file on your phone?",
                            "options": [
                                "Your favorite tea recipe",
                                "Your ATM PIN, UPI PIN, or Card CVV",
                                "Your clinic's visiting hours",
                            ],
                            "correct_index": 1,
                            "explanation": "Never store bank PINs or CVVs in photos or plain notes—memorize them securely.",
                        },
                    ],
                },
            ],
        },
        {
            "slug": "digital-learning-entertainment",
            "title": "Digital Learning & Entertainment",
            "subtitle": "Enjoy educational videos, devotional music, audiobooks, and reliable news comfortably.",
            "icon": "fa-solid fa-tv",
            "color_theme": "violet",
            "sort_order": 11,
            "lessons": [
                {
                    "slug": "youtube-and-music",
                    "title": "Watching YouTube Talks & Music Safely",
                    "summary": "Play calming bhajans, gardening tutorials, or recipes with subtitles and ad-skipping tips.",
                    "duration_minutes": 4,
                    "sort_order": 1,
                    "steps": [
                        {
                            "title": "Finding Channels You Love by Voice",
                            "body": "Open YouTube, tap the magnifying glass icon, then tap the microphone and say 'Morning bhajan', 'Healthy millet recipes', or 'Yoga for seniors'. Tap a clean video thumbnail to begin.",
                            "tip": "Tap 'Subscribe' on genuine channels you enjoy so their new talks appear neatly in one tab.",
                            "simulator_type": "media_sim",
                            "simulator_prompt": "Use Play/Pause on the practice player to test media controls.",
                        },
                        {
                            "title": "Turning On Captions (CC) & Fullscreen View",
                            "body": "Tap the video once to see icons: tap the '[CC]' button for large written subtitles, and tap the square corner icon at the bottom-right to rotate the video to wide fullscreen.",
                            "tip": "Double-tapping the left side rewinds 10 seconds if you missed a sentence!",
                            "simulator_type": "media_sim",
                            "simulator_prompt": "Tap 'Subtitles (CC)' inside the practice phone player.",
                        },
                        {
                            "title": "Using 'Skip Ad' & Ignoring Fake Popups",
                            "body": "Short video ads often play before a YouTube clip—wait 5 seconds and tap 'Skip Ad'. Never click dramatic ads claiming 'Guaranteed miracle cure' or 'You won a free phone'.",
                            "tip": "Turning on 'Restricted Mode' in YouTube settings helps keep recommendations peaceful and family-friendly.",
                            "simulator_type": "media_sim",
                            "simulator_prompt": "Try tapping 'Skip Ad' safely in the simulator.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "Which YouTube button turns on written subtitles at the bottom of a video?",
                            "options": [
                                "The [CC] (Captions) icon",
                                "The Volume Mute button",
                                "Airplane Mode",
                            ],
                            "correct_index": 0,
                            "explanation": "Tapping [CC] shows readable subtitles on screen so you can both hear and read along.",
                        },
                        {
                            "id": "q2",
                            "question": "If an online video advertisement claims a 'Guaranteed miracle cure for everything' or 'Free lottery', what should you do?",
                            "options": [
                                "Order immediately with your bank card",
                                "Skip the ad and consult a qualified doctor for health advice",
                                "Share your OTP with the ad site",
                            ],
                            "correct_index": 1,
                            "explanation": "Skip miracle-cure ads; always rely on qualified doctors and official educational channels.",
                        },
                    ],
                },
                {
                    "slug": "audiobooks-and-news",
                    "title": "Reading Digital Newspapers & Audiobooks Comfortably",
                    "summary": "Listen to audiobooks and follow verified national news without eye strain.",
                    "duration_minutes": 4,
                    "sort_order": 2,
                    "steps": [
                        {
                            "title": "Using Reader View & Larger Text for News",
                            "body": "Follow trusted, established newspapers (like DD News, AIR News, or your regional daily's official app). Increase text size inside the article menu ('Aa') so reading feels gentle on your eyes.",
                            "tip": "Avoid forward-only WhatsApp rumors unless verified by at least two trusted news outlets.",
                            "simulator_type": "media_sim",
                            "simulator_prompt": "Test media controls and safe listening habits.",
                        },
                        {
                            "title": "Listening to Audiobooks & Podcasts Hands-Free",
                            "body": "Apps like Prasar Bharati NewsOnAir, Spotify, or audiobook apps let you listen to stories, classical concerts, or radio plays while resting your eyes.",
                            "tip": "Set a 30-minute Sleep Timer before bedtime so audio turns off softly on its own.",
                            "simulator_type": "media_sim",
                            "simulator_prompt": "Practice adjusting playback calmly.",
                        },
                        {
                            "title": "Protecting Your Rest & Eye Comfort",
                            "body": "Lower screen brightness or turn on 'Eye Comfort / Night Light' in the evening so blue light does not disturb your sleep.",
                            "tip": "Take a short 20-second break to look across the room every 20 minutes of reading.",
                            "simulator_type": "media_sim",
                            "simulator_prompt": "Confirm your comfortable viewing settings.",
                        },
                    ],
                    "quiz": [
                        {
                            "id": "q1",
                            "question": "Which habit protects your eyes and sleep when reading or watching videos in the evening?",
                            "options": [
                                "Turning on Night Light / Eye Comfort and lowering brightness",
                                "Setting brightness to 100% in a dark room",
                                "Never blinking",
                            ],
                            "correct_index": 0,
                            "explanation": "Night Light softens harsh blue light and keeps evening reading relaxing for your eyes.",
                        },
                    ],
                },
            ],
        },
    ]

    for course in expanded_courses:
        existing_mod = conn.execute(
            "SELECT id FROM modules WHERE slug = ?",
            (course["slug"],),
        ).fetchone()
        if not existing_mod:
            cur = conn.execute(
                "INSERT INTO modules (slug, title, subtitle, icon, color_theme, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
                (
                    course["slug"],
                    course["title"],
                    course["subtitle"],
                    course["icon"],
                    course["color_theme"],
                    course["sort_order"],
                ),
            )
            mod_id = cur.lastrowid
        else:
            mod_id = existing_mod["id"]
            conn.execute("UPDATE modules SET sort_order = ? WHERE id = ?", (course["sort_order"], mod_id))

        for lesson in course["lessons"]:
            existing_lesson = conn.execute(
                "SELECT id FROM lessons WHERE slug = ?",
                (lesson["slug"],),
            ).fetchone()
            if not existing_lesson:
                conn.execute(
                    """
                    INSERT INTO lessons (module_id, slug, title, summary, duration_minutes, sort_order, steps_json, quiz_json)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        mod_id,
                        lesson["slug"],
                        lesson["title"],
                        lesson["summary"],
                        lesson["duration_minutes"],
                        lesson["sort_order"],
                        json.dumps(lesson["steps"]),
                        json.dumps(lesson["quiz"]),
                    ),
                )


def _ensure_lesson_videos(conn):
    """Idempotently seed verified, publicly embeddable YouTube tutorials for all 18 lessons."""
    # Every video ID, title, and channel below was verified via youtube.com/oembed (HTTP 200).
    videos_by_lesson = {
        "touch-and-buttons": {
            "en": ("E18fMIzEhBQ", "How To Increase Maximum Volume On Your Android Phone", "BinTech"),
            "hi": ("W4NeW_9FQd0", "Learn How to Operate Your 1st Android Smartphone", "Fiiber Hindi"),
            "ta": ("qldcrQLWGvk", "Android Phone Beginner Setup Guide (Tamil)", "Trakin Tech Tamil"),
            "ml": ("4Ak_iMj6VEg", "How to Setup an Android Phone (Malayalam)", "Blishoper"),
        },
        "wifi-and-large-text": {
            "en": ("8sgcm4hPlmE", "How to Change Font Size on Android Phone", "Smart Enough"),
            "hi": ("y1tBa-bSGaE", "Mobile Me WiFi Connect Kaise Kare (Hindi)", "Tech Saathi"),
            "te": ("_96sg7hPFiU", "Font Size Settings in Android Mobile (Telugu)", "Telugu TechNow"),
            "ta": ("4LuVODVfNqg", "How to Change Font Size in Android Mobile (Tamil)", "VividTech"),
            "ml": ("zkxt_17PI-I", "How to Change Font Size On Your Android Phone (Malayalam)", "Dr Malayalam Tech"),
        },
        "whatsapp-calls-and-voice": {
            "en": ("OObSl9KahCE", "How to Make a WhatsApp Video Call (Easy Beginner Guide)", "Supreme Guru Tech"),
            "hi": ("K_x7XwdEjLI", "WhatsApp Voice Call & Video Call Guide (Hindi)", "Dev Digital Sathi"),
            "kn": ("p6HipLNBpTs", "WhatsApp Video Call & Mic Access Guide (Kannada)", "Vinod Tech Kannada"),
            "te": ("9HoX2iRr8Zs", "WhatsApp Video Call Guide (Telugu)", "Telugu Tech Solution"),
            "ta": ("FYDqjkKZVEg", "WhatsApp Video Call & Mic Access Guide (Tamil)", "TechEase Mobile"),
        },
        "sharing-photos-and-blocking": {
            "en": ("cjnfW8-7Wso", "How To Block Someone On WhatsApp Safely", "Byte Barrier"),
            "hi": ("VgI2cdUky18", "WhatsApp Me Kisi Ko Block Kaise Kare (Hindi)", "TechMantra Tips"),
        },
        "search-and-email": {
            "en": ("PEB9jEXh0X4", "Gmail Tutorial for Beginners", "Howfinity"),
            "hi": ("WGiMGnlYNkg", "How to Open Gmail, Send, Read & Reply (Hindi)", "Gyanyagya"),
        },
        "upi-golden-rules": {
            "en": ("iI2NaN_QVTI", "How UPI Works: Real-Time Payments in India", "ByteMonk"),
            "hi": ("BmWL6Dl4rjw", "How to Secure Your UPI & BHIM Safety Tips (Hindi)", "Apni Apps"),
            "kn": ("TTuvgTIYxnA", "How UPI Works Safely (Kannada)", "Kannadigaexplains"),
            "te": ("r78tvzz5HBo", "How To Use BHIM UPI Apps Safely (Telugu)", "iDream Telugu 360"),
            "ta": ("nz4l_UmvG10", "How to Avoid Scams in UPI Payments (Tamil)", "Groww Tamil"),
            "ml": ("wpH5Jeu2r3I", "How to Make Safe UPI Payments (Malayalam)", "Abdul Rasheed Mukkam"),
        },
        "otp-and-scam-calls": {
            "en": ("kjY-RnpRZuA", "Never Share This Banking Information (OTP Safety)", "Hhopes_Lens"),
            "hi": ("RQ46CJBe3NQ", "RBI Official Digital Arrest & Scam Awareness", "Reserve Bank of India"),
        },
        "maps-and-documents": {
            "en": ("LRMOwN4LYvc", "How To Use DigiLocker: Official Document Guide", "Gadgets 360"),
            "hi": ("JO5RtcY-wFs", "How to Create & Use DigiLocker Account (Hindi)", "Help Point"),
            "kn": ("iuxpBsL0C58", "How to Use DigiLocker App (Kannada)", "R-TECH INFO KANNADA"),
        },
        "online-doctor-booking": {
            "en": ("EPVVPt6dBrc", "How to Use eSanjeevani OPD Tele-Consultation", "CHO Nursing Official"),
            "hi": ("Q3CCKwu2yZY", "eSanjeevani OPD Portal Kaise Use Kare (Hindi)", "Dev Tech"),
        },
        "digital-health-records": {
            "en": ("54OeTgQ01yU", "Create Your Official ABHA Health Number (Ayushman Bharat)", "AyushmanNHA"),
            "hi": ("t7f9jZsRdRU", "ABHA Health Card Benefits & Guide (Hindi)", "IBC24"),
        },
        "safe-online-ordering": {
            "en": ("m-q8hJs0pVk", "5 Steps to Stay Safe When Shopping Online", "Andrew Jones"),
            "hi": ("UIWupirPsQ4", "Online Shopping Fraud se Kaise Bache (Hindi)", "Is Vikas"),
        },
        "tracking-and-returns": {
            "en": ("9rsEraAxFe8", "Online Order Tracking & Return Guide", "Mix Techno Gyan"),
            "hi": ("5HBsTAedsnQ", "Online Order Track Kaise Kare Step-by-Step (Hindi)", "Aartipreneur"),
        },
        "spoken-maps-directions": {
            "en": ("j6paF5AeTQ8", "How To Enable Voice Navigation in Google Maps", "Fix369"),
            "hi": ("nfYLyYtmzW0", "Google Maps Se Rasta Kaise Dekhe (Hindi)", "Manish4u"),
            "kn": ("AWXuIFvTrbA", "How to Use Google Maps Navigation (Kannada)", "Tech in Sagein"),
            "te": ("bBkP8opBuzk", "How to Use Google Maps Navigation (Telugu)", "Tech OG"),
            "ta": ("9uJqYVLCiSY", "How to Use Google Maps Voice Directions (Tamil)", "Balamurugan Tech"),
            "ml": ("3C4Gx7XVBl8", "Navigation in Google Maps Tutorial (Malayalam)", "XL n CAD Malayalam"),
        },
        "live-location-sharing": {
            "en": ("lhh5h6l8iEo", "How to Share Location on WhatsApp from Google Maps", "G-Tech Studio"),
            "hi": ("CQIUQ-K52k4", "WhatsApp Live Location Kaise Share Kare (Hindi)", "Tech Frack"),
        },
        "cloud-photo-backup": {
            "en": ("VD3Fl945vc4", "How to Access Google Photos Cloud Storage on Android", "Smart Enough"),
            "hi": ("hgOindGK8BQ", "Google Photos Backup Kaise Kare (Hindi)", "Hindi Android Tips"),
        },
        "organizing-digital-docs": {
            "en": ("BKqWUZV8Vz4", "How To Create Folder and Upload Files In Google Drive", "GuideRealm"),
            "hi": ("lrNBCHMpOeg", "Google Drive Me Folder & PDF Save Kaise Kare (Hindi)", "PDF Solution"),
        },
        "youtube-and-music": {
            "en": ("RrlBcbPrrnA", "How to Turn On & Use Captions and Subtitles in YouTube", "Howfinity"),
            "hi": ("dKhTX30kVsU", "How to Change Language & Subtitles on YouTube App", "QuickPhone"),
        },
        "audiobooks-and-news": {
            "en": ("X7SZNqpLo_s", "How To Enable Eye Comfort Shield on Smartphone", "Tech Zone"),
            "hi": ("hfcwuIj4qLc", "Mobile Me Eye Comfort & Night Light Kaise ON Kare (Hindi)", "JC TECH ZONE"),
        },
    }

    lesson_rows = conn.execute("SELECT id, slug FROM lessons").fetchall()
    slug_to_id = {row["slug"]: row["id"] for row in lesson_rows}

    for slug, lang_map in videos_by_lesson.items():
        lesson_id = slug_to_id.get(slug)
        if not lesson_id:
            continue
        for lang_code, (yt_id, title, channel_name) in lang_map.items():
            conn.execute(
                """
                INSERT OR IGNORE INTO lesson_videos (
                    lesson_id, language_code, youtube_id, title, channel_name, has_subtitles
                )
                VALUES (?, ?, ?, ?, ?, 1)
                """,
                (lesson_id, lang_code, yt_id, title, channel_name),
            )
