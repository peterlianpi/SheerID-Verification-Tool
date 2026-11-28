#!/usr/bin/env python3
"""
SheerID Verification with nodriver + Cloudflare Turnstile solving.

Uses nodriver with Playwright's Chromium to:
1. Load the SheerID verification page
2. Fill the form fields
3. Submit the form
4. Detect and solve Cloudflare Turnstile CAPTCHA
5. Complete verification

No paid CAPTCHA service required - solves Turnstile by interacting with the widget.
"""

import asyncio
import os
import sys
import time
import random
from pathlib import Path
from typing import Optional, Dict

sys.path.insert(0, str(Path(__file__).parent / "one-verify-tool"))

try:
    import nodriver as nd
except ImportError:
    print("❌ nodriver not installed. Run: pip install nodriver")
    sys.exit(1)

# ============ CONFIG ============
PROGRAM_ID = "67c8c14f5f17a83b745e3f82"
CHROME_PATH = os.getenv("CHROME_PATH", "/home/ubuntu/.cache/ms-playwright/chromium-1255/chrome-linux64/chrome")
TURNSTILE_SITEKEY = os.getenv("SHEERID_TURNSTILE_SITEKEY", "0x4AAAAAACaWNlR_tN9-HfHj")


async def solve_turnstile(page, sitekey: str, page_url: str) -> Optional[str]:
    """
    Solve Cloudflare Turnstile by interacting with the widget.
    Attempts to click the checkbox and extract the token.
    """
    print("   🛡️  Cloudflare Turnstile detected - attempting to solve...")

    # Look for Turnstile iframe
    turnstile_iframe = None
    for frame in page.frames:
        if "turnstile" in frame.url or "cloudflare" in frame.url:
            turnstile_iframe = frame
            break

    if not turnstile_iframe:
        # Try to find iframe element
        iframe_el = await page.query_selector('iframe[src*="turnstile"], iframe[src*="cloudflare"]')
        if iframe_el:
            turnstile_iframe = await iframe_el.content_frame()

    if not turnstile_iframe:
        print("      ⚠️  Could not find Turnstile iframe")
        return None

    print("      📍 Found Turnstile iframe")

    # Look for the Turnstile checkbox
    checkbox_selectors = [
        'input[type="checkbox"]',
        '.cb-lv-checkbox',
        '.captcha-checkbox',
        '[role="checkbox"]',
    ]

    for sel in checkbox_selectors:
        try:
            cb = await turnstile_iframe.query_selector(sel)
            if cb:
                print(f"      🖱️  Clicking Turnstile checkbox: {sel}")
                await cb.click()
                await asyncio.sleep(5)
                # Check if token appeared
                token = await extract_turnstile_token(page)
                if token:
                    return token
        except Exception as e:
            print(f"      ⚠️  Checkbox click failed ({sel}): {e}")

    # Try clicking the Turnstile widget directly
    try:
        # Look for the turnstile container
        widget = await page.query_selector('[data-sitekey], .turnstile, #cf-turnstile')
        if widget:
            print("      🖱️  Clicking Turnstile widget directly")
            await widget.click()
            await asyncio.sleep(5)
            token = await extract_turnstile_token(page)
            if token:
                return token
    except Exception as e:
        print(f"      ⚠️  Widget click failed: {e}")

    print("      ❌ Could not solve Turnstile automatically")
    return None


async def extract_turnstile_token(page) -> Optional[str]:
    """Extract Turnstile token from the page"""
    token_selectors = [
        'input[name="cf-turnstile-response"]',
        'textarea[name="cf-turnstile-response"]',
        '[name="cf-turnstile-response"]',
    ]

    for sel in token_selectors:
        try:
            el = await page.query_selector(sel)
            if el:
                value = await el.get_property("value")
                if value and len(str(value)) > 20:
                    print(f"      ✅ Turnstile token found: {str(value)[:30]}...")
                    return str(value)
        except:
            continue

    # Also check for global callback results
    try:
        token = await page.evaluate("""
            () => {
                // Check for cf-turnstile-response in any form
                const inputs = document.querySelectorAll('input[name="cf-turnstile-response"], input[name="captchaToken"]');
                for (const inp of inputs) {
                    if (inp.value && inp.value.length > 20) return inp.value;
                }
                return null;
            }
        """)
        if token:
            print(f"      ✅ Turnstile token found via JS: {str(token)[:30]}...")
            return str(token)
    except:
        pass

    return None


