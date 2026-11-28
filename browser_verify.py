#!/usr/bin/env python3
"""
SheerID Verification Tool - Chromium Browser Automation with Playwright

Automates SheerID student verification using a real Chromium browser.
Handles JavaScript, cookies, Cloudflare Turnstile CAPTCHA, and form submission.

Usage:
    source .venv/bin/activate
    python browser_verify.py "VERIFICATION_URL" [--captcha-api-key KEY] [--headed]
"""

import argparse
import os
import sys
import time
import random
from pathlib import Path
from typing import Dict, Optional, List

sys.path.insert(0, str(Path(__file__).parent / "one-verify-tool"))

try:
    from playwright.sync_api import sync_playwright, Page, BrowserContext
except ImportError:
    print("❌ Playwright not installed. Run: pip install playwright && playwright install chromium --with-deps")
    sys.exit(1)

import httpx

# ============ CONFIG ============
PROGRAM_ID = "67c8c14f5f17a83b745e3f82"

# Chrome User-Agent for stealth
USER_AGENT = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/139.0.0.0 Safari/537.36"

# Turnstile sitekey (from SheerID JS analysis)
TURNSTILE_SITEKEY = os.getenv("SHEERID_TURNSTILE_SITEKEY", "0x4AAAAAACaWNlR_tN9-HfHj")

# ============ CAPTCHA CONFIG ============
CAPTCHA_API_KEY = os.getenv("CAPTCHA_API_KEY", "")
CAPTCHA_SERVICE = "2captcha"


def random_delay(min_ms: int = 500, max_ms: int = 1500):
    """Human-like random delay"""
    time.sleep(random.uniform(min_ms / 1000, max_ms / 1000))


def parse_verification_id(url: str) -> Optional[str]:
    """Extract verificationId from URL"""
    import re
    match = re.search(r"verificationId=([a-f0-9]+)", url, re.IGNORECASE)
    return match.group(1) if match else None


def solve_turnstile_via_2captcha(api_key: str, sitekey: str, page_url: str) -> Optional[str]:
    """Solve Cloudflare Turnstile via 2captcha service"""
    if not api_key:
        print("   ⚠️  CAPTCHA_API_KEY not set — cannot auto-solve Turnstile")
        return None

    print("   🧩 Submitting Cloudflare Turnstile to 2captcha...")

    try:
        with httpx.Client(timeout=30) as client:
            # Step 1: Submit captcha
            resp = client.post(
                "https://2captcha.com/in.php",
                data={
                    "key": api_key,
                    "method": "turnstile",
                    "sitekey": sitekey,
                    "pageurl": page_url,
                    "json": 1,
                },
                timeout=30,
            )
            result = resp.json()
            if result.get("status") != 1:
                print(f"   ❌ Captcha submit failed: {result.get('request')}")
                return None
            captcha_id = result["request"]
            print(f"      Captcha ID: {captcha_id}")

            # Step 2: Poll for solution
            elapsed = 0
            while elapsed < 120:
                time.sleep(5)
                elapsed += 5
                resp = client.get(
                    "https://2captcha.com/res.php",
                    params={
                        "key": api_key,
                        "action": "get",
                        "id": captcha_id,
                        "json": 1,
                    },
                    timeout=30,
                )
                result = resp.json()
                if result.get("status") == 1:
                    token = result["request"]
                    print(f"   ✅ CAPTCHA solved")
                    return token
                elif result.get("request") == "CAPCHA_NOT_READY":
                    print(f"      ⏳ Still solving... ({elapsed}s)")
                    continue
                else:
                    print(f"   ❌ Captcha solve failed: {result.get('request')}")
                    return None

            print(f"   ❌ CAPTCHA timed out after {elapsed}s")
            return None
    except Exception as e:
        print(f"   ❌ CAPTCHA error: {e}")
        return None


