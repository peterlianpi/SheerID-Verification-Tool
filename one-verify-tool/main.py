"""
Google One (Gemini) Student Verification Tool - PLATINUM EDITION
SheerID Student Verification for Google One AI Premium

⚠️  IMPORTANT NOTICE (Jan 2026):
Google has changed Gemini student verification to US-ONLY for new sign-ups.
Users from other countries may experience high failure rates.

Enhanced with PLATINUM features:
- curl_cffi TLS fingerprint spoofing (Chrome 131) - bypasses ThreatMetrix + IPQS
- Browser-grade headers with NewRelic tracking
- Session warming to lower Turnstile risk score
- Photorealistic document generation (JPEG artifacts, noise, glitch effects)
- Faker-based student profile generation
- Curated university rotation
- Zero-cost Turnstile solver (Playwright Stealth)
- 2captcha API integration (paid fallback)
- Telegram bot interface with ASCII UI
- Full request/response logging with PII redaction

Requirements:
- curl_cffi: pip install curl_cffi (CRITICAL for TLS spoofing)
- playwright + playwright-stealth: for Turnstile solving
- pyTelegramBotAPI or python-telegram-bot: for Telegram bot
- faker: pip install faker
- numpy: pip install numpy
- pillow: pip install Pillow

Author: ThanhNguyxn
WARNING: This tool automates third-party verification. Use at your own risk.
SheerID may block accounts that exhibit automated behavior.
"""

import os
import sys
import argparse

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Import Platinum modules
try:
    import config
    HAS_CONFIG = True
except ImportError:
    HAS_CONFIG = False
    print("[WARN] config.py not found - using defaults")

try:
    import anti_detect
    HAS_ANTI_DETECT = True
    print("[INFO] Anti-detection module loaded")
except ImportError:
    HAS_ANTI_DETECT = False
    print("[WARN] anti_detect.py not found - detection risk is HIGH")

try:
    import sheerid_api
    HAS_API = True
except ImportError:
    HAS_API = False
    print("[WARN] sheerid_api.py not found")

try:
    import student_generator
    HAS_STUDENT_GEN = True
except ImportError:
    HAS_STUDENT_GEN = False
    print("[WARN] student_generator.py not found")

try:
    import doc_generator
    HAS_DOC_GEN = True
except ImportError:
    HAS_DOC_GEN = False
    print("[WARN] doc_generator.py not found")

try:
    import universities
    HAS_UNIVERSITIES = True
except ImportError:
    HAS_UNIVERSITIES = False
    print("[WARN] universities.py not found")

try:
    import telegram_bot
    HAS_TELEGRAM = True
except ImportError:
    HAS_TELEGRAM = False
    print("[WARN] telegram_bot.py not found")


# =====================================================================
# FALLBACK UTILITIES (if modules not available)
# =====================================================================

if not HAS_STUDENT_GEN:
    import random
    from datetime import datetime, timedelta

    FIRST_NAMES = ["James", "John", "Robert", "Michael", "William", "David", "Richard",
                   "Mary", "Patricia", "Jennifer", "Linda", "Elizabeth", "Susan",
                   "Emma", "Olivia", "Ava", "Isabella", "Sophia"]
    LAST_NAMES = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia",
                  "Miller", "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez"]

    def generate_student_profile(university=None):
        first = random.choice(FIRST_NAMES)
        last = random.choice(LAST_NAMES)
        age = random.randint(18, 24)
        dob_date = datetime.now() - timedelta(days=age * 365 + random.randint(0, 364))
        birth_date = dob_date.strftime("%Y-%m-%d")
        domain = university.get("domain", "edu") if university else "edu"
        digits = "".join([str(random.randint(0, 9)) for _ in range(3)])
        email = f"{first.lower()}.{last.lower()}{digits}@{domain}"
        return {
            "firstName": first,
            "lastName": last,
            "birthDate": birth_date,
            "email": email,
            "organization": university or {"id": 2565, "name": "Pennsylvania State University", "domain": "psu.edu", "idExtended": "2565"},
            "metadata": {"locale": "en-US"},
            "display_info": {"full_name": f"{first} {last}", "age": age, "university": (university or {}).get("name", "Unknown")}
        }

