"""English (en) curriculum and glossary data."""

CURRICULUM = {
    "daily_tips": [
        "Never share a 4-digit or 6-digit OTP sent by SMS with anyone calling on the phone—even if they say they are from your bank.",
        "You NEVER need to enter your UPI PIN to receive money or claim a refund. PIN is only for sending money.",
        "If a message says 'Your electricity or SIM card will stop tonight', pause and verify with your official paper bill or family.",
        "Want bigger text on WhatsApp or your phone? Use the A+ button at the top of the screen anytime!",
        "Never install screen-sharing apps like AnyDesk or TeamViewer if a stranger on the phone asks you to.",
    ],
    "modules": {
        "smartphone-basics": {
            "title": "Smartphone Basics",
            "subtitle": "Learn how to touch, zoom, adjust volume, connect to Wi-Fi, and make text easy to read.",
        },
        "whatsapp-calling": {
            "title": "Calling and Messaging",
            "subtitle": "Send messages, record voice notes, share family photos, and make clear WhatsApp video calls.",
        },
        "upi-payments": {
            "title": "Digital Payments",
            "subtitle": "Understand QR codes, check your balance safely, and learn the golden rules of UPI PIN.",
        },
        "online-safety": {
            "title": "Online Safety",
            "subtitle": "Spot fake messages, protect your OTP, block strangers, and stay safe from phone scams.",
        },
        "essential-services": {
            "title": "Government Digital Services",
            "subtitle": "Use DigiLocker, official .gov.in portals, and Google Maps for everyday helpful services.",
        },
        "internet-communication": {
            "title": "Internet Essentials",
            "subtitle": "Search safely with Google Voice, read emails carefully, and avoid suspicious attachments.",
        },
    },
    "lessons": {
        "touch-and-buttons": {
            "title": "Understanding Touch, Volume & Screen Brightness",
            "summary": "Master gentle tapping, scrolling, and the side buttons on any smartphone.",
            "steps": [
                {
                    "title": "Gentle Tap vs. Long Press",
                    "body": "A smartphone screen responds to the warmth of your fingertip. You do not need to press hard. A quick, light tap opens an app or button. Holding your finger down for 2 seconds (Long Press) shows extra options.",
                    "tip": "Keep your finger flat and dry when tapping. Pressing too hard does not make it faster.",
                    "simulator_prompt": "Try the practice phone on the right: tap the Volume Up button or Wi-Fi button to see how easy it is!",
                },
                {
                    "title": "Scrolling Up and Down",
                    "body": "To read further down a page, place your finger near the bottom of the screen and gently slide it upward, just like pushing a piece of paper up on a table. To go back up, slide your finger downward.",
                    "tip": "Move slowly so your eyes can follow the text comfortably.",
                    "simulator_prompt": "Use the practice phone controls to adjust Text Size so reading feels effortless.",
                },
                {
                    "title": "Side Buttons Explained",
                    "body": "Look at the edge of your phone. The longer button controls Volume (top half makes sound louder, bottom half makes it quieter). The shorter button locks or wakes up your screen.",
                    "tip": "If your screen goes black during a pause, press the short Power button once to wake it up.",
                    "simulator_prompt": "Practice toggling Wi-Fi and adjusting Volume on the sample phone.",
                },
            ],
            "quiz": [
                {
                    "question": "How should you tap an app icon on a smartphone?",
                    "options": [
                        "Press as hard as possible with your fingernail",
                        "Give a light, gentle tap with the pad of your fingertip",
                        "Tap five times very fast",
                    ],
                    "explanation": "Touchscreens sense light contact from your fingertip pad. A gentle single tap works best!",
                },
                {
                    "question": "What happens if your screen goes dark while you are resting?",
                    "options": [
                        "The phone is broken permanently",
                        "It went to sleep to save battery; press the side Power button once to wake it",
                        "All your photos were deleted",
                    ],
                    "explanation": "Phones dim and sleep automatically to save battery. One short press on the Power button wakes it right up.",
                },
            ],
        },
        "wifi-and-large-text": {
            "title": "Connecting to Home Wi-Fi & Making Text Bigger",
            "summary": "Connect safely to Wi-Fi at home and make every word on your phone comfortable to read.",
            "steps": [
                {
                    "title": "What is Wi-Fi?",
                    "body": "Wi-Fi is wireless internet inside your home or a relative's house. Using home Wi-Fi saves your mobile data pack and makes video calls clearer.",
                    "tip": "Look for the fan-shaped Wi-Fi symbol in your Quick Settings when you swipe down from the top of the screen.",
                    "simulator_prompt": "Tap the Wi-Fi button on the practice phone to turn it ON and connect.",
                },
                {
                    "title": "Entering a Wi-Fi Password Safely",
                    "body": "When you tap your home Wi-Fi name for the first time, it asks for a password. Ask a trusted family member for the router password. You only need to type it once—the phone remembers it next time!",
                    "tip": "Tap the little 'Eye' icon next to the password box so you can clearly see the letters you are typing.",
                    "simulator_prompt": "Check that Wi-Fi shows 'Connected' in green on the practice screen.",
                },
                {
                    "title": "Making Phone Text Bigger",
                    "body": "You never have to squint! Open Settings (the gear icon), tap 'Display', and choose 'Font Size'. Slide it to Large or Extra Large so messages and buttons are easy to read.",
                    "tip": "You can also change text size right here in Digital Saathi using the A+ button at the top!",
                    "simulator_prompt": "Try the Make Sample Text Bigger button inside the practice phone screen.",
                },
            ],
            "quiz": [
                {
                    "question": "Which icon represents Settings on almost every smartphone?",
                    "options": [
                        "A gear or cogwheel icon",
                        "A shopping cart icon",
                        "A trash can icon",
                    ],
                    "explanation": "The gear/cogwheel icon always opens Settings, where you can enlarge text and check Wi-Fi.",
                },
                {
                    "question": "Do you need to enter your home Wi-Fi password every single day?",
                    "options": [
                        "Yes, every hour",
                        "No, your phone remembers it after the first time",
                        "Yes, every time you unlock the screen",
                    ],
                    "explanation": "Once connected, your phone remembers your trusted home Wi-Fi automatically.",
                },
            ],
        },
        "whatsapp-calls-and-voice": {
            "title": "Making Voice & Video Calls on WhatsApp",
            "summary": "See your children and grandchildren face-to-face on video calls and send easy voice messages.",
            "steps": [
                {
                    "title": "Opening a Family Chat",
                    "body": "Tap the green WhatsApp icon. You will see a list of people you talked to recently. Tap a family member's name to open their chat screen.",
                    "tip": "If you do not see someone, tap the green message button at the bottom-right to search your saved contacts.",
                    "simulator_prompt": "Try the WhatsApp Practice Phone: tap a quick reply or start a pretend video call!",
                },
                {
                    "title": "Phone Icon vs. Video Camera Icon",
                    "body": "At the top-right of the chat screen, there are two buttons. The Video Camera icon starts a face-to-face Video Call. The Telephone icon starts a regular Voice Call without video.",
                    "tip": "Hold the phone slightly away from your face during a video call so your loved ones can see your whole smile.",
                    "simulator_prompt": "Tap the Video Call button on the practice phone to see what a call screen looks like.",
                },
                {
                    "title": "Sending a Voice Message Instead of Typing",
                    "body": "If typing small letters feels tiring, use the Microphone button at the bottom-right! Press and hold the microphone, speak clearly ('Hello, I reached home safely'), and lift your finger to send.",
                    "tip": "If you make a mistake while holding, slide your finger to the left toward 'Cancel' before lifting.",
                    "simulator_prompt": "Click 'Send Voice Note' on the practice phone to test sending a friendly voice clip.",
                },
            ],
            "quiz": [
                {
                    "question": "What is the easiest way to send a message without typing on the small keyboard?",
                    "options": [
                        "Turn off the phone",
                        "Hold the Microphone button to record a voice message",
                        "Delete the app",
                    ],
                    "explanation": "Holding the Microphone icon lets you speak naturally instead of typing.",
                },
                {
                    "question": "Which icon at the top of a WhatsApp chat starts a face-to-face Video Call?",
                    "options": [
                        "The Video Camera icon",
                        "The Paperclip icon",
                        "The Magnifying Glass icon",
                    ],
                    "explanation": "The Video Camera icon starts a video call; the Phone handset icon starts an audio-only call.",
                },
            ],
        },
        "sharing-photos-and-blocking": {
            "title": "Sharing Photos & Handling Unknown Messages",
            "summary": "Send photos to family safely and ignore or block messages from strangers.",
            "steps": [
                {
                    "title": "Sending a Photo Safely",
                    "body": "Inside your family chat, tap the Camera or Paperclip icon near the bottom box. Select 'Gallery', tap the photo you want to share, and tap the green Send arrow.",
                    "tip": "Always double-check the person's name at the top before tapping Send so photos go to the right person.",
                    "simulator_prompt": "Use the 'Send Greeting' button in the practice chat to see your message appear.",
                },
                {
                    "title": "Forwarding Carefully (Avoid Rumors)",
                    "body": "If a message says 'Forwarded many times' or asks you to send it to 10 people for good luck or free gifts, DO NOT forward it. Many viral forwards contain false health advice or scam links.",
                    "tip": "When unsure about a health or bank message, ask your family or check with a trusted source first.",
                    "simulator_prompt": "Practice spotting safe vs suspicious messages in our Scam Shield tool too.",
                },
                {
                    "title": "Blocking Unknown Numbers",
                    "body": "If a stranger keeps messaging or calling you on WhatsApp, tap their number at the top of the chat, scroll down, and tap 'Block'. They will no longer be able to call or message you.",
                    "tip": "Blocking someone is completely private and keeps your phone peaceful.",
                    "simulator_prompt": "Review the chat header in the simulator to see where contact options live.",
                },
            ],
            "quiz": [
                {
                    "question": "A stranger sends a WhatsApp message offering a free prize if you click a link. What should you do?",
                    "options": [
                        "Click the link immediately",
                        "Forward it to all family groups",
                        "Do not click the link; delete or block the unknown number",
                    ],
                    "explanation": "Never click links from strangers offering free prizes. Blocking the sender keeps you safe.",
                },
            ],
        },
        "upi-golden-rules": {
            "title": "Understanding UPI & The Golden PIN Rules",
            "summary": "Learn how UPI works in simple terms and the #1 rule that protects your bank money.",
            "steps": [
                {
                    "title": "What is UPI?",
                    "body": "UPI (Unified Payments Interface) lets you pay shops, utility bills, or family directly from your bank account using apps like BHIM, Google Pay, or PhonePe—without carrying cash.",
                    "tip": "Think of UPI like writing a quick digital cheque that only you can sign with your secret PIN.",
                    "simulator_prompt": "Try our safe Practice UPI Screen on the right—no real money is ever used here!",
                },
                {
                    "title": "Golden Rule: PIN is ONLY for Sending Money",
                    "body": "Remember this forever: You NEVER need to enter your UPI PIN to RECEIVE money! If someone says 'Enter your PIN to get a refund or prize', it is 100% a scam trying to take money out of your account.",
                    "tip": "Receiving money happens automatically. Entering your PIN ALWAYS takes money OUT.",
                    "simulator_prompt": "Test the 'Receive vs Pay' safety check inside the practice UPI trainer.",
                },
                {
                    "title": "Checking Amount & Shop Name Before Paying",
                    "body": "When scanning a shopkeeper's QR code, always check TWO things before entering your PIN: 1) Does the shop name on screen match the real shop? 2) Is the Rupee amount correct (e.g., ₹150, not ₹1500)?",
                    "tip": "Take your time. Never rush just because someone behind you is waiting.",
                    "simulator_prompt": "Try verifying the shop name and amount in the practice QR payment box.",
                },
            ],
            "quiz": [
                {
                    "question": "Someone calls saying they sent you ₹2,000 by mistake and asks you to enter your UPI PIN to receive/accept it. Is this safe?",
                    "options": [
                        "Yes, enter the PIN quickly",
                        "NO! You NEVER enter a UPI PIN to receive money",
                        "Share your PIN over the phone with them",
                    ],
                    "explanation": "Entering your UPI PIN always SENDS money out. You never enter a PIN to receive money.",
                },
                {
                    "question": "Before typing your UPI PIN at a grocery shop, what should you check?",
                    "options": [
                        "Only the time of day",
                        "The shopkeeper's name on screen and the exact Rupee amount",
                        "Nothing, just type fast",
                    ],
                    "explanation": "Always verify both the receiver's name and the exact Rupee amount before entering your PIN.",
                },
            ],
        },
        "otp-and-scam-calls": {
            "title": "Protecting Your OTP & Spotting Fake Calls",
            "summary": "Recognize common bank, KYC, and parcel scams before they can trick you.",
            "steps": [
                {
                    "title": "What is an OTP (One-Time Password)?",
                    "body": "An OTP is a temporary 4-digit or 6-digit secret number sent to your phone by SMS. It works like a one-time house key for your bank or government account. NEVER read an OTP aloud to anyone on the phone.",
                    "tip": "Real bank employees, police, and electricity boards NEVER ask for your OTP over the phone.",
                    "simulator_prompt": "Try testing sample suspicious messages in the Scam Detector on the right!",
                },
                {
                    "title": "Beware of Urgency & Fear",
                    "body": "Scammers try to scare you with urgent messages like: 'Your bank account will be blocked in 2 hours!', 'Your electricity will be cut tonight!', or 'Update KYC right now!'. Pause, take a deep breath, and do not click the link.",
                    "tip": "If you are worried about your bank or electricity bill, call the official number printed on your passbook or paper bill—never the number inside an SMS.",
                    "simulator_prompt": "Click one of the sample SMS cards to see why it is safe or dangerous.",
                },
                {
                    "title": "Never Install 'Screen Sharing' Apps for Strangers",
                    "body": "If a caller asks you to download an app like AnyDesk, TeamViewer, or QuickSupport to 'fix' a problem or 'verify' your pension, hang up immediately. Those apps let strangers see and control your phone!",
                    "tip": "Only let trusted family members help you with phone settings in person.",
                    "simulator_prompt": "Remember: Cyber Crime Helpline in India is 1930 if someone ever tricks you.",
                },
            ],
            "quiz": [
                {
                    "question": "A caller says 'I am calling from your bank. Tell me the 6-digit OTP on your phone or your card will stop working.' What should you do?",
                    "options": [
                        "Read the OTP politely",
                        "Hang up immediately and never share the OTP",
                        "Send a screenshot of the SMS",
                    ],
                    "explanation": "Banks NEVER ask for your OTP. Hanging up immediately protects your savings.",
                },
                {
                    "question": "If you receive an SMS saying your electricity will be cut tonight unless you click a link, what is the safest action?",
                    "options": [
                        "Click the link and pay immediately",
                        "Ignore the link and check your bill on your official electricity office number or paper bill",
                        "Share your debit card number on the link",
                    ],
                    "explanation": "Fake urgency SMS links are a very common scam. Always verify through official paper bills or offices.",
                },
            ],
        },
        "maps-and-documents": {
            "title": "Using Google Maps & Keeping Documents Handy",
            "summary": "Find nearby clinics or pharmacies with Maps and understand DigiLocker safely.",
            "steps": [
                {
                    "title": "Finding Nearby Places with Google Maps",
                    "body": "Open the colorful pin icon (Google Maps). Tap the microphone inside the search box and say 'Pharmacy near me' or 'Hospital near me'. Maps will show nearby places, distance, and whether they are open now.",
                    "tip": "You can tap 'Directions' and then 'Start' to hear spoken turn-by-turn walking or driving directions.",
                    "simulator_prompt": "Try tapping a quick service search on the practice screen!",
                },
                {
                    "title": "Saving Important Numbers & Health Info",
                    "body": "Save your doctor's clinic, nearest pharmacy, and two family emergency contacts with clear names like 'Dr. Sharma Clinic' or 'Son - Emergency'. Adding 'ICE' (In Case of Emergency) helps others assist you quickly.",
                    "tip": "Practice calling a saved contact once so you feel confident finding their name.",
                    "simulator_prompt": "Test looking up an emergency helpline or medical search in the practice card.",
                },
                {
                    "title": "Official Government Portals & DigiLocker",
                    "body": "Official government websites in India usually end in '.gov.in' or '.nic.in'. DigiLocker is an official app where you can safely keep digital copies of your Aadhaar, PAN, or driving license without carrying paper folders everywhere.",
                    "tip": "Ask a family member to help set up DigiLocker once, and never share your DigiLocker PIN.",
                    "simulator_prompt": "Look for '.gov.in' at the end of web addresses to confirm a government site is genuine.",
                },
            ],
            "quiz": [
                {
                    "question": "How can you check if an Indian government website is genuine?",
                    "options": [
                        "It has lots of flashing prize banners",
                        "Its web address usually ends with .gov.in or .nic.in",
                        "It asks for your ATM PIN on WhatsApp",
                    ],
                    "explanation": "Official Indian government portals use .gov.in or .nic.in domains.",
                },
            ],
        },
        "search-and-email": {
            "title": "Using Google Search & Safe Email Basics",
            "summary": "Ask Google questions by voice and read emails safely without opening risky attachments.",
            "steps": [
                {
                    "title": "Searching Safely with Your Voice",
                    "body": "You do not need to type long questions in Google! Tap the colorful microphone icon inside the Google search bar and ask naturally, like 'Weather today' or 'Nearest railway station'.",
                    "tip": "Look for websites you recognize at the top, and skip links marked 'Sponsored' when looking for official services.",
                    "simulator_prompt": "Use the practice phone on the right to try safe everyday searches!",
                },
                {
                    "title": "Understanding Your Email Inbox",
                    "body": "Email works like digital postal mail. Your Inbox holds messages from banks, doctors, or airlines. Each email shows who sent it and a short Subject line telling you what it is about.",
                    "tip": "Always check the sender's real email address—not just the display name—before trusting an email.",
                    "simulator_prompt": "Practice spotting safe notifications vs suspicious messages.",
                },
                {
                    "title": "Never Open Unknown Attachments",
                    "body": "If an unexpected email says 'Your prize receipt is attached' or asks you to download a file from a stranger, do not open it. Delete the email or ask a trusted family member.",
                    "tip": "Official banks never ask for your password or OTP by email.",
                    "simulator_prompt": "Test checking messages calmly before clicking anything.",
                },
            ],
            "quiz": [
                {
                    "question": "How can you search on Google without typing small letters?",
                    "options": [
                        "Tap the microphone icon in the search bar and speak your question",
                        "Turn off Wi-Fi",
                        "Share your bank password",
                    ],
                    "explanation": "Tapping the microphone icon lets you speak your search naturally in your own language.",
                },
                {
                    "question": "What should you do if an unknown sender emails an unexpected file attachment promising a prize?",
                    "options": [
                        "Download and open it immediately",
                        "Do not open it; delete the email safely",
                        "Reply with your ATM PIN",
                    ],
                    "explanation": "Unknown attachments can harm your device or steal details. Deleting them keeps you safe.",
                },
            ],
        },
    },
    "glossary": [
        {
            "key": "OTP (One-Time Password)",
            "term": "OTP (One-Time Password)",
            "simple_meaning": "A temporary 4 or 6 digit secret code sent to your phone by SMS to prove it is really you.",
            "real_life_example": "Like a one-time locker key. Never tell your OTP to anyone on a phone call.",
        },
        {
            "key": "Wi-Fi",
            "term": "Wi-Fi",
            "simple_meaning": "Wireless internet connection inside a home, clinic, or office that connects your phone without cables.",
            "real_life_example": "Using home Wi-Fi lets you make clear video calls without using up your mobile SIM data.",
        },
        {
            "key": "QR Code",
            "term": "QR Code",
            "simple_meaning": "A square black-and-white patterned box that your phone camera scans to open a payment or website.",
            "real_life_example": "At a vegetable shop, scanning the shop's QR code fills in the shop name automatically.",
        },
        {
            "key": "UPI PIN",
            "term": "UPI PIN",
            "simple_meaning": "A secret 4 or 6 digit number you choose to approve sending money from your bank account.",
            "real_life_example": "You ONLY enter your UPI PIN when paying money out—never to receive money.",
        },
        {
            "key": "App (Application)",
            "term": "App (Application)",
            "simple_meaning": "A helpful tool installed on your phone, shown as a small picture button on your home screen.",
            "real_life_example": "WhatsApp, Camera, Calculator, and Google Maps are all apps.",
        },
        {
            "key": "Link (Web Link)",
            "term": "Link (Web Link)",
            "simple_meaning": "Blue or underlined text that takes you to a website when you tap it.",
            "real_life_example": "Only tap links sent by people you know and trust, never from unknown prize messages.",
        },
    ],
}
