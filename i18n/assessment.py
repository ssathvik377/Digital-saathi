"""Final Digital Literacy Assessment questions across all 6 categories in 6 languages."""

from i18n import normalize_language
from i18n.assessment_expanded import EXPANDED_ASSESSMENT_STRUCTURE, EXPANDED_ASSESSMENT_TEXTS

# Structural definition (ids, category_slug, correct_index)
ASSESSMENT_STRUCTURE = [
    {"id": "a1", "category_slug": "smartphone-basics", "correct_index": 1},
    {"id": "a2", "category_slug": "smartphone-basics", "correct_index": 2},
    {"id": "a3", "category_slug": "whatsapp-calling", "correct_index": 0},
    {"id": "a4", "category_slug": "whatsapp-calling", "correct_index": 2},
    {"id": "a5", "category_slug": "upi-payments", "correct_index": 1},
    {"id": "a6", "category_slug": "upi-payments", "correct_index": 3},
    {"id": "a7", "category_slug": "online-safety", "correct_index": 1},
    {"id": "a8", "category_slug": "online-safety", "correct_index": 2},
    {"id": "a9", "category_slug": "essential-services", "correct_index": 1},
    {"id": "a10", "category_slug": "essential-services", "correct_index": 0},
    {"id": "a11", "category_slug": "internet-communication", "correct_index": 2},
    {"id": "a12", "category_slug": "internet-communication", "correct_index": 1},
] + EXPANDED_ASSESSMENT_STRUCTURE