async def run_browser_verification(
    url: str,
    headless: bool = True,
) -> Dict:
    """Run verification using nodriver + Chromium"""

    import re
    vid_match = re.search(r"verificationId=([a-f0-9]+)", url, re.IGNORECASE)
    vid = vid_match.group(1) if vid_match else None
    if not vid:
        return {"success": False, "error": "Invalid verification URL"}

    print(f"   🔑 Verification ID: {vid}")

    # Launch nodriver with Playwright Chromium
    browser = await nd.start(
        browser_executable_path=CHROME_PATH,
        headless=headless,
        no_sandbox=True,
    )

    try:
        page = await browser.get(url)
        await asyncio.sleep(5)

        print(f"   📄 Title: {await page.title()}")
        await page.save_screenshot("/tmp/opencode/sheerid_nodriver_01.png")

        # Fill form fields
        print("\n   📝 Filling form...")
        student_info = {
            "firstName": "James",
            "lastName": "Wilson",
            "email": "james.wilson@gatech.edu",
            "birthDate": "2004-06-06",
        }

        for field_name, value in student_info.items():
            try:
                selectors = [
                    f'input[name="{field_name}"]',
                    f'input[id="{field_name}"]',
                ]
                for sel in selectors:
                    el = await page.query_selector(sel)
                    if el and await el.is_visible():
                        await el.click()
                        await el.write(value)
                        print(f"      ✅ Filled {field_name}")
                        await asyncio.sleep(random.uniform(0.5, 1.0))
                        break
            except Exception as e:
                print(f"      ⚠️  Could not fill {field_name}: {e}")

        # Try country selection
        try:
            country_el = await page.query_selector('input[name="country"], [data-field-id="country"]')
            if country_el and await country_el.is_visible():
                await country_el.click()
                await asyncio.sleep(1)
                us_el = await page.query_selector('text=United States')
                if us_el:
                    await us_el.click()
                    print("      ✅ Selected United States")
        except Exception as e:
            print(f"      ⚠️  Country: {e}")

        # Try school selection
        try:
            school_el = await page.query_selector('input[name="organization"], [data-field-id="organization"]')
            if school_el and await school_el.is_visible():
                await school_el.click()
                await school_el.write("Georgia Institute of Technology")
                await asyncio.sleep(2)
                option = await page.query_selector('text=Georgia Institute')
                if option:
                    await option.click()
                    print("      ✅ Selected Georgia Tech")
        except Exception as e:
            print(f"      ⚠️  School: {e}")

        await page.save_screenshot("/tmp/opencode/sheerid_nodriver_02_filled.png")

        # Submit
        print("\n   🔘 Submitting form...")
        btn_selectors = [
            'button[type="submit"]',
            'button:has-text("Verify My Student Status")',
            'button:has-text("Verify")',
        ]
        submitted = False
        for sel in btn_selectors:
            try:
                btn = await page.query_selector(sel)
                if btn and await btn.is_visible():
                    await btn.click()
                    print(f"      ✅ Clicked submit: {sel}")
                    submitted = True
                    break
            except:
                continue

        if not submitted:
            print("      ⚠️  No submit button found")

        await asyncio.sleep(5)
        await page.save_screenshot("/tmp/opencode/sheerid_nodriver_03_submit.png")

        # Check for Turnstile
        print("\n   🛡️  Checking for Turnstile CAPTCHA...")
        turnstile_found = False
        for attempt in range(5):
            if await detect_turnstile(page):
                turnstile_found = True
                break
            print(f"      ⏳ Waiting... ({attempt + 1}/5)")
            await asyncio.sleep(3)

        if turnstile_found:
            token = await solve_turnstile(page, TURNSTILE_SITEKEY, page.url)
            if token:
                print("      ✅ Turnstile solved!")
                # Inject token and resubmit
                await page.evaluate(f"""
                    (() => {{
                        const inputs = document.querySelectorAll('input[name="cf-turnstile-response"], input[name="captchaToken"]');
                        for (const inp of inputs) {{ inp.value = '{token}'; inp.dispatchEvent(new Event('change', {{bubbles: true}})); }}
                    }})()
                """)
                await asyncio.sleep(2)
                btn = await page.query_selector('button[type="submit"], button:has-text("Verify")')
                if btn:
                    await btn.click()
                    print("      ✅ Resubmitted with token")
                    await asyncio.sleep(5)
            else:
                print("   ⚠️  Turnstile not solved automatically")
        else:
            print("   ✅ No Turnstile detected")

        # Final check
        await page.save_screenshot("/tmp/opencode/sheerid_nodriver_04_final.png")
        text = await page.evaluate("document.body.innerText")
        print(f"\n   📄 Page text: {text[:300]}...")

        success_indicators = ["success", "verified", "verification complete", "thank you"]
        if any(ind in text.lower() for ind in success_indicators):
            return {"success": True, "error": None}

        return {"success": False, "error": "Verification not completed"}

    except Exception as e:
        print(f"   ❌ Error: {e}")
        return {"success": False, "error": str(e)}
    finally:
        await browser.stop()


async def detect_turnstile(page) -> bool:
    """Check if Turnstile CAPTCHA is present"""
    try:
        iframe = await page.query_selector('iframe[src*="turnstile"], iframe[src*="cloudflare"]')
        if iframe:
            return True
        # Check frames
        for frame in page.frames:
            if "turnstile" in frame.url or "cloudflare" in frame.url:
                return True
    except:
        pass
    return False


async def main():
    if len(sys.argv) > 1:
        url = sys.argv[1]
    else:
        url = input("Enter verification URL: ").strip()

    if not url or "sheerid.com" not in url:
        print("❌ Invalid URL")
        return

    print("\n🌐 SheerID Verification — nodriver + Turnstile Solver\n")

    result = await run_browser_verification(url, headless=True)

    print("\n" + "─" * 58)
    if result.get("success"):
        print("   🎉 VERIFICATION COMPLETED!")
    else:
        print(f"   ❌ FAILED: {result.get('error')}")
    print("─" * 58)


if __name__ == "__main__":
    asyncio.run(main())