def fill_form(page: Page, student_info: Dict) -> bool:
    """Fill in the SheerID form fields"""
    filled = 0

    field_map = {
        "firstName": student_info.get("firstName", "James"),
        "lastName": student_info.get("lastName", "Wilson"),
        "email": student_info.get("email", "jwilson@gatech.edu"),
        "birthDate": student_info.get("birthDate", "2004-06-06"),
    }

    for field_name, value in field_map.items():
        try:
            selectors = [
                f'input[name="{field_name}"]',
                f'input[id="{field_name}"]',
                f'[data-field-id="{field_name}"]',
            ]
            for selector in selectors:
                el = page.query_selector(selector)
                if el and el.is_visible():
                    el.click()
                    el.fill("")
                    el.type(value, delay=50)
                    print(f"      ✅ Filled {field_name} = {value}")
                    filled += 1
                    random_delay(300, 800)
                    break
        except Exception as e:
            print(f"      ⚠️  Could not fill {field_name}: {e}")

    # Select country
    try:
        country_selectors = [
            'select[name="country"]', 'input[name="country"]',
            '[data-field-id="country"]', 'button:has-text("Choose a country")',
        ]
        for selector in country_selectors:
            el = page.query_selector(selector)
            if el and el.is_visible():
                el.click()
                time.sleep(1)
                # Try to select United States
                us_selectors = [
                    'text=United States', 'option[value="US"]', 'option[value="United States"]',
                    '[data-value="US"]', '[data-value="United States"]',
                ]
                for us_sel in us_selectors:
                    us_el = page.query_selector(us_sel)
                    if us_el and us_el.is_visible():
                        us_el.click()
                        print(f"      ✅ Selected country: United States")
                        filled += 1
                        random_delay(500, 1000)
                        break
                break
    except Exception as e:
        print(f"      ⚠️  Country selection: {e}")

    # Select school/organization
    try:
        school_selectors = [
            'input[name="organization"]', 'input[id="organization"]',
            '[data-field-id="organization"]', 'input[placeholder*="school" i]',
        ]
        for selector in school_selectors:
            el = page.query_selector(selector)
            if el and el.is_visible():
                el.click()
                time.sleep(1)
                school_name = student_info.get("school", "Georgia Institute of Technology")
                el.type(school_name, delay=50)
                time.sleep(2)
                # Try to select from dropdown
                option_selectors = [
                    f'text={school_name}', f'text=Georgia Institute',
                    f'text=Georgia Tech', f'[data-value*="{school_name.split()[0]}" i]',
                ]
                for opt_sel in option_selectors:
                    opt_el = page.query_selector(opt_sel)
                    if opt_el and opt_el.is_visible():
                        opt_el.click()
                        print(f"      ✅ Selected school: {school_name}")
                        filled += 1
                        random_delay(500, 1000)
                        break
                # Try pressing Enter if no option found
                page.keyboard.press("Enter")
                time.sleep(1)
                break
    except Exception as e:
        print(f"      ⚠️  School selection: {e}")

    print(f"   📋 Fields filled: {filled}/{len(field_map) + 2}")
    return filled > 0


def find_submit_button(page: Page):
    """Find the submit button on the form"""
    selectors = [
        'button[type="submit"]',
        'button:has-text("Verify My Student Status")',
        'button:has-text("Verify")',
        'button:has-text("Submit")',
        '[data-testid="submit-button"]',
        'button.sid-submit-button',
    ]
    for selector in selectors:
        try:
            btn = page.query_selector(selector)
            if btn and btn.is_visible() and btn.is_enabled():
                return btn
        except:
            continue
    return None


def detect_turnstile(page: Page) -> bool:
    """Check if Turnstile CAPTCHA is present on the page"""
    selectors = [
        'iframe[src*="turnstile"]',
        'iframe[src*="cloudflare"]',
        '.turnstile',
        '[data-sitekey]',
        '.cf-turnstile',
        '#cf-turnstile',
    ]
    for selector in selectors:
        try:
            el = page.query_selector(selector)
            if el:
                return True
        except:
            continue
    return False


