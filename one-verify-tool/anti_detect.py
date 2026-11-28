"""
Anti-Detection Module for SheerID Verification Tools
PLATINUM EDITION - Advanced stealth features

Features:
- curl_cffi TLS fingerprint spoofing (Chrome 131 impersonation)
- Random User-Agent rotation (Chrome, Firefox, Edge, Safari)
- Browser-like headers with NewRelic tracking
- Random fingerprint generation
- Request delay randomization
- Session warming for SheerID
"""

import random
import hashlib
import time
import uuid
import base64
import json
import sys
from typing import Optional, Tuple, Dict

# ============ CHROME IMPERSONATION VERSIONS ============
CHROME_VERSIONS = ["chrome131", "chrome130", "chrome124", "chrome120"]
DEFAULT_IMPERSONATE = "chrome131"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36",
]

RESOLUTIONS = ["1920x1080", "1366x768", "1536x864", "1440x900", "1280x720", "2560x1440"]
TIMEZONES = [-8, -7, -6, -5, -4, 0, 1, 2, 3, 5.5, 8, 9, 10]
LANGUAGES = ["en-US,en;q=0.9", "en-GB,en;q=0.9", "en-CA,en;q=0.9"]

def get_random_user_agent() -> str:
    return random.choice(USER_AGENTS)

def get_fingerprint() -> str:
    components = [
        str(int(time.time() * 1000)),
        str(random.random()),
        random.choice(RESOLUTIONS),
        str(random.choice(TIMEZONES)),
        random.choice(LANGUAGES),
        random.choice(["Win32", "MacIntel", "Linux x86_64"]),
        random.choice(["Google Inc.", "Apple Computer, Inc.", ""]),
        str(random.randint(1, 16)),
        str(random.randint(2, 32)),
        str(random.randint(0, 1)),
    ]
    return hashlib.md5("|".join(components).encode()).hexdigest()

def generate_newrelic_headers() -> Dict[str, str]:
    trace_id = uuid.uuid4().hex[:32]
    span_id = uuid.uuid4().hex[:16]
    timestamp = int(time.time() * 1000)
    payload = {
        "v": [0, 1],
        "d": {
            "ty": "Browser",
            "ac": "364029",
            "ap": "120719994",
            "id": span_id,
            "tr": trace_id,
            "ti": timestamp,
        },
    }
    encoded = base64.b64encode(json.dumps(payload).encode()).decode()
    return {
        "newrelic": encoded,
        "traceparent": f"00-{trace_id}-{span_id}-01",
        "tracestate": f"364029@nr=0-1-364029-120719994-{span_id}----{timestamp}",
    }

def get_headers(for_sheerid: bool = True) -> Dict[str, str]:
    headers = {
        "accept": "application/json, text/plain, */*",
        "accept-language": random.choice(LANGUAGES),
        "accept-encoding": "gzip, deflate, br, zstd",
        "user-agent": get_random_user_agent(),
        "sec-ch-ua": '"Google Chrome";v="131", "Chromium";v="131", "Not_A Brand";v="24"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "same-origin",
        "connection": "keep-alive",
        "dnt": "1",
    }
    if for_sheerid:
        headers.update({
            "clientversion": "2.193.0",
            "clientname": "jslib",
            "x-sheerid-target-platform": "web",
            **generate_newrelic_headers(),
        })
    return headers

def random_delay(min_ms: int = 300, max_ms: int = 1200) -> None:
    time.sleep(random.randint(min_ms, max_ms) / 1000)

def create_session(proxy: Optional[str] = None, impersonate: Optional[str] = None) -> Tuple[object, str, str]:
    from curl_cffi import requests as curl_requests
    imp = impersonate or DEFAULT_IMPERSONATE
    proxies = {"http": proxy, "https": proxy} if proxy else None
    session = curl_requests.Session(proxies=proxies, impersonate=imp)
    return session, "curl_cffi", imp

def warm_session(session: object, program_id: Optional[str] = None, verification_id: Optional[str] = None) -> None:
    try:
        session.get(
            "https://services.sheerid.com/rest/v2/config",
            headers=get_headers(for_sheerid=False),
            impersonate=DEFAULT_IMPERSONATE,
            timeout=15,
        )
        if program_id and verification_id:
            landing = f"https://services.sheerid.com/verify/{program_id}/?verificationId={verification_id}"
            session.get(
                landing,
                headers=get_headers(for_sheerid=False),
                impersonate=DEFAULT_IMPERSONATE,
                timeout=15,
            )
    except Exception:
        pass

def handle_fraud_rejection(retry_count: int, error_payload: dict, message: str = "") -> None:
    print(f"🚨 FRAUD REJECTION: {message}")