ASSESSMENT_TEXTS = {
    "en": [
        {
            "category": "Smartphone Basics",
            "question": "How should you tap an app icon on a touchscreen smartphone?",
            "options": [
                "Press very hard with your fingernail",
                "Give a light, gentle tap with your fingertip pad",
                "Tap six times quickly",
                "Shake the phone",
            ],
            "explanation": "Touchscreens respond to gentle fingertip contact; pressing hard is unnecessary.",
        },
        {
            "category": "Smartphone Basics",
            "question": "Where do you go in Phone Settings to make text bigger and easier to read?",
            "options": [
                "Calculator",
                "Camera",
                "Display / Font Size",
                "Airplane Mode",
            ],
            "explanation": "Inside Settings (gear icon), Display -> Font Size lets you enlarge text comfortably.",
        },
        {
            "category": "WhatsApp & Video Calls",
            "question": "Which icon at the top of a WhatsApp chat starts a face-to-face Video Call?",
            "options": [
                "The Video Camera icon",
                "The Trash Can icon",
                "The Paperclip icon",
                "The Gallery icon",
            ],
            "explanation": "The Video Camera icon starts a video call; the telephone icon starts a voice-only call.",
        },
        {
            "category": "WhatsApp & Video Calls",
            "question": "What should you do if an unknown number sends a WhatsApp prize link?",
            "options": [
                "Click the link right away",
                "Forward it to 10 family members",
                "Do not click it; delete or block the unknown sender",
                "Reply with your bank account number",
            ],
            "explanation": "Never click links from unknown senders offering prizes. Blocking keeps you safe.",
        },
        {
            "category": "Safe Digital Payments (UPI)",
            "question": "When do you need to enter your secret UPI PIN?",
            "options": [
                "To receive money from a relative",
                "ONLY when sending money out or checking your own balance",
                "To claim a lottery prize",
                "Never on your own phone",
            ],
            "explanation": "You NEVER enter a UPI PIN to receive money. Entering a PIN always sends money out.",
        },
        {
            "category": "Safe Digital Payments (UPI)",
            "question": "Before entering your UPI PIN after scanning a shop's QR code, what should you check?",
            "options": [
                "Only the shop's wall color",
                "Only your phone battery",
                "Nothing at all",
                "Both the shopkeeper's name on screen and the exact Rupee amount",
            ],
            "explanation": "Always confirm the receiver's name and exact Rupee amount before typing your PIN.",
        },
        {
            "category": "Online Safety & Scam Shield",
            "question": "A caller says 'I am from your bank; tell me the 6-digit OTP on your SMS or your account will be blocked.' What is the right action?",
            "options": [
                "Read the OTP politely",
                "Hang up immediately and never share your OTP",
                "Send a photo of your debit card",
                "Install AnyDesk as requested",
            ],
            "explanation": "Real banks NEVER ask for your OTP or ask you to install screen-sharing apps.",
        },
        {
            "category": "Online Safety & Scam Shield",
            "question": "Which Indian helpline number should you call immediately if someone tricks you in a cyber/financial scam?",
            "options": [
                "5555",
                "9999",
                "1930",
                "1000",
            ],
            "explanation": "1930 is India's National Cyber Crime Helpline for reporting financial fraud quickly.",
        },
        {
            "category": "Everyday Helpful Services",
            "question": "Which ending in a web address usually shows an official Indian government website?",
            "options": [
                ".free-prize.com",
                ".gov.in or .nic.in",
                ".win-cash.xyz",
                ".random-link.top",
            ],
            "explanation": "Official Indian government portals end with .gov.in or .nic.in (such as digilocker.gov.in).",
        },
        {
            "category": "Everyday Helpful Services",
            "question": "How can Google Maps help you find a nearby pharmacy or clinic?",
            "options": [
                "Tap the search microphone and say 'Pharmacy near me'",
                "Turn off mobile location and Wi-Fi",
                "Uninstall the Maps app",
                "Send your PIN by SMS",
            ],
            "explanation": "Voice search in Google Maps shows nearby pharmacies, hospitals, and spoken directions.",
        },
        {
            "category": "Internet Search & Email Basics",
            "question": "How can you search on Google without typing small letters on the keyboard?",
            "options": [
                "Press the volume button 10 times",
                "Close the browser",
                "Tap the microphone icon in the Google search bar and speak",
                "Restart the phone",
            ],
            "explanation": "The microphone icon inside Google Search lets you speak naturally in your own language.",
        },
        {
            "category": "Internet Search & Email Basics",
            "question": "You receive an unexpected email from an unknown person with an attached file saying 'Open prize receipt'. What should you do?",
            "options": [
                "Download and open the attachment",
                "Do not open the attachment; delete the email safely",
                "Forward it to all friends",
                "Reply with your password",
            ],
            "explanation": "Unexpected attachments from strangers can contain harmful software or phishing traps.",
        },
    ],
    "kn": [
        {
            "category": "ಸ್ಮಾರ್ಟ್‌ಫೋನ್ ಮೂಲಭೂತ ಅಂಶಗಳು",
            "question": "ಟಚ್‌ಸ್ಕ್ರೀನ್ ಸ್ಮಾರ್ಟ್‌ಫೋನ್‌ನಲ್ಲಿ ಆ್ಯಪ್ ಐಕಾನ್ ಅನ್ನು ಹೇಗೆ ಒತ್ತಬೇಕು?",
            "options": [
                "ಉಗುರಿನಿಂದ ತುಂಬಾ ಗಟ್ಟಿಯಾಗಿ ಒತ್ತುವುದು",
                "ಬೆರಳಿನ ತುದಿಯಿಂದ ಹಗುರವಾಗಿ, ಮೃದುವಾಗಿ ಒತ್ತುವುದು",
                "ಆರು ಬಾರಿ ವೇಗವಾಗಿ ಒತ್ತುವುದು",
                "ಫೋನ್ ಅಲುಗಾಡಿಸುವುದು",
            ],
            "explanation": "ಟಚ್‌ಸ್ಕ್ರೀನ್ ಬೆರಳಿನ ಮೃದುವಾದ ಸ್ಪರ್ಶಕ್ಕೆ ಸ್ಪಂದಿಸುತ್ತದೆ; ಗಟ್ಟಿಯಾಗಿ ಒತ್ತುವ ಅಗತ್ಯವಿಲ್ಲ.",
        },
        {
            "category": "ಸ್ಮಾರ್ಟ್‌ಫೋನ್ ಮೂಲಭೂತ ಅಂಶಗಳು",
            "question": "ಅಕ್ಷರಗಳನ್ನು ದೊಡ್ಡದಾಗಿಸಲು ಫೋನ್ Settings ನಲ್ಲಿ ಎಲ್ಲಿಗೆ ಹೋಗಬೇಕು?",
            "options": ["ಕ್ಯಾಲ್ಕುಲೇಟರ್", "ಕ್ಯಾಮೆರಾ", "Display / Font Size", "ಏರ್‌ಪ್ಲೇನ್ ಮೋಡ್"],
            "explanation": "Settings ನಲ್ಲಿ Display -> Font Size ಆಯ್ಕೆಯಿಂದ ಅಕ್ಷರಗಳನ್ನು ಆರಾಮದಾಯಕವಾಗಿ ದೊಡ್ಡದಾಗಿಸಬಹುದು.",
        },
        {
            "category": "ವಾಟ್ಸಾಪ್ ಮತ್ತು ವೀಡಿಯೋ ಕರೆಗಳು",
            "question": "ವಾಟ್ಸಾಪ್ ಚಾಟ್ ಮೇಲ್ಭಾಗದಲ್ಲಿ ಯಾವ ಚಿಹ್ನೆಯು ಮುಖಾಮುಖಿ ವೀಡಿಯೋ ಕರೆ ಪ್ರಾರಂಭಿಸುತ್ತದೆ?",
            "options": ["ವೀಡಿಯೋ ಕ್ಯಾಮೆರಾ ಚಿಹ್ನೆ", "ಕಸದ ಬುಟ್ಟಿ ಚಿಹ್ನೆ", "ಪೇಪರ್‌ಕ್ಲಿಪ್ ಚಿಹ್ನೆ", "ಗ್ಯಾಲರಿ ಚಿಹ್ನೆ"],
            "explanation": "ವೀಡಿಯೋ ಕ್ಯಾಮೆರಾ ಚಿಹ್ನೆ ವೀಡಿಯೋ ಕರೆ ಮಾಡುತ್ತದೆ; ಫೋನ್ ಚಿಹ್ನೆ ಧ್ವನಿ ಕರೆ ಮಾಡುತ್ತದೆ.",
        },
        {
            "category": "ವಾಟ್ಸಾಪ್ ಮತ್ತು ವೀಡಿಯೋ ಕರೆಗಳು",
            "question": "ಅಪರಿಚಿತ ಸಂಖ್ಯೆಯಿಂದ ವಾಟ್ಸಾಪ್ ಬಹುಮಾನದ ಲಿಂಕ್ ಬಂದರೆ ಏನು ಮಾಡಬೇಕು?",
            "options": [
                "ತಕ್ಷಣ ಲಿಂಕ್ ಒತ್ತುವುದು",
                "10 ಕುಟುಂಬ ಸದಸ್ಯರಿಗೆ ಕಳುಹಿಸುವುದು",
                "ಒತ್ತಬೇಡಿ; ಅಳಿಸಿ ಅಥವಾ ಆ ಸಂಖ್ಯೆಯನ್ನು ಬ್ಲಾಕ್ ಮಾಡಿ",
                "ಬ್ಯಾಂಕ್ ಖಾತೆ ಸಂಖ್ಯೆ ಕಳುಹಿಸುವುದು",
            ],
            "explanation": "ಬಹುಮಾನದ ಆಮಿಷ ತೋರಿಸುವ ಅಪರಿಚಿತ ಲಿಂಕ್‌ಗಳನ್ನು ಎಂದಿಗೂ ಒತ್ತಬೇಡಿ.",
        },
        {
            "category": "ಸುರಕ್ಷಿತ ಡಿಜಿಟಲ್ ಪಾವತಿ (UPI)",
            "question": "ನೀವು ನಿಮ್ಮ ರಹಸ್ಯ UPI PIN ಅನ್ನು ಯಾವಾಗ ನಮೂದಿಸಬೇಕು?",
            "options": [
                "ಸಂಬಂಧಿಕರಿಂದ ಹಣ ಪಡೆಯುವಾಗ",
                "ಹಣ ಕಳುಹಿಸುವಾಗ ಅಥವಾ ನಿಮ್ಮ ಬ್ಯಾಲೆನ್ಸ್ ಪರಿಶೀಲಿಸುವಾಗ ಮಾತ್ರ",
                "ಲಾಟರಿ ಬಹುಮಾನ ಪಡೆಯಲು",
                "ನಿಮ್ಮ ಫೋನ್‌ನಲ್ಲಿ ಎಂದಿಗೂ ಬೇಡ",
            ],
            "explanation": "ಹಣ ಪಡೆಯಲು ಎಂದಿಗೂ UPI PIN ಬೇಕಿಲ್ಲ. PIN ಒತ್ತಿದರೆ ಹಣ ಹೊರಗೆ ಹೋಗುತ್ತದೆ.",
        },
        {
            "category": "ಸುರಕ್ಷಿತ ಡಿಜಿಟಲ್ ಪಾವತಿ (UPI)",
            "question": "ಅಂಗಡಿಯ QR ಕೋಡ್ ಸ್ಕ್ಯಾನ್ ಮಾಡಿದ ನಂತರ PIN ಹಾಕುವ ಮೊದಲು ಏನು ಪರಿಶೀಲಿಸಬೇಕು?",
            "options": [
                "ಅಂಗಡಿ ಗೋಡೆಯ ಬಣ್ಣ ಮಾತ್ರ",
                "ಫೋನ್ ಬ್ಯಾಟರಿ ಮಾತ್ರ",
                "ಏನೂ ಬೇಡ",
                "ಪರದೆಯ ಮೇಲಿನ ಅಂಗಡಿಯವರ ಹೆಸರು ಮತ್ತು ಸರಿಯಾದ ರೂಪಾಯಿ ಮೊತ್ತ",
            ],
            "explanation": "PIN ಹಾಕುವ ಮೊದಲು ಸ್ವೀಕರಿಸುವವರ ಹೆಸರು ಮತ್ತು ಮೊತ್ತವನ್ನು ಸದಾ ಖಚಿತಪಡಿಸಿಕೊಳ್ಳಿ.",
        },
        {
            "category": "ಆನ್‌ಲೈನ್ ಸುರಕ್ಷತೆ ಮತ್ತು ಮೋಸ ತಡೆ ಕವಚ",
            "question": "'ನಾನು ಬ್ಯಾಂಕ್‌ನಿಂದ, ನಿಮ್ಮ ಖಾತೆ ಬ್ಲಾಕ್ ಆಗದಿರಲು 6 ಅಂಕಿಯ OTP ಹೇಳಿ' ಎಂದರೆ ಸರಿಯಾದ ಕ್ರಮ ಯಾವುದು?",
            "options": [
                "ಸೌಜನ್ಯದಿಂದ OTP ಓದಿ ಹೇಳುವುದು",
                "ತಕ್ಷಣ ಫೋನ್ ಕತ್ತರಿಸಿ, ಎಂದಿಗೂ OTP ಹಂಚಿಕೊಳ್ಳಬೇಡಿ",
                "ಡೆಬಿಟ್ ಕಾರ್ಡ್ ಫೋಟೋ ಕಳುಹಿಸುವುದು",
                "AnyDesk ಇನ್‌ಸ್ಟಾಲ್ ಮಾಡುವುದು",
            ],
            "explanation": "ನಿಜವಾದ ಬ್ಯಾಂಕುಗಳು ಎಂದಿಗೂ OTP ಅಥವಾ ಸ್ಕ್ರೀನ್ ಶೇರಿಂಗ್ ಆ್ಯಪ್ ಕೇಳುವುದಿಲ್ಲ.",
        },
        {
            "category": "ಆನ್‌ಲೈನ್ ಸುರಕ್ಷತೆ ಮತ್ತು ಮೋಸ ತಡೆ ಕವಚ",
            "question": "ಸೈಬರ್ ಅಥವಾ ಹಣಕಾಸು ಮೋಸ ನಡೆದರೆ ಭಾರತದಲ್ಲಿ ತಕ್ಷಣ ಕರೆ ಮಾಡಬೇಕಾದ ಸಹಾಯವಾಣಿ ಸಂಖ್ಯೆ ಯಾವುದು?",
            "options": ["5555", "9999", "1930", "1000"],
            "explanation": "1930 ಭಾರತದ ರಾಷ್ಟ್ರೀಯ ಸೈಬರ್ ಅಪರಾಧ ಸಹಾಯವಾಣಿಯಾಗಿದೆ.",
        },
        {
            "category": "ದೈನಂದಿನ ಉಪಯುಕ್ತ ಸೇವೆಗಳು",
            "question": "ವೆಬ್ ವಿಳಾಸದ ಕೊನೆಯಲ್ಲಿ ಯಾವುದಿದ್ದರೆ ಅದು ಅಧಿಕೃತ ಭಾರತೀಯ ಸರ್ಕಾರಿ ತಾಣವಾಗಿರುತ್ತದೆ?",
            "options": [".free-prize.com", ".gov.in ಅಥವಾ .nic.in", ".win-cash.xyz", ".random-link.top"],
            "explanation": "ಅಧಿಕೃತ ಸರ್ಕಾರಿ ತಾಣಗಳು .gov.in ಅಥವಾ .nic.in ನಿಂದ ಕೊನೆಗೊಳ್ಳುತ್ತವೆ.",
        },
        {
            "category": "ದೈನಂದಿನ ಉಪಯುಕ್ತ ಸೇವೆಗಳು",
            "question": "ಹತ್ತಿರದ ಔಷಧಿ ಅಂಗಡಿ ಅಥವಾ ಆಸ್ಪತ್ರೆ ಹುಡುಕಲು Google Maps ಹೇಗೆ ಸಹಾಯ ಮಾಡುತ್ತದೆ?",
            "options": [
                "ಹುಡುಕಾಟದ ಮೈಕ್ರೋಫೋನ್ ಒತ್ತಿ 'Pharmacy near me' ಎಂದು ಹೇಳುವುದು",
                "ಲೊಕೇಶನ್ ಮತ್ತು Wi-Fi ಆಫ್ ಮಾಡುವುದು",
                "Maps ಆ್ಯಪ್ ಅಳಿಸುವುದು",
                "SMS ಮೂಲಕ PIN ಕಳುಹಿಸುವುದು",
            ],
            "explanation": "Google Maps ನಲ್ಲಿ ಧ್ವನಿ ಹುಡುಕಾಟವು ಹತ್ತಿರದ ಅಂಗಡಿಗಳು ಮತ್ತು ದಾರಿಯನ್ನು ತೋರಿಸುತ್ತದೆ.",
        },
        {
            "category": "ಇಂಟರ್ನೆಟ್ ಹುಡುಕಾಟ ಮತ್ತು ಇಮೇಲ್",
            "question": "ಚಿಕ್ಕ ಕೀಬೋರ್ಡ್‌ನಲ್ಲಿ ಟೈಪ್ ಮಾಡದೆ Google ನಲ್ಲಿ ಹುಡುಕುವುದು ಹೇಗೆ?",
            "options": [
                "ವಾಲ್ಯೂಮ್ ಬಟನ್ 10 ಬಾರಿ ಒತ್ತಿ",
                "ಬ್ರೌಸರ್ ಮುಚ್ಚಿ",
                "Google ಸರ್ಚ್ ಬಾರ್‌ನಲ್ಲಿರುವ ಮೈಕ್ರೋಫೋನ್ ಚಿಹ್ನೆ ಒತ್ತಿ ಮಾತನಾಡಿ",
                "ಫೋನ್ ರೀಸ್ಟಾರ್ಟ್ ಮಾಡಿ",
            ],
            "explanation": "ಮೈಕ್ರೋಫೋನ್ ಚಿಹ್ನೆ ಒತ್ತಿ ನಿಮ್ಮ ಭಾಷೆಯಲ್ಲಿಯೇ ಮಾತನಾಡಿ ಹುಡುಕಬಹುದು.",
        },
        {
            "category": "ಇಂಟರ್ನೆಟ್ ಹುಡುಕಾಟ ಮತ್ತು ಇಮೇಲ್",
            "question": "ಅಪರಿಚಿತರಿಂದ 'ಬಹುಮಾನದ ರಸೀದಿ ಲಗತ್ತಿಸಲಾಗಿದೆ' ಎಂಬ ಅನಿರೀಕ್ಷಿತ ಇಮೇಲ್ ಬಂದರೆ ಏನು ಮಾಡಬೇಕು?",
            "options": [
                "ಫೈಲ್ ಡೌನ್‌ಲೋಡ್ ಮಾಡಿ ತೆರೆಯುವುದು",
                "ಲಗತ್ತನ್ನು ತೆರೆಯಬೇಡಿ; ಇಮೇಲ್ ಅನ್ನು ಸುರಕ್ಷಿತವಾಗಿ ಅಳಿಸಿ",
                "ಎಲ್ಲಾ ಸ್ನೇಹಿತರಿಗೆ ಫಾರ್ವರ್ಡ್ ಮಾಡುವುದು",
                "ಪಾಸ್‌ವರ್ಡ್ ಕಳುಹಿಸುವುದು",
            ],
            "explanation": "ಅಪರಿಚಿತ ಇಮೇಲ್ ಲಗತ್ತುಗಳು ಅಪಾಯಕಾರಿಯಾಗಿರಬಹುದು; ಅವುಗಳನ್ನು ಅಳಿಸುವುದೇ ಸುರಕ್ಷಿತ.",
        },
    ],
    "hi": [
        {
            "category": "स्मार्टफोन की मूल बातें",
            "question": "टचस्क्रीन स्मार्टफोन पर ऐप आइकन को कैसे टैप करना चाहिए?",
            "options": [
                "नाखून से बहुत जोर से दबाएं",
                "उंगली के पोर से हल्का, कोमल टैप करें",
                "छह बार तेजी से दबाएं",
                "फोन को हिलाएं",
            ],
            "explanation": "टचस्क्रीन उंगली के हल्के स्पर्श से काम करती है; जोर से दबाना जरूरी नहीं है।",
        },
        {
            "category": "स्मार्टफोन की मूल बातें",
            "question": "अक्षरों को बड़ा और पढ़ने में आसान बनाने के लिए Settings में कहाँ जाना चाहिए?",
            "options": ["कैलकुलेटर", "कैमरा", "Display / Font Size", "एयरप्लेन मोड"],
            "explanation": "Settings में Display -> Font Size से आप अक्षर आराम से बड़े कर सकते हैं।",
        },
        {
            "category": "व्हाट्सऐप और वीडियो कॉल",
            "question": "व्हाट्सऐप चैट के ऊपर कौन सा चिह्न आमने-सामने वीडियो कॉल शुरू करता है?",
            "options": ["वीडियो कैमरा चिह्न", "कूड़ेदान चिह्न", "पेपरक्लिप चिह्न", "गैलरी चिह्न"],
            "explanation": "वीडियो कैमरा चिह्न से वीडियो कॉल और फोन चिह्न से ऑडियो कॉल शुरू होती है।",
        },
        {
            "category": "व्हाट्सऐप और वीडियो कॉल",
            "question": "किसी अनजान नंबर से व्हाट्सऐप पर इनाम का लिंक आए तो क्या करना चाहिए?",
            "options": [
                "तुरंत लिंक पर क्लिक करें",
                "10 परिवार के सदस्यों को भेजें",
                "क्लिक न करें; संदेश हटाएं या अनजान नंबर को ब्लॉक करें",
                "बैंक खाता संख्या भेजें",
            ],
            "explanation": "इनाम का लालच देने वाले अनजान लिंक पर कभी क्लिक न करें।",
        },
        {
            "category": "सुरक्षित डिजिटल भुगतान (UPI)",
            "question": "आपको अपना गुप्त UPI PIN कब डालना होता है?",
            "options": [
                "रिश्तेदार से पैसे प्राप्त करते समय",
                "केवल पैसे भेजते समय या अपना बैलेंस जांचते समय",
                "लॉटरी का इनाम लेने के लिए",
                "अपने फोन पर कभी नहीं",
            ],
            "explanation": "पैसे पाने के लिए कभी भी UPI PIN नहीं डालते। PIN डालने से हमेशा पैसे बाहर जाते हैं।",
        },
        {
            "category": "सुरक्षित डिजिटल भुगतान (UPI)",
            "question": "दुकान का QR कोड स्कैन करने के बाद PIN डालने से पहले क्या जांचना चाहिए?",
            "options": [
                "केवल दुकान की दीवार का रंग",
                "केवल फोन की बैटरी",
                "कुछ नहीं",
                "स्क्रीन पर दुकानदार का नाम और सही रुपये की राशि",
            ],
            "explanation": "PIN डालने से पहले हमेशा प्राप्तकर्ता का नाम और सही राशि जांचें।",
        },
        {
            "category": "ऑनलाइन सुरक्षा और स्कैम कवच",
            "question": "कोई कहे 'मैं बैंक से बोल रहा हूँ, खाता बंद होने से बचाने के लिए 6 अंकों का OTP बताएं', तो सही कदम क्या है?",
            "options": [
                "विनम्रता से OTP बता दें",
                "तुरंत कॉल काट दें और कभी OTP न बताएं",
                "डेबिट कार्ड की फोटो भेजें",
                "कहे अनुसार AnyDesk डाउनलोड करें",
            ],
            "explanation": "असली बैंक कभी OTP या स्क्रीन शेयरिंग ऐप डाउनलोड करने को नहीं कहते।",
        },
        {
            "category": "ऑनलाइन सुरक्षा और स्कैम कवच",
            "question": "साइबर या पैसों की धोखाधड़ी होने पर भारत में तुरंत किस हेल्पलाइन पर कॉल करना चाहिए?",
            "options": ["5555", "9999", "1930", "1000"],
            "explanation": "1930 भारत की राष्ट्रीय साइबर क्राइम हेल्पलाइन है।",
        },
        {
            "category": "रोज़मर्रा की उपयोगी सेवाएं",
            "question": "वेब पते के अंत में क्या होने पर वह असली भारतीय सरकारी वेबसाइट होती है?",
            "options": [".free-prize.com", ".gov.in या .nic.in", ".win-cash.xyz", ".random-link.top"],
            "explanation": "असली भारतीय सरकारी पोर्टल .gov.in या .nic.in से समाप्त होते हैं।",
        },
        {
            "category": "रोज़मर्रा की उपयोगी सेवाएं",
            "question": "पास की दवा की दुकान या क्लिनिक खोजने में Google Maps कैसे मदद करता है?",
            "options": [
                "खोज के माइक्रोफोन पर टैप कर 'Pharmacy near me' बोलें",
                "लोकेशन और Wi-Fi बंद कर दें",
                "Maps ऐप हटा दें",
                "SMS से PIN भेजें",
            ],
            "explanation": "Google Maps की आवाज़ खोज से पास की दुकानें और रास्ता आसानी से दिखते हैं।",
        },
        {
            "category": "इंटरनेट खोज और ईमेल मूल बातें",
            "question": "छोटे कीबोर्ड पर टाइप किए बिना Google पर कैसे खोज सकते हैं?",
            "options": [
                "वॉल्यूम बटन 10 बार दबाएं",
                "ब्राउज़र बंद करें",
                "Google सर्च बार में माइक्रोफोन चिह्न दबाकर बोलें",
                "फोन रीस्टार्ट करें",
            ],
            "explanation": "माइक्रोफोन चिह्न दबाकर आप अपनी भाषा में बोलकर खोज सकते हैं।",
        },
        {
            "category": "इंटरनेट खोज और ईमेल मूल बातें",
            "question": "किसी अनजान व्यक्ति से 'इनाम की रसीद संलग्न है' वाला ईमेल आए तो क्या करें?",
            "options": [
                "फाइल डाउनलोड कर खोलें",
                "फाइल न खोलें; ईमेल को सुरक्षित रूप से हटा दें",
                "सभी दोस्तों को भेजें",
                "पासवर्ड लिखकर जवाब दें",
            ],
            "explanation": "अजनबियों के संलग्न दस्तावेज़ खतरनाक हो सकते हैं; उन्हें हटाना सबसे सुरक्षित है।",
        },
    ],
    "te": [
        {
            "category": "స్మార్ట్‌ఫోన్ ప్రాథమిక అంశాలు",
            "question": "టచ్‌స్క్రీన్ స్మార్ట్‌ఫోన్‌లో యాప్ ఐకాన్‌ను ఎలా నొక్కాలి?",
            "options": [
                "గోరుతో చాలా గట్టిగా నొక్కాలి",
                "వేలి కొనతో తేలికగా, సున్నితంగా నొక్కాలి",
                "ఆరు సార్లు వేగంగా నొక్కాలి",
                "ఫోన్‌ను ఊపాలి",
            ],
            "explanation": "టచ్‌స్క్రీన్ సున్నితమైన స్పర్శకు పనిచేస్తుంది; గట్టిగా నొక్కనవసరం లేదు.",
        },
        {
            "category": "స్మార్ట్‌ఫోన్ ప్రాథమిక అంశాలు",
            "question": "అక్షరాలు పెద్దవి చేయడానికి ఫోన్ Settings లో ఎక్కడికి వెళ్ళాలి?",
            "options": ["కాలిక్యులేటర్", "కెమెరా", "Display / Font Size", "ఏరోప్లేన్ మోడ్"],
            "explanation": "Settings లోని Display -> Font Size లో అక్షరాలను సులభంగా పెద్దవి చేయవచ్చు.",
        },
        {
            "category": "వాట్సాప్ & వీడియో కాల్స్",
            "question": "వాట్సాప్ చాట్ పైన ఏ గుర్తు ముఖాముఖి వీడియో కాల్ ప్రారంభిస్తుంది?",
            "options": ["వీడియో కెమెరా గుర్తు", "చెత్తబుట్ట గుర్తు", "పేపర్‌క్లిప్ గుర్తు", "గ్యాలరీ గుర్తు"],
            "explanation": "వీడియో కెమెరా గుర్తు వీడియో కాల్ చేస్తుంది; ఫోన్ గుర్తు వాయిస్ కాల్ చేస్తుంది.",
        },
        {
            "category": "వాట్సాప్ & వీడియో కాల్స్",
            "question": "తెలియని నంబర్ నుండి వాట్సాప్ బహుమతి లింక్ వస్తే ఏమి చేయాలి?",
            "options": [
                "వెంటనే లింక్ నొక్కాలి",
                "10 మంది కుటుంబ సభ్యులకు పంపాలి",
                "నొక్కకండి; సందేశాన్ని తొలగించి బ్లాక్ చేయండి",
                "బ్యాంక్ ఖాతా నంబర్ ఇవ్వాలి",
            ],
            "explanation": "బహుమతుల ఆశ చూపే అపరిచిత లింక్‌లను ఎప్పుడూ నొక్కకండి.",
        },
        {
            "category": "సురక్షిత డిజిటల్ చెల్లింపులు (UPI)",
            "question": "మీరు మీ రహస్య UPI PIN ఎప్పుడు ఎంటర్ చేయాలి?",
            "options": [
                "బంధువుల నుండి డబ్బు తీసుకునేటప్పుడు",
                "డబ్బు పంపేటప్పుడు లేదా మీ బ్యాలెన్స్ చూసేటప్పుడు మాత్రమే",
                "లాటరీ బహుమతి పొందడానికి",
                "మీ ఫోన్‌లో ఎప్పుడూ వద్దు",
            ],
            "explanation": "డబ్బు తీసుకోవడానికి ఎప్పుడూ UPI PIN అవసరం లేదు. PIN కొడితే డబ్బు బయటకు వెళ్తుంది.",
        },
        {
            "category": "సురక్షిత డిజిటల్ చెల్లింపులు (UPI)",
            "question": "దుకాణం QR కోడ్ స్కాన్ చేసిన తర్వాత PIN కొట్టే ముందు ఏమి చూడాలి?",
            "options": [
                "దుకాణం గోడ రంగు మాత్రమే",
                "ఫోన్ బ్యాటరీ మాత్రమే",
                "ఏమీ అవసరం లేదు",
                "స్క్రీన్‌పై దుకాణదారుడి పేరు మరియు సరియైన రూపాయల మొత్తం",
            ],
            "explanation": "PIN ఎంటర్ చేసే ముందు పేరు మరియు సరియైన మొత్తాన్ని ఎప్పుడూ సరిచూసుకోండి.",
        },
        {
            "category": "ఆన్‌లైన్ భద్రత & మోసాల నుండి రక్షణ",
            "question": "'నేను బ్యాంక్ నుండి, ఖాతా బ్లాక్ కాకుండా ఉండాలంటే 6 అంకెల OTP చెప్పండి' అంటే ఏమి చేయాలి?",
            "options": [
                "మర్యాదగా OTP చెప్పాలి",
                "వెంటనే కాల్ కట్ చేసి ఎప్పుడూ OTP చెప్పకూడదు",
                "డెబిట్ కార్డ్ ఫోటో పంపాలి",
                "AnyDesk ఇన్‌స్టాల్ చేయాలి",
            ],
            "explanation": "నిజమైన బ్యాంకులు ఎప్పుడూ OTP లేదా స్క్రీన్ షేరింగ్ యాప్స్ అడగవు.",
        },
        {
            "category": "ఆన్‌లైన్ భద్రత & మోసాల నుండి రక్షణ",
            "question": "సైబర్ లేదా ఆర్థిక మోసం జరిగితే భారతదేశంలో వెంటనే కాల్ చేయాల్సిన హెల్ప్‌లైన్ ఏది?",
            "options": ["5555", "9999", "1930", "1000"],
            "explanation": "1930 భారతదేశ జాతీయ సైబర్ క్రైమ్ హెల్ప్‌లైన్ నంబర్.",
        },
        {
            "category": "రోజువారీ ఉపయోగకరమైన సేవలు",
            "question": "వెబ్ చిరునామా చివరన ఏది ఉంటే అది అధికారిక భారత ప్రభుత్వ సైట్?",
            "options": [".free-prize.com", ".gov.in లేదా .nic.in", ".win-cash.xyz", ".random-link.top"],
            "explanation": "అధికారిక భారత ప్రభుత్వ పోర్టల్స్ .gov.in లేదా .nic.in తో ముగుస్తాయి.",
        },
        {
            "category": "రోజువారీ ఉపయోగకరమైన సేవలు",
            "question": "దగ్గరలోని మందుల దుకాణం లేదా క్లినిక్ వెతకడానికి Google Maps ఎలా సహాయపడుతుంది?",
            "options": [
                "శోధన మైక్రోఫోన్ నొక్కి 'Pharmacy near me' అని చెప్పండి",
                "లొకేషన్ మరియు Wi-Fi ఆఫ్ చేయండి",
                "Maps యాప్ తొలగించండి",
                "SMS ద్వారా PIN పంపండి",
            ],
            "explanation": "Google Maps వాయిస్ శోధన దగ్గరలోని దుకాణాలు మరియు దారిని చూపిస్తుంది.",
        },
        {
            "category": "ఇంటర్నెట్ శోధన & ఇమెయిల్ ప్రాథమికాలు",
            "question": "చిన్న కీబోర్డ్‌పై టైప్ చేయకుండా Google లో ఎలా వెతకవచ్చు?",
            "options": [
                "వాల్యూమ్ బటన్ 10 సార్లు నొక్కండి",
                "బ్రౌజర్ మూసివేయండి",
                "Google సెర్చ్ బార్‌లోని మైక్రోఫోన్ గుర్తు నొక్కి మాట్లాడండి",
                "ఫోన్ రీస్టార్ట్ చేయండి",
            ],
            "explanation": "మైక్రోఫోన్ గుర్తు నొక్కి మీ భాషలోనే మాట్లాడి వెతకవచ్చు.",
        },
        {
            "category": "ఇంటర్నెట్ శోధన & ఇమెయిల్ ప్రాథమికాలు",
            "question": "తెలియని వ్యక్తి నుండి 'బహుమతి రసీదు జతచేయబడింది' అని ఇమెయిల్ వస్తే ఏమి చేయాలి?",
            "options": [
                "ఫైల్ డౌన్‌లోడ్ చేసి తెరవాలి",
                "దానిని తెరవకండి; ఇమెయిల్‌ను సురక్షితంగా తొలగించండి",
                "స్నేహితులందరికీ పంపాలి",
                "పాస్‌వర్డ్‌తో రిప్లై ఇవ్వాలి",
            ],
            "explanation": "అపరిచితుల నుండి వచ్చే అటాచ్‌మెంట్‌లు ప్రమాదకరం కావచ్చు; తొలగించడం సురక్షితం.",
        },
    ],
    "ta": [
        {
            "category": "ஸ்மார்ட்போன் அடிப்படைகள்",
            "question": "தொடுதிரை ஸ்மார்ட்போனில் செயலிச் சின்னத்தை எப்படித் தட்ட வேண்டும்?",
            "options": [
                "நகத்தால் மிகக் கடுமையாக அழுத்த வேண்டும்",
                "விரல் நுனியால் லேசாக, மென்மையாகத் தட்ட வேண்டும்",
                "ஆறு முறை வேகமாகத் தட்ட வேண்டும்",
                "போனை அசைக்க வேண்டும்",
            ],
            "explanation": "தொடுதிரை மென்மையான தொடுதலுக்குப் பதிலளிக்கும்; கடுமையாக அழுத்தத் தேவையில்லை.",
        },
        {
            "category": "ஸ்மார்ட்போன் அடிப்படைகள்",
            "question": "எழுத்துகளைப் பெரிதாக்க போன் Settings-ல் எங்கே செல்ல வேண்டும்?",
            "options": ["கால்குலேட்டர்", "கேமரா", "Display / Font Size", "விமானப் பயன்முறை"],
            "explanation": "Settings-ல் Display -> Font Size மூலம் எழுத்துகளை எளிதாகப் பெரிதாக்கலாம்.",
        },
        {
            "category": "வாட்ஸ்அப் & வீடியோ அழைப்புகள்",
            "question": "வாட்ஸ்அப் உரையாடலின் மேலே எந்தச் சின்னம் நேருக்கு நேர் வீடியோ அழைப்பைத் தொடங்கும்?",
            "options": ["வீடியோ கேமரா சின்னம்", "குப்பைத் தொட்டி சின்னம்", "பேப்பர்கிளிப் சின்னம்", "கேலரி சின்னம்"],
            "explanation": "வீடியோ கேமரா சின்னம் வீடியோ அழைப்பையும், தொலைபேசி சின்னம் குரல் அழைப்பையும் தொடங்கும்.",
        },
        {
            "category": "வாட்ஸ்அப் & வீடியோ அழைப்புகள்",
            "question": "தெரியாத எண்ணிலிருந்து வாட்ஸ்அப் பரிசு இணைப்பு வந்தால் என்ன செய்ய வேண்டும்?",
            "options": [
                "உடனே இணைப்பைக் கிளிக் செய்ய வேண்டும்",
                "10 குடும்பத்தினருக்கு அனுப்ப வேண்டும்",
                "கிளிக் செய்யாதீர்கள்; அழித்து அந்த எண்ணைத் தடுக்கவும்",
                "வங்கிக் கணக்கு எண் அனுப்ப வேண்டும்",
            ],
            "explanation": "பரிசு ஆசை காட்டும் அந்நிய இணைப்புகளை எப்போதும் கிளிக் செய்யாதீர்கள்.",
        },
        {
            "category": "பாதுகாப்பான டிஜிட்டல் கட்டணம் (UPI)",
            "question": "உங்கள் ரகசிய UPI PIN-ஐ எப்போது உள்ளிட வேண்டும்?",
            "options": [
                "உறவினரிடமிருந்து பணம் பெறும்போது",
                "பணம் அனுப்பும்போது அல்லது இருப்பு பார்க்கும்போது மட்டுமே",
                "லாட்டரி பரிசு பெற",
                "உங்கள் போனில் எப்போதும் வேண்டாம்",
            ],
            "explanation": "பணம் பெற எப்போதும் UPI PIN தேவையில்லை. PIN உள்ளிட்டால் பணம் வெளியே செல்லும்.",
        },
        {
            "category": "பாதுகாப்பான டிஜிட்டல் கட்டணம் (UPI)",
            "question": "கடை QR குறியீட்டை ஸ்கேன் செய்த பின் PIN உள்ளிடும் முன் எதைச் சரிபார்க்க வேண்டும்?",
            "options": [
                "கடை சுவர் நிறம் மட்டும்",
                "போன் பேட்டரி மட்டும்",
                "ஒன்றுமில்லை",
                "திரையில் கடைக்காரர் பெயர் மற்றும் சரியான ரூபாய் தொகை",
            ],
            "explanation": "PIN உள்ளிடும் முன் பெறுநர் பெயர் மற்றும் தொகையை எப்போதும் சரிபார்க்கவும்.",
        },
        {
            "category": "இணையப் பாதுகாப்பு & மோசடி தடுப்புக் கவசம்",
            "question": "'வங்கியிலிருந்து பேசுகிறேன், கணக்கு முடங்காமல் இருக்க 6 இலக்க OTP சொல்லுங்கள்' என்றால் சரியான செயல் எது?",
            "options": [
                "மரியாதையாக OTP சொல்ல வேண்டும்",
                "உடனே அழைப்பைத் துண்டித்து எப்போதும் OTP பகிரக் கூடாது",
                "டெபிட் கார்டு படம் அனுப்ப வேண்டும்",
                "AnyDesk நிறுவ வேண்டும்",
            ],
            "explanation": "உண்மையான வங்கிகள் எப்போதும் OTP அல்லது திரை பகிர்வு செயலிகளைக் கேட்காது.",
        },
        {
            "category": "இணையப் பாதுகாப்பு & மோசடி தடுப்புக் கவசம்",
            "question": "சைபர் அல்லது பண மோசடி நடந்தால் இந்தியாவில் உடனே அழைக்க வேண்டிய உதவி எண் எது?",
            "options": ["5555", "9999", "1930", "1000"],
            "explanation": "1930 என்பது இந்தியாவின் தேசிய சைபர் குற்ற உதவி எண்ணாகும்.",
        },
        {
            "category": "தினசரி பயனுள்ள சேவைகள்",
            "question": "இணைய முகவரியின் முடிவில் எது இருந்தால் அது அதிகாரப்பூர்வ இந்திய அரசு தளம்?",
            "options": [".free-prize.com", ".gov.in அல்லது .nic.in", ".win-cash.xyz", ".random-link.top"],
            "explanation": "அதிகாரப்பூர்வ இந்திய அரசு இணையதளங்கள் .gov.in அல்லது .nic.in என முடியும்.",
        },
        {
            "category": "தினசரி பயனுள்ள சேவைகள்",
            "question": "அருகிலுள்ள மருந்தகம் அல்லது கிளினிக் கண்டறிய Google Maps எவ்வாறு உதவுகிறது?",
            "options": [
                "தேடல் மைக்ரோஃபோனைத் தட்டி 'Pharmacy near me' எனக் கூறவும்",
                "லொகேஷன் மற்றும் Wi-Fi அணைக்கவும்",
                "Maps செயலியை நீக்கவும்",
                "SMS மூலம் PIN அனுப்பவும்",
            ],
            "explanation": "Google Maps குரல் தேடல் அருகிலுள்ள இடங்களையும் வழியையும் காட்டும்.",
        },
        {
            "category": "இணையத் தேடல் & மின்னஞ்சல் அடிப்படைகள்",
            "question": "சிறிய விசைப்பலகையில் தட்டச்சு செய்யாமல் Google-ல் எவ்வாறு தேடலாம்?",
            "options": [
                "ஒலி பொத்தானை 10 முறை அழுத்தவும்",
                "உலாவியை மூடவும்",
                "Google தேடல் பெட்டியில் மைக்ரோஃபோன் சின்னத்தைத் தட்டிப் பேசவும்",
                "போனை மறுதொடக்கம் செய்யவும்",
            ],
            "explanation": "மைக்ரோஃபோன் சின்னத்தைத் தட்டி உங்கள் மொழியிலேயே பேசித் தேடலாம்.",
        },
        {
            "category": "இணையத் தேடல் & மின்னஞ்சல் அடிப்படைகள்",
            "question": "அறிமுகமில்லாதவரிடமிருந்து 'பரிசு ரசீது இணைக்கப்பட்டுள்ளது' என்ற மின்னஞ்சல் வந்தால் என்ன செய்ய வேண்டும்?",
            "options": [
                "கோப்பைப் பதிவிறக்கித் திறக்கவும்",
                "இணைப்பைத் திறக்காதீர்கள்; மின்னஞ்சலைப் பாதுகாப்பாக அழிக்கவும்",
                "அனைத்து நண்பர்களுக்கும் அனுப்பவும்",
                "கடவுச்சொல்லைப் பதிலளிக்கவும்",
            ],
            "explanation": "அந்நியர்களின் மின்னஞ்சல் இணைப்புகள் ஆபத்தானவை; அவற்றை அழிப்பதே பாதுகாப்பு.",
        },
    ],
    "ml": [
        {
            "category": "സ്മാർട്ട്‌ഫോൺ അടിസ്ഥാന പാഠങ്ങൾ",
            "question": "ടച്ച്സ്ക്രീൻ സ്മാർട്ട്‌ഫോണിൽ ഒരു ആപ്പ് ഐക്കൺ എങ്ങനെ തൊടണം?",
            "options": [
                "നഖം കൊണ്ട് വളരെ ബലമായി അമർത്തുക",
                "വിരൽത്തുമ്പ് കൊണ്ട് ലഘുവായും മൃദുവായും തൊടുക",
                "ആറ് തവണ വേഗത്തിൽ തട്ടുക",
                "ഫോൺ കുലുക്കുക",
            ],
            "explanation": "ടച്ച്സ്ക്രീൻ വിരലിന്റെ മൃദുസ്പർശനത്തോടാണ് പ്രതികരിക്കുന്നത്; ബലമായി അമർത്തേണ്ടതില്ല.",
        },
        {
            "category": "സ്മാർട്ട്‌ഫോൺ അടിസ്ഥാന പാഠങ്ങൾ",
            "question": "അക്ഷരങ്ങൾ വലുതാക്കാൻ ഫോൺ Settings-ൽ എവിടെയാണ് പോകേണ്ടത്?",
            "options": ["കാൽക്കുലേറ്റർ", "ക്യാമറ", "Display / Font Size", "എയർപ്ലെയിൻ മോഡ്"],
            "explanation": "Settings-ൽ Display -> Font Size വഴി അക്ഷരങ്ങൾ സൗകര്യപ്രദമായി വലുതാക്കാം.",
        },
        {
            "category": "വാട്ട്‌സ്ആപ്പ് & വീഡിയോ കോളുകൾ",
            "question": "വാട്ട്‌സ്ആപ്പ് ചാറ്റിന്റെ മുകളിൽ ഏത് ചിഹ്നമാണ് മുഖാമുഖം വീഡിയോ കോൾ തുടങ്ങുന്നത്?",
            "options": ["വീഡിയോ ക്യാമറ ചിഹ്നം", "ചവറ്റുകുട്ട ചിഹ്നം", "പേപ്പർക്ലിപ്പ് ചിഹ്നം", "ഗാലറി ചിഹ്നം"],
            "explanation": "വീഡിയോ ക്യാമറ ചിഹ്നം വീഡിയോ കോളും ഫോൺ ചിഹ്നം ശബ്ദ കോളും തുടങ്ങുന്നു.",
        },
        {
            "category": "വാട്ട്‌സ്ആപ്പ് & വീഡിയോ കോളുകൾ",
            "question": "അപരിചിത നമ്പറിൽ നിന്ന് വാട്ട്‌സ്ആപ്പ് സമ്മാന ലിങ്ക് വന്നാൽ എന്ത് ചെയ്യണം?",
            "options": [
                "ഉടൻ ലിങ്ക് ക്ലിക്ക് ചെയ്യുക",
                "10 കുടുംബാംഗങ്ങൾക്ക് അയക്കുക",
                "ക്ലിക്ക് ചെയ്യരുത്; സന്ദേശം ഡിലീറ്റ് ചെയ്ത് നമ്പർ ബ്ലോക്ക് ചെയ്യുക",
                "ബാങ്ക് അക്കൗണ്ട് നമ്പർ അയക്കുക",
            ],
            "explanation": "സമ്മാനങ്ങൾ വാഗ്ദാനം ചെയ്യുന്ന അപരിചിത ലിങ്കുകളിൽ ഒരിക്കലും ക്ലിക്ക് ചെയ്യരുത്.",
        },
        {
            "category": "സുരക്ഷിത ഡിജിറ്റൽ പേയ്‌മെന്റ് (UPI)",
            "question": "നിങ്ങളുടെ രഹസ്യ UPI PIN എപ്പോഴാണ് നൽകേണ്ടത്?",
            "options": [
                "ബന്ധുവിൽ നിന്ന് പണം ലഭിക്കുമ്പോൾ",
                "പണം അയക്കുമ്പോഴോ നിങ്ങളുടെ ബാലൻസ് പരിശോധിക്കുമ്പോഴോ മാത്രം",
                "ലോട്ടറി സമ്മാനം ലഭിക്കാൻ",
                "നിങ്ങളുടെ ഫോണിൽ ഒരിക്കലും വേണ്ട",
            ],
            "explanation": "പണം സ്വീകരിക്കാൻ ഒരിക്കലും UPI PIN നൽകേണ്ടതില്ല. PIN നൽകിയാൽ പണം പുറത്തേക്ക് പോകും.",
        },
        {
            "category": "സുരക്ഷിത ഡിജിറ്റൽ പേയ്‌മെന്റ് (UPI)",
            "question": "കടയിലെ QR കോഡ് സ്കാൻ ചെയ്ത ശേഷം PIN നൽകും മുമ്പ് എന്താണ് പരിശോധിക്കേണ്ടത്?",
            "options": [
                "കടയുടെ ചുവരിന്റെ നിറം മാത്രം",
                "ഫോൺ ബാറ്ററി മാത്രം",
                "ഒന്നും വേണ്ട",
                "സ്ക്രീനിലെ കടക്കാരന്റെ പേരും കൃത്യമായ രൂപ തുകയും",
            ],
            "explanation": "PIN നൽകും മുമ്പ് പേരും കൃത്യമായ തുകയും എപ്പോഴും ഉറപ്പുവരുത്തുക.",
        },
        {
            "category": "ഓൺലൈൻ സുരക്ഷയും തട്ടിപ്പ് പ്രതിരോധവും",
            "question": "'ഞാൻ ബാങ്കിൽ നിന്നാണ്, അക്കൗണ്ട് പൂട്ടാതിരിക്കാൻ 6 അക്ക OTP പറയൂ' എന്ന് പറഞ്ഞാൽ ശരിയായ നടപടി ഏതാണ്?",
            "options": [
                "മാന്യമായി OTP പറഞ്ഞു കൊടുക്കുക",
                "ഉടൻ ഫോൺ കട്ട് ചെയ്യുക, ഒരിക്കലും OTP പങ്കിടരുത്",
                "ഡെബിറ്റ് കാർഡ് ഫോട്ടോ അയക്കുക",
                "AnyDesk ഇൻസ്റ്റാൾ ചെയ്യുക",
            ],
            "explanation": "യഥാർത്ഥ ബാങ്കുകൾ ഒരിക്കലും OTP-യോ സ്ക്രീൻ ഷെയറിംഗ് ആപ്പുകളോ ആവശ്യപ്പെടില്ല.",
        },
        {
            "category": "ഓൺലൈൻ സുരക്ഷയും തട്ടിപ്പ് പ്രതിരോധവും",
            "question": "സൈബർ അല്ലെങ്കിൽ സാമ്പത്തിക തട്ടിപ്പ് നടന്നാൽ ഇന്ത്യയിൽ ഉടൻ വിളിക്കേണ്ട ഹെൽപ്പ്‌ലൈൻ നമ്പർ ഏതാണ്?",
            "options": ["5555", "9999", "1930", "1000"],
            "explanation": "1930 ഇന്ത്യയിലെ ദേശീയ സൈബർ ക്രൈം ഹെൽപ്പ്‌ലൈൻ നമ്പറാണ്.",
        },
        {
            "category": "ദൈനംദിന ഉപകാരപ്രദമായ സേവനങ്ങൾ",
            "question": "വെബ് വിലാസത്തിന്റെ അവസാനം എന്തുണ്ടെങ്കിൽ അത് ഔദ്യോഗിക ഇന്ത്യൻ സർക്കാർ വെബ്‌സൈറ്റാണ്?",
            "options": [".free-prize.com", ".gov.in അല്ലെങ്കിൽ .nic.in", ".win-cash.xyz", ".random-link.top"],
            "explanation": "ഔദ്യോഗിക ഇന്ത്യൻ സർക്കാർ പോർട്ടലുകൾ .gov.in അല്ലെങ്കിൽ .nic.in എന്നതിൽ അവസാനിക്കുന്നു.",
        },
        {
            "category": "ദൈനംദിന ഉപകാരപ്രദമായ സേവനങ്ങൾ",
            "question": "അടുത്തുള്ള മെഡിക്കൽ ഷോപ്പോ ക്ലിനിക്കോ കണ്ടെത്താൻ Google Maps എങ്ങനെ സഹായിക്കും?",
            "options": [
                "തിരയൽ മൈക്രോഫോൺ അമർത്തി 'Pharmacy near me' എന്ന് പറയുക",
                "ലൊക്കേഷനും Wi-Fi-യും ഓഫ് ചെയ്യുക",
                "Maps ആപ്പ് നീക്കം ചെയ്യുക",
                "SMS വഴി PIN അയക്കുക",
            ],
            "explanation": "Google Maps വോയ്‌സ് തിരയൽ അടുത്തുള്ള കടകളും വഴിയും കാണിച്ചുതരും.",
        },
        {
            "category": "ഇന്റർനെറ്റ് തിരയലും ഇമെയിൽ അടിസ്ഥാനവും",
            "question": "ചെറിയ കീബോർഡിൽ ടൈപ്പ് ചെയ്യാതെ Google-ൽ എങ്ങനെ തിരയാം?",
            "options": [
                "വോളിയം ബട്ടൺ 10 തവണ അമർത്തുക",
                "ബ്രൗസർ അടയ്ക്കുക",
                "Google തിരയൽ ബാറിലെ മൈക്രോഫോൺ ചിഹ്നം അമർത്തി സംസാരിക്കുക",
                "ഫോൺ റീസ്റ്റാർട്ട് ചെയ്യുക",
            ],
            "explanation": "മൈക്രോഫോൺ ചിഹ്നം അമർത്തി നിങ്ങളുടെ ഭാഷയിൽ സംസാരിച്ച് തിരയാവുന്നതാണ്.",
        },
        {
            "category": "ഇന്റർനെറ്റ് തിരയലും ഇമെയിൽ അടിസ്ഥാനവും",
            "question": "അപരിചിതനിൽ നിന്ന് 'സമ്മാന രസീത് അറ്റാച്ച് ചെയ്തിട്ടുണ്ട്' എന്ന ഇമെയിൽ വന്നാൽ എന്ത് ചെയ്യണം?",
            "options": [
                "ഫയൽ ഡൗൺലോഡ് ചെയ്ത് തുറക്കുക",
                "അറ്റാച്ച്മെന്റ് തുറക്കരുത്; ഇമെയിൽ സുരക്ഷിതമായി ഡിലീറ്റ് ചെയ്യുക",
                "എല്ലാ സുഹൃത്തുക്കൾക്കും അയക്കുക",
                "പാസ്‌വേഡ് മറുപടിയായി അയക്കുക",
            ],
            "explanation": "അപരിചിതരുടെ ഇമെയിൽ അറ്റാച്ച്മെന്റുകൾ അപകടകരമാകാം; ഡിലീറ്റ് ചെയ്യുന്നതാണ് സുരക്ഷിതം.",
        },
    ],
}


def get_assessment_questions(lang_code="en"):
    """Return all 17 assessment questions across all 11 courses localized into the selected language."""
    lang = normalize_language(lang_code)
    texts = ASSESSMENT_TEXTS[lang] + EXPANDED_ASSESSMENT_TEXTS[lang]
    questions = []
    for idx, meta in enumerate(ASSESSMENT_STRUCTURE):
        t = texts[idx]
        questions.append(
            {
                "id": meta["id"],
                "category_slug": meta["category_slug"],
                "category": t["category"],
                "question": t["question"],
                "options": t["options"],
                "correct_index": meta["correct_index"],
                "explanation": t["explanation"],
            }
        )
    return questions