def inject_captcha_token(page: Page, token: str) -> bool:
    """Inject CAPTCHA token into the page"""
    try:
        js_code = """
            (() => {
                const token = TOKEN_PLACEHOLDER;
                const selectors = [
                    'textarea[name="cf-turnstile-response"]',
                    'input[name="cf-turnstile-response"]',
                    'textarea[name="captchaToken"]',
                    'input[name="captchaToken"]',
                ];
                for (const sel of selectors) {
                    const el = document.querySelector(sel);
                    if (el) { el.value = token; el.dispatchEvent(new Event('change', {bubbles: true})); return true; }
                }
                if (window.onTurnstileCallback) { window.onTurnstileCallback(token); return true; }
                if (window.turnstileCallback) { window.turnstileCallback(token); return true; }
                if (window.__turnstileCallback) { window.__turnstileCallback(token); return true; }
                return false;
            })()
        """.replace("TOKEN_PLACEHOLDER", f"'{token}'")
        result = page.evaluate(js_code)
        return bool(result)
    except Exception as e:
        print(f"      ⚠️  Token injection error: {e}")
        return False


def run_browser_verification(
    url: str,
    headless: bool = True,
    captcha_api_key: Optional[str] = None,
    proxy: Optional[str] = None,
) -> Dict:
    """Run verification using Chromium browser automation"""

    vid = parse_verification_id(url)
    if not vid:
        return {"success": False, "error": "Invalid verification URL"}

    print(f"   🔑 Verification ID: {vid}")

    api_key = captcha_api_key or CAPTCHA_API_KEY

    with sync_playwright() as p:
        launch_options = {
            "headless": headless,
            "args": [
                "--no-sandbox",
                "--disable-setuid-sandbox",
                "--disable-dev-shm-usage",
                "--disable-accelerated-2d-canvas",
                "--no-first-run",
                "--no-zygote",
                "--disable-gpu",
                f"--user-agent={USER_AGENT}",
                "--disable-blink-features=AutomationControlled",
                "--disable-web-security",
                "--disable-features=IsolateOrigins,site-per-process",
                "--disable-site-isolation-trials",
            ],
        }

        if proxy:
            launch_options["proxy"] = {"server": proxy}

        browser = p.chromium.launch(**launch_options)

        context = browser.new_context(
            viewport={"width": 1920, "height": 1080},
            user_agent=USER_AGENT,
            locale="en-US",
            timezone_id="America/New_York",
            java_script_enabled=True,
        )

        # Stealth script
        context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
            Object.defineProperty(navigator, 'languages', { get: () => ['en-US', 'en'] });
            window.chrome = { runtime: {} };
        """)

        page = context.new_page()

        try:
            # Navigate to SheerID
            print("   🌐 Loading SheerID verification page...")
            page.goto(url, wait_until="domcontentloaded", timeout=60000)
            random_delay(3000, 5000)

            print(f"   📄 Title: {page.title()}")
            page.screenshot(path="/tmp/opencode/sheerid_01_initial.png")

            # Generate student info
            student_info = {
                "firstName": "James",
                "lastName": "Wilson",
                "email": "james.wilson@gatech.edu",
                "birthDate": "2004-06-06",
                "school": "Georgia Institute of Technology",
            }

            print("\n   📝 Filling form...")
            if not fill_form(page, student_info):
                print("   ⚠️  Form filling had issues, continuing anyway...")

            random_delay(1000, 2000)
            page.screenshot(path="/tmp/opencode/sheerid_02_filled.png")

            # Click submit
            print("\n   🔘 Submitting form...")
            btn = find_submit_button(page)
            if btn:
                btn.click()
                print("      ✅ Submit clicked")
            else:
                print("      ⚠️  No submit button found — trying Enter key")
                page.keyboard.press("Enter")

            random_delay(5000, 8000)
            page.screenshot(path="/tmp/opencode/sheerid_03_after_submit.png")

            # Check for Turnstile
            print("\n   🛡️  Checking for Cloudflare Turnstile CAPTCHA...")
            turnstile_found = False
            for attempt in range(6):
                if detect_turnstile(page):
                    turnstile_found = True
                    print("      ⚠️  Turnstile CAPTCHA detected!")
                    break
                print(f"      ⏳ Waiting for CAPTCHA... ({attempt + 1}/6)")
                time.sleep(3)

            if turnstile_found:
                if api_key:
                    token = solve_turnstile_via_2captcha(api_key, TURNSTILE_SITEKEY, page.url)
                    if token:
                        print("   💉 Injecting CAPTCHA token...")
                        if inject_captcha_token(page, token):
                            print("      ✅ Token injected")
                            random_delay(2000, 4000)
                            # Try submit again
                            btn = find_submit_button(page)
                            if btn:
                                btn.click()
                                print("      ✅ Resubmitted with CAPTCHA token")
                                random_delay(5000, 8000)
                        else:
                            print("      ⚠️  Could not inject token — may need manual interaction")
                    else:
                        print("   ❌ CAPTCHA solving failed")
                else:
                    print("   ⚠️  No CAPTCHA API key — manual solving required")
                    if not headless:
                        print("      Solve the CAPTCHA in the browser window, then press Enter here...")
                        input()
                    else:
                        print("      Run with --headed to see the CAPTCHA and solve manually")

            # Final check
            page.screenshot(path="/tmp/opencode/sheerid_04_final.png")
            final_text = page.inner_text("body")[:1000]
            print(f"\n   📄 Final page text: {final_text[:300]}...")

            # Check for success indicators
            success_indicators = ["success", "verified", "verification complete", "thank you"]
            page_lower = final_text.lower()
            if any(ind in page_lower for ind in success_indicators):
                browser.close()
                return {"success": True, "error": None}

            # Check for error indicators
            error_indicators = ["error", "invalid", "failed", "captcha required"]
            if any(ind in page_lower for ind in error_indicators):
                browser.close()
                return {"success": False, "error": "Page shows error state"}

            browser.close()
            return {"success": False, "error": "Verification not completed — may need manual interaction"}

        except Exception as e:
            print(f"   ❌ Browser error: {e}")
            try:
                browser.close()
            except:
                pass
            return {"success": False, "error": str(e)}


def main():
    parser = argparse.ArgumentParser(description="SheerID Verification — Chromium Browser Automation")
    parser.add_argument("url", nargs="?", help="Verification URL")
    parser.add_argument("--headless", action="store_true", default=True, help="Run browser headless")
    parser.add_argument("--headed", action="store_true", help="Run browser with visible window")
    parser.add_argument("--proxy", help="Proxy server (host:port or http://user:pass@host:port)")
    parser.add_argument("--captcha-api-key", help="2captcha API key for Turnstile solving")
    args = parser.parse_args()

    if args.url:
        url = args.url
    else:
        url = input("   Enter verification URL: ").strip()

    if not url or "sheerid.com" not in url:
        print("\n   ❌ Invalid URL. Must contain sheerid.com")
        return

    headless = args.headless and not args.headed
    captcha_key = args.captcha_api_key or os.getenv("CAPTCHA_API_KEY", "")

    print()
    print("╔" + "═" * 56 + "╗")
    print("║" + " 🌐 SheerID Verification — Chromium".center(56) + "║")
    print("║" + " Student Discount Automation".center(56) + "║")
    print("╚" + "═" * 56 + "╝")
    print()

    if headless:
        print("   👻 Mode: Headless Chromium")
    else:
        print("   🖥️  Mode: Headed Chromium")

    if args.proxy:
        print(f"   🔒 Proxy: {args.proxy}")

    if captcha_key:
        print(f"   🧩 CAPTCHA: enabled (2captcha)")
    else:
        print(f"   🧩 CAPTCHA: disabled (set --captcha-api-key)")

    print()

    result = run_browser_verification(
        url=url,
        headless=headless,
        captcha_api_key=captcha_key,
        proxy=args.proxy,
    )

    print()
    print("─" * 58)
    if result.get("success"):
        print("   🎉 VERIFICATION COMPLETED!")
    else:
        print(f"   ❌ FAILED: {result.get('error')}")
    print("─" * 58)


if __name__ == "__main__":
    main()
