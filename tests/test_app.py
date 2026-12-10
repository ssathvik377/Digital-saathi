"""Comprehensive end-to-end tests for redesigned Digital Saathi."""

from html import escape
import os
import re
import sqlite3
import tempfile
import unittest

from app import create_app
from i18n import get_curriculum, get_ui
from i18n.assessment import ASSESSMENT_STRUCTURE


class DigitalSaathiRedesignTestCase(unittest.TestCase):
    """Verify auth-first entry flow, combined Login/Register, main app, admin isolation, and 6 languages."""

    def setUp(self):
        self.db_fd, self.db_path = tempfile.mkstemp(suffix=".db")
        self.app = create_app({"TESTING": True, "DATABASE": self.db_path})
        self.client = self.app.test_client()

    def tearDown(self):
        os.close(self.db_fd)
        if os.path.exists(self.db_path):
            os.remove(self.db_path)

    def _get_csrf(self, path="/"):
        html = self.client.get(path).get_data(as_text=True)
        match = re.search(r'<meta name="csrf-token" content="([^"]+)"', html)
        self.assertIsNotNone(match, f"Missing CSRF meta token on {path}")
        return match.group(1)

    def _api_post(self, url, payload):
        token = self._get_csrf("/")
        return self.client.post(url, json=payload, headers={"X-CSRFToken": token})

    def _register_and_login(self, name="Ramesh Kulkarni", email="ramesh@example.com", password="password123", lang="en"):
        csrf = self._get_csrf("/register")
        reg_res = self.client.post(
            "/register",
            data={
                "_csrf_token": csrf,
                "full_name": name,
                "email": email,
                "mobile": "9876543210",
                "password": password,
                "confirm_password": password,
                "preferred_language": lang,
            },
            follow_redirects=False,
        )
        self.assertEqual(reg_res.status_code, 302)
        self.assertIn("/login", reg_res.headers["Location"])

        csrf_login = self._get_csrf("/login")
        login_res = self.client.post(
            "/login",
            data={
                "_csrf_token": csrf_login,
                "email": email,
                "password": password,
                "remember_me": "on",
            },
            follow_redirects=False,
        )
        self.assertEqual(login_res.status_code, 302)
        self.assertEqual(login_res.headers["Location"], "/")

    def test_1_first_visit_shows_auth_gateway_and_protects_all_app_routes(self):
        res = self.client.get("/")
        self.assertEqual(res.status_code, 200)
        html = res.get_data(as_text=True)
        self.assertIn("Making Technology Simple for Everyone.", html)
        self.assertIn("Your Digital Journey Starts Here!", html)
        self.assertIn("Discover the digital world with confidence. Learn smartphone skills, explore the internet and stay safe online.", html)
        self.assertIn("LOGIN", html)
        self.assertIn("CREATE ACCOUNT", html)
        self.assertIn("Create Account", html)
        self.assertIn("tab-btn-login", html)
        self.assertIn("tab-btn-register", html)
        self.assertNotIn("hero-stage", html)
        for native in ["English", "ಕನ್ನಡ", "हिन्दी", "తెలుగు", "தமிழ்", "മലയാളം"]:
            self.assertIn(native, html)

        # Verify 6-language translation & validation messages on the First Screen
        for lang_code in ["en", "kn", "hi", "te", "ta", "ml"]:
            self.client.get(f"/set-language/{lang_code}")
            lang_html = self.client.get("/").get_data(as_text=True)
            lang_ui = get_ui(lang_code)
            self.assertIn(escape(lang_ui["auth_tagline"]), lang_html)
            self.assertIn(escape(lang_ui["auth_welcome_title"]), lang_html)
            bad_reg = self.client.post(
                "/register",
                data={
                    "_csrf_token": self._get_csrf("/register"),
                    "full_name": "Test User",
                    "email": "bad-email",
                    "password": "password1",
                    "confirm_password": "password2",
                    "preferred_language": lang_code,
                },
            ).get_data(as_text=True)
            self.assertIn(escape(lang_ui["err_email_invalid"]), bad_reg)
            self.assertIn(escape(lang_ui["err_password_mismatch"]), bad_reg)
        self.client.get("/set-language/en")

        protected_pages = [
            "/dashboard",
            "/lessons",
            "/voice",
            "/module/smartphone-basics",
            "/lesson/touch-and-buttons",
            "/practice",
            "/progress",
            "/profile",
            "/help",
            "/glossary",
            "/assessment",
            "/certificate/download",
        ]
        for path in protected_pages:
            r = self.client.get(path, follow_redirects=False)
            self.assertEqual(r.status_code, 302, f"Route was not protected: {path}")
            self.assertIn("/login", r.headers["Location"])

        for api_path in ["/api/progress/lesson", "/api/progress/quiz", "/api/assessment/submit", "/api/scam-check"]:
            r = self._api_post(api_path, {})
            self.assertEqual(r.status_code, 401, f"API was not protected: {api_path}")

        self.assertEqual(self.client.get("/verify").status_code, 200)

    def test_2_registration_login_logout_redirect_rules_and_homepage(self):
        self._register_and_login(name="Meena Nair", email="meena@example.com", password="secret99", lang="en")

        # Duplicate email registration check & incorrect password check while unauthenticated
        self.client.post("/logout", data={"_csrf_token": self._get_csrf("/")})
        dup_res = self.client.post(
            "/register",
            data={
                "_csrf_token": self._get_csrf("/register"),
                "full_name": "Duplicate Meena",
                "email": "meena@example.com",
                "password": "secret99",
                "confirm_password": "secret99",
                "preferred_language": "en",
            },
        )
        self.assertIn("already registered", dup_res.get_data(as_text=True))

        bad_login = self.client.post(
            "/login",
            data={"_csrf_token": self._get_csrf("/login"), "email": "meena@example.com", "password": "wrongpassword"},
        )
        self.assertIn("Incorrect email address or password", bad_login.get_data(as_text=True))

        # Re-login to verify authenticated routing
        login_again = self.client.post(
            "/login",
            data={"_csrf_token": self._get_csrf("/login"), "email": "meena@example.com", "password": "secret99"},
            follow_redirects=False,
        )
        self.assertEqual(login_again.status_code, 302)
        self.assertEqual(login_again.headers["Location"], "/")

        home_res = self.client.get("/")
        self.assertEqual(home_res.status_code, 200)
        home_html = home_res.get_data(as_text=True)
        self.assertIn("Namaste! Welcome to Digital Saathi", home_html)
        self.assertIn("Discover the digital world with confidence. Learn smartphone skills, explore the internet, and stay safe online.", home_html)
        self.assertIn("Meena Nair", home_html)
        for cat in [
            "Smartphone Basics",
            "Calling and Messaging",
            "Internet Essentials",
            "Digital Payments",
            "Online Safety",
            "Government Digital Services",
            "Digital Health Services",
            "Online Shopping &amp; Delivery",
            "Maps &amp; Navigation",
            "Digital Documents &amp; Cloud Storage",
            "Digital Learning &amp; Entertainment",
        ]:
            self.assertIn(cat, home_html)

        dash_html = self.client.get("/dashboard").get_data(as_text=True)
        self.assertIn("Digital Health Services", dash_html)
        self.assertIn("Digital Learning &amp; Entertainment", dash_html)

        new_lesson_res = self.client.get("/lesson/online-doctor-booking")
        self.assertEqual(new_lesson_res.status_code, 200)
        self.assertIn("step-illustration-box", new_lesson_res.get_data(as_text=True))

        voice_health = self._api_post("/api/voice-intent", {"transcript": "doctor health", "voice_language": "en"}).get_json()
        self.assertEqual(voice_health["action"]["url"], "/module/digital-health-services")

        voice_res = self.client.get("/voice")
        self.assertEqual(voice_res.status_code, 200)
        self.assertIn("page-mic-btn", voice_res.get_data(as_text=True))

        lesson_res = self.client.get("/lesson/touch-and-buttons")
        self.assertEqual(lesson_res.status_code, 200)
        self.assertIn("mark-lesson-complete-btn", lesson_res.get_data(as_text=True))

        self.assertEqual(self.client.get("/login", follow_redirects=False).headers["Location"], "/")
        self.assertEqual(self.client.get("/register", follow_redirects=False).headers["Location"], "/")

        prof_res = self.client.get("/profile")
        self.assertEqual(prof_res.status_code, 200)
        self.assertIn("meena@example.com", prof_res.get_data(as_text=True))
        self.client.post(
            "/profile",
            data={"_csrf_token": self._get_csrf("/profile"), "full_name": "Meena S. Nair", "mobile": "9123456789", "preferred_language": "ml"},
        )
        updated_prof = self.client.get("/profile").get_data(as_text=True)
        self.assertIn("Meena S. Nair", updated_prof)
        self.assertIn('<html lang="ml">', updated_prof)

        self.assertEqual(self.client.get("/help").status_code, 200)

        logout_res = self.client.post("/logout", data={"_csrf_token": self._get_csrf("/")}, follow_redirects=False)
        self.assertEqual(logout_res.status_code, 302)
        self.assertIn("/login", logout_res.headers["Location"])
        self.assertEqual(self.client.get("/progress", follow_redirects=False).status_code, 302)

    def test_3_separate_admin_authentication_and_isolation(self):
        self._register_and_login(name="Learner One", email="learner1@example.com", password="password123", lang="en")

        r = self.client.get("/admin/", follow_redirects=False)
        self.assertEqual(r.status_code, 302)
        self.assertIn("/admin/login", r.headers["Location"])

        bad_admin = self.client.post(
            "/admin/login",
            data={"_csrf_token": self._get_csrf("/admin/login"), "email": "learner1@example.com", "password": "password123"},
        )
        self.assertIn("Invalid administrator", bad_admin.get_data(as_text=True))

        self.client.post("/logout", data={"_csrf_token": self._get_csrf("/")})
        ok_admin = self.client.post(
            "/admin/login",
            data={"_csrf_token": self._get_csrf("/admin/login"), "email": "admin@digitalsaathi.org", "password": "Admin@Saathi2026"},
            follow_redirects=True,
        )
        self.assertEqual(ok_admin.status_code, 200)
        self.assertIn("Administrator Dashboard", ok_admin.get_data(as_text=True))
        self.assertIn("learner1@example.com", ok_admin.get_data(as_text=True))

        self.assertEqual(self.client.get("/profile", follow_redirects=False).status_code, 302)

    def test_4_progress_assessment_eligibility_pdf_and_verification(self):
        self._register_and_login(name="Anand Rao", email="anand@example.com", lang="en")

        conn = sqlite3.connect(self.db_path)
        mod_count = conn.execute("SELECT COUNT(*) FROM modules").fetchone()[0]
        lesson_ids = [r[0] for r in conn.execute("SELECT id FROM lessons ORDER BY id").fetchall()]
        conn.close()
        self.assertEqual(mod_count, 11)
        self.assertEqual(len(lesson_ids), 18)
        self.assertEqual(len(ASSESSMENT_STRUCTURE), 17)
        for lid in lesson_ids:
            self._api_post("/api/progress/lesson", {"lesson_id": lid, "completed": True, "last_step": 3})

        perfect_answers = {q["id"]: q["correct_index"] for q in ASSESSMENT_STRUCTURE}
        pass_try = self._api_post("/api/assessment/submit", {"answers": perfect_answers}).get_json()
        self.assertTrue(pass_try["eligibility"]["eligible"])
        cert_id = pass_try["certificate"]["certificate_id"]
        download_url = pass_try["certificate"]["download_url"]

        prog_html = self.client.get("/progress").get_data(as_text=True)
        self.assertIn("Learning Achievements", prog_html)
        self.assertIn("Download Certificate (PDF)", prog_html)
        self.assertIn(cert_id, prog_html)

        pdf_res = self.client.get(download_url)
        self.assertEqual(pdf_res.status_code, 200)
        self.assertEqual(pdf_res.mimetype, "application/pdf")
        self.assertTrue(pdf_res.data.startswith(b"%PDF-"))

        self.client.post("/logout", data={"_csrf_token": self._get_csrf("/")})
        verify_html = self.client.get(f"/verify/{cert_id}").get_data(as_text=True)
        self.assertIn("Anand Rao", verify_html)
        self.assertIn("AUTHENTIC &amp; VERIFIED", verify_html)
        self.assertNotIn("anand@example.com", verify_html)

        self._register_and_login(name="Other User", email="other@example.com", lang="en")
        self.assertEqual(self.client.get(download_url).status_code, 403)

    def test_5_all_six_languages_across_auth_homepage_and_pages(self):
        expected_codes = {
            "en": "en-IN",
            "kn": "kn-IN",
            "hi": "hi-IN",
            "te": "te-IN",
            "ta": "ta-IN",
            "ml": "ml-IN",
        }
        self._register_and_login(name="Lakshmi", email="lakshmi@example.com", lang="en")

        for code, speech_code in expected_codes.items():
            ui = get_ui(code)
            self._api_post("/api/profile", {"language": code, "sync_voice": True})
            home = self.client.get("/").get_data(as_text=True)
            self.assertIn(f'<html lang="{code}">', home)
            self.assertIn(escape(ui["brand_title"]), home)
            self.assertIn(escape(ui["hero_new_heading"]), home)
            self.assertIn(speech_code, home)
            cur = get_curriculum(code)
            self.assertIn(escape(cur["modules"]["digital-health-services"]["title"]), home)
            self.assertIn(escape(cur["modules"]["maps-navigation"]["title"]), home)

            help_html = self.client.get("/help").get_data(as_text=True)
            self.assertIn(escape(ui["help_title"]), help_html)

            voice_html = self.client.get("/voice").get_data(as_text=True)
            self.assertIn(escape(ui["voice_panel_title"]), voice_html)
            self.assertIn(escape(ui["voice_preparing"]), voice_html)

    def test_6_fast_multilingual_voice_assistant_and_caching(self):
        from unittest.mock import patch
        import tts_service

        tts_status = self.client.get("/api/tts/status").get_json()
        self.assertTrue(tts_status["available"])
        for lang_code in ["en", "kn", "hi", "te", "ta", "ml"]:
            self.assertIn(lang_code, tts_status["voices"])
            self.assertIn(lang_code, tts_service.NEURAL_VOICES)

        self._register_and_login(name="Voice Tester", email="voicetester@example.com", lang="en")
        # Verify localized voice_intent across all 6 languages
        for lang_code, speech_code in [
            ("en", "en-IN"),
            ("kn", "kn-IN"),
            ("hi", "hi-IN"),
            ("te", "te-IN"),
            ("ta", "ta-IN"),
            ("ml", "ml-IN"),
        ]:
            resp = self._api_post("/api/voice-intent", {"transcript": "wifi", "voice_language": lang_code}).get_json()
            self.assertEqual(resp["voice_language"], lang_code)
            self.assertEqual(resp["speech_code"], speech_code)
            self.assertEqual(resp["reply"], get_ui(lang_code)["voice_replies"]["explain_wifi"])

        # Verify L1/L2 caching in tts_service prevents duplicate edge-tts network calls
        calls = []

        def fake_synth(text, voice_name, rate_str):
            calls.append((text, voice_name, rate_str))
            return b"ID3-FAKE-MP3-BYTES"

        unique_phrase = f"Digital Saathi voice speed test {self.db_path}"
        with patch("tts_service._synthesize_speech_bytes", side_effect=fake_synth):
            r1 = self._api_post("/api/tts", {"text": unique_phrase, "language": "kn", "rate": 0.9})
            self.assertEqual(r1.status_code, 200)
            self.assertEqual(r1.mimetype, "audio/mpeg")
            self.assertIn("max-age=86400", r1.headers.get("Cache-Control", ""))

            r2 = self._api_post("/api/tts", {"text": unique_phrase, "language": "kn", "rate": 0.9})
            self.assertEqual(r2.status_code, 200)
            self.assertEqual(r2.data, r1.data)

        self.assertEqual(len(calls), 1, "Second /api/tts call should be served from cache")

    def test_7_video_based_learning_across_all_lessons_and_languages(self):
        self._register_and_login(name="Video Learner", email="videolearner@example.com", lang="en")

        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        lessons = conn.execute("SELECT id, slug FROM lessons ORDER BY id").fetchall()
        conn.close()
        self.assertEqual(len(lessons), 18)

        # Every single one of the 18 lessons must render the upgraded Watch Video player without autoplay
        for lesson_row in lessons:
            html = self.client.get(f"/lesson/{lesson_row['slug']}").get_data(as_text=True)
            self.assertIn("lesson-video-card", html)
            self.assertIn("video-lang-selector", html)
            self.assertIn("watch-video-btn", html)
            self.assertIn("yt-ctrl-play", html)
            self.assertIn("yt-ctrl-pause", html)
            self.assertIn("yt-ctrl-mute", html)
            self.assertIn("video-voiceover-btn", html)
            self.assertIn("video-translated-subtitles", html)
            self.assertIn("open-youtube-link", html)
            self.assertIn("video-fullscreen-btn", html)
            self.assertIn("autoplay=0", html)
            self.assertNotIn("autoplay=1", html)

        # Verify all 6 languages work via GET /api/lesson/<slug>/video with translated subtitles + voiceover scripts
        for code in ["en", "kn", "hi", "te", "ta", "ml"]:
            self._api_post("/api/profile", {"language": code, "sync_voice": True})
            upi_vid = self.client.get(f"/api/lesson/upi-golden-rules/video?lang={code}").get_json()
            self.assertEqual(upi_vid["fallback_mode"], "native")
            self.assertEqual(upi_vid["selected_language"], code)
            self.assertTrue(len(upi_vid["subtitle_lines"]) >= 2)
            self.assertTrue(len(upi_vid["voiceover_script"]) > 20)

            # Fallback chain verification: course alternative vs subtitled fallback
            alt_vid = self.client.get(f"/api/lesson/sharing-photos-and-blocking/video?lang={code}").get_json()
            if code == "kn":
                self.assertEqual(alt_vid["fallback_mode"], "course_alternative")
            doc_vid = self.client.get(f"/api/lesson/online-doctor-booking/video?lang={code}").get_json()
            self.assertEqual(doc_vid["selected_language"], code)
            if code in ("kn", "te", "ta", "ml"):
                self.assertEqual(doc_vid["fallback_mode"], "subtitled")

        # Verify honest notification fallback when neither native video nor YouTube captions exist (has_subtitles=0)
        conn = sqlite3.connect(self.db_path)
        conn.execute(
            "UPDATE lesson_videos SET has_subtitles = 0 WHERE lesson_id = (SELECT id FROM lessons WHERE slug = 'online-doctor-booking') AND language_code = 'en'"
        )
        conn.commit()
        conn.close()
        self._api_post("/api/profile", {"language": "kn", "sync_voice": True})
        assisted_vid = self.client.get("/api/lesson/online-doctor-booking/video?lang=kn").get_json()
        self.assertEqual(assisted_vid["fallback_mode"], "assisted")
        self.assertIn("ವೀಡಿಯೊದಲ್ಲಿ", assisted_vid["status_message"])
        self.assertIn("ಕನ್ನಡ", assisted_vid["status_message"])
        self.assertTrue(len(assisted_vid["subtitle_lines"]) >= 2)

        # Verify video link updates cleanly in lesson_videos without altering lesson steps or quiz
        conn = sqlite3.connect(self.db_path)
        before_steps = conn.execute("SELECT steps_json FROM lessons WHERE slug = 'touch-and-buttons'").fetchone()[0]
        conn.execute(
            "UPDATE lesson_videos SET youtube_id = '8sgcm4hPlmE', title = 'Updated Safe Guide' WHERE lesson_id = (SELECT id FROM lessons WHERE slug = 'touch-and-buttons') AND language_code = 'en'"
        )
        conn.commit()
        after_steps = conn.execute("SELECT steps_json FROM lessons WHERE slug = 'touch-and-buttons'").fetchone()[0]
        conn.close()
        self.assertEqual(before_steps, after_steps)

        self._api_post("/api/profile", {"language": "en", "sync_voice": True})
        updated_html = self.client.get("/lesson/touch-and-buttons").get_data(as_text=True)
        self.assertIn("Updated Safe Guide", updated_html)
        self.assertIn("8sgcm4hPlmE", updated_html)


if __name__ == "__main__":
    unittest.main()