if not HAS_DOC_GEN:
    import random
    import time
    from io import BytesIO
    from PIL import Image, ImageDraw, ImageFont

    def generate_transcript(first, last, dob, school):
        w, h = 850, 1100
        img = Image.new("RGB", (w, h), (255, 255, 255))
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 16)
            font_bold = ImageFont.truetype("arialbd.ttf", 16)
        except:
            font = font_bold = ImageFont.load_default()
        draw.text((w // 2, 50), school.upper(), fill=(0, 0, 0), font=font, anchor="mm")
        draw.text((w // 2, 90), "OFFICIAL ACADEMIC TRANSCRIPT", fill=(50, 50, 50), font=font, anchor="mm")
        draw.text((50, 150), f"Student Name: {first} {last}", fill=(0, 0, 0), font=font_bold)
        draw.text((w - 300, 150), f"Student ID: {random.randint(10000000, 99999999)}", fill=(0, 0, 0), font=font)
        draw.text((50, 180), f"Date of Birth: {dob}", fill=(0, 0, 0), font=font)
        draw.text((50, 210), "CURRENT STATUS: ENROLLED", fill=(0, 100, 0), font=font_bold)
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    def generate_student_id(first, last, school):
        w, h = 650, 400
        img = Image.new("RGB", (w, h), (245, 245, 245))
        draw = ImageDraw.Draw(img)
        try:
            font = ImageFont.truetype("arial.ttf", 16)
            font_bold = ImageFont.truetype("arialbd.ttf", 20)
        except:
            font = font_bold = ImageFont.load_default()
        draw.text((190, 110), f"{first} {last}", fill=(0, 0, 0), font=font_bold)
        buf = BytesIO()
        img.save(buf, format="PNG")
        return buf.getvalue()

    def select_document_type():
        return "transcript"


# =====================================================================
# MAIN ENTRY POINT
# =====================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Google One (Gemini) Student Verification Tool - PLATINUM EDITION"
    )
    parser.add_argument("url", nargs="?", help="Verification URL")
    parser.add_argument("--proxy", help="Proxy server (host:port or http://user:pass@host:port)")
    parser.add_argument("--captcha-api-key", help="2captcha API key for Cloudflare Turnstile solving")
    parser.add_argument("--headed", action="store_true", help="Run Turnstile solver in headed browser")
    parser.add_argument("--telegram", action="store_true", help="Run as Telegram bot")
    parser.add_argument("--telegram-token", help="Telegram bot token")
    parser.add_argument("--admin-ids", help="Comma-separated admin user IDs")
    args = parser.parse_args()

    # Telegram Bot Mode
    if args.telegram:
        if not HAS_TELEGRAM:
            print("❌ telegram_bot.py not found - cannot run Telegram mode")
            return
        tg_token = args.telegram_token or os.getenv("TELEGRAM_BOT_TOKEN")
        if not tg_token:
            print("❌ Telegram bot token required. Use --telegram-token or TELEGRAM_BOT_TOKEN env var.")
            return
        admin_ids = [int(x) for x in args.admin_ids.split(",")] if args.admin_ids else None
        telegram_bot.run_bot(tg_token)
        return

    # CLI Mode
    print()
    print("╔" + "═" * 56 + "╗")
    print("║" + " 🤖 SheerID Verification - PLATINUM".center(56) + "║")
    print("║" + " Google One (Gemini) Student Discount".center(56) + "║")
    print("╚" + "═" * 56 + "╝")
    print()

    # US-ONLY warning
    print("   " + "⚠" * 20)
    print("   ⚠️  IMPORTANT (Jan 2026): Gemini verification is US-ONLY!")
    print("   ⚠️  Requirements for success:")
    print("   ⚠️  1. US residential proxy (datacenter IPs blocked)")
    print("   ⚠️  2. curl_cffi installed (pip install curl_cffi)")
    print("   ⚠️  3. US university selection (auto-selected)")
    print("   " + "⚠" * 20)
    print()

    if args.url:
        url = args.url
    else:
        url = input("   Enter verification URL: ").strip()

    if not url or "sheerid.com" not in url:
        print("\n   ❌ Invalid URL. Must contain sheerid.com")
        return

    if args.proxy:
        print(f"   🔒 Using proxy: {args.proxy}")

    if args.captcha_api_key:
        print(f"   🧩 CAPTCHA solving: enabled (2captcha)")
    elif os.getenv("CAPTCHA_API_KEY"):
        print(f"   🧩 CAPTCHA solving: enabled (env var)")
    else:
        print(f"   🧩 CAPTCHA solving: disabled (set --captcha-api-key or CAPTCHA_API_KEY)")

    print("\n   ⏳ Processing...")

    # Use SheerID API client
    if HAS_API:
        client = sheerid_api.SheerIDClient(proxy=args.proxy)
        
        verification_id, is_program = client.extract_verification_id_from_url(url)
        if not verification_id:
            print("\n   ❌ Cannot extract verification ID from URL")
            return
        
        print(f"   🔑 Verification ID: {verification_id[:20]}...")
        
        # Deep bypass: force fresh session
        new_vid = client.start_verification("67c8c14f5f17a83b745e3f82")
        if new_vid:
            verification_id = new_vid
            print(f"   ✅ Fresh session created: {verification_id[:20]}...")
        
        # Warm session
        anti_detect.warm_session(client.session, "67c8c14f5f17a83b745e3f82", verification_id)
        
        # Generate student profile
        profile = student_generator.generate_student_profile()
        first = profile["firstName"]
        last = profile["lastName"]
        email = profile["email"]
        dob = profile["birthDate"]
        org = profile["organization"]
        
        print(f"\n   🎓 Student: {first} {last}")
        print(f"   📧 Email: {email}")
        print(f"   🏫 School: {org['name']}")
        print(f"   🎂 DOB: {dob}")
        print(f"   🔑 ID: {verification_id[:20]}...")
        
        # Generate document
        doc_type = doc_generator.select_document_type()
        print(f"\n   ▶ Step 1/3: Generating {doc_type}...")
        if doc_type == "transcript":
            doc = doc_generator.generate_transcript(first, last, dob, org["name"])
            filename = "transcript.jpg"
        else:
            doc = doc_generator.generate_student_id(first, last, org["name"])
            filename = "student_id.jpg"
        print(f"     📄 Size: {len(doc)/1024:.1f} KB")
        
        # Submit student info
        print("   ▶ Step 2/3: Submitting student info...")
        result = client.submit_student_info(verification_id, profile)
        
        current_step = result.get("currentStep") if isinstance(result, dict) else None
        
        # Handle Turnstile CAPTCHA
        if result.get("status") == 400 or "invalidCaptchaToken" in str(result.get("errorIds", [])):
            print("   🛡️  Cloudflare Turnstile detected...")
            print("   ⚠️  Turnstile solving requires CAPTCHA API key or headed browser")
            print(f"   📋 Error details: {result.get('errorIds', [])}")
            return
        
        if current_step == "error":
            print(f"   ❌ Error: {result.get('errorIds', [])}")
            return
        
        print(f"     📍 Current step: {current_step}")
        
        # Skip SSO
        if current_step in ["sso", "collectStudentPersonalInfo"]:
            print("   ▶ Step 3/4: Skipping SSO...")
            client.skip_sso(verification_id)
        
        # Upload document
        print("   ▶ Step 4/5: Uploading document...")
        upload_result = client.upload_document(verification_id, doc)
        print(f"     📤 Upload result: {upload_result.get('status', 'unknown')}")
        
        # Check final status
        print("   ▶ Step 5/5: Checking final status...")
        final = client.check_status(verification_id)
        
        print()
        print("─" * 58)
        if final.get("status") == "SUCCESS":
            print("   🎉 VERIFICATION SUCCESSFUL!")
            print(f"   👤 {first} {last}")
            print(f"   📧 {email}")
            print(f"   🏫 {org['name']}")
            if final.get("reward_code"):
                print(f"   🎁 Reward Code: {final['reward_code']}")
        elif final.get("status") == "TIMEOUT":
            print("   ⏳ SUBMITTED FOR REVIEW (24-48 hours)")
            print(f"   👤 {first} {last}")
            print(f"   📧 {email}")
        else:
            print(f"   ❌ FAILED: {final.get('status', 'unknown')}")
            print(f"   📋 Details: {final.get('reason', final.get('errors', []))}")
        print("─" * 58)
    else:
        print("❌ sheerid_api.py not found - cannot run verification")
        return


if __name__ == "__main__":
    main()
