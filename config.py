import requests
import time
import random
import pyautogui
import sys
import os

# --- ADSPOWER SETTINGS ---
API_URL = "http://127.0.0.1:50325"

# --- BROWSER LAUNCH MODE ---
USE_CV_LAUNCHER = True
PREOPEN_BROWSER_IN_SCHEDULER = False

# --- PROFILE NAME MAPPING (for CV mode) ---
PROFILE_NAMES = {
    "k19bbcoh": "Uploader-01",
    "k19be4nq": "Uploader-02",
}

# --- ADSPOWER PROFILE HOME URLS ---
# Set exact return URLs per profile when known.
PROFILE_HOME_URLS = {
    "k19bbcoh": "https://start.adspower.net/?id=k19bbcoh&host=127.0.0.1:20725",
    "k19be4nq": "https://start.adspower.net/?id=k19be4nq&host=127.0.0.1:20725"
}

# --- BROWSER STATE TRACKING ---
_OPEN_PROFILES = set()

# --- Individual profiles for testing ---
# --- PLATFORM-SPECIFIC SETTINGS ---
# SHARED ID FOR TESTING
SHARED_ID = "k19be4nq"

YT_PROFILE_ID = SHARED_ID
YT_TITLE = "Test YouTube Short"
YT_DESC = "This is a test description"
YT_VIDEO_PATH = r"C:\Users\Sharmayn\Downloads\testvid5.mp4"
YT_START_URL = "https://studio.youtube.com"

LI_PROFILE_ID = SHARED_ID
LI_CAPTION = "Test LinkedIn post"
LI_MEDIA_PATH = r"C:\Users\Sharmayn\Downloads\testvid5.mp4"

TT_PROFILE_ID = SHARED_ID
TT_CAPTION = "Test TikTok video"
TT_MEDIA_PATH = r"C:\Users\Sharmayn\Downloads\testvid5.mp4"

PIN_PROFILE_ID = SHARED_ID
PIN_TITLE = "Test Pin Title"
PIN_DESCRIPTION = "Test pin description"
PIN_MEDIA_PATH = r"C:\Users\Sharmayn\Downloads\testvid5.mp4"
PIN_BOARD = "Cats" #for testing only

TWITTER_PROFILE_ID = SHARED_ID
TWITTER_CAPTION = "Test tweet from automation!"
TWITTER_MEDIA_PATH = r"C:\Users\Sharmayn\Downloads\testvid5.mp4"

FB_PROFILE_ID = SHARED_ID      
FB_CAPTION    = "testing"
FB_MEDIA_PATH = r"C:\Users\Sharmayn\Downloads\testvid5.mp4"  # Set to None or "" for text-only posts

def get_headers():
    return {"Content-Type": "application/json"}

def human_type(text, mistake_chance=0.15):
    keyboard_chars = "abcdefghijklmnopqrstuvwxyz"
    for i, char in enumerate(text):
        if random.random() < 0.05:
            time.sleep(random.uniform(0.5, 1.2))
        if random.random() < mistake_chance and char.isalpha():
            wrong_char = random.choice(keyboard_chars)
            pyautogui.write(wrong_char)
            time.sleep(random.uniform(0.1, 0.4))
            pyautogui.press('backspace')
            time.sleep(random.uniform(0.1, 0.3))
        pyautogui.write(char)
        if char in ".:/@":
            time.sleep(random.uniform(0.2, 0.5))
        elif i > 0 and text[i-1] == char:
            time.sleep(random.uniform(0.05, 0.1))
        else:
            time.sleep(random.uniform(0.04, 0.18))

def is_browser_open_api(profile_id):
    try:
        check_url = f"{API_URL}/api/v1/browser/active"
        params = {"user_id": profile_id}
        resp = requests.get(check_url, params=params, headers=get_headers(), timeout=5).json()
        if resp.get('code') == 0 and resp.get('data', {}).get('status') == 'Active':
            return True
        return False
    except Exception as e:
        print(f"[WARN] Could not check browser status via API: {e}")
        return False

def is_browser_open_cv(profile_name_or_id):
    global _OPEN_PROFILES
    if profile_name_or_id in PROFILE_NAMES:
        profile_name = PROFILE_NAMES[profile_name_or_id]
    else:
        profile_name = profile_name_or_id
    return profile_name in _OPEN_PROFILES or profile_name_or_id in _OPEN_PROFILES

def mark_browser_open(profile_name_or_id):
    global _OPEN_PROFILES
    _OPEN_PROFILES.add(profile_name_or_id)
    if profile_name_or_id in PROFILE_NAMES:
        _OPEN_PROFILES.add(PROFILE_NAMES[profile_name_or_id])

def mark_browser_closed(profile_name_or_id):
    global _OPEN_PROFILES
    _OPEN_PROFILES.discard(profile_name_or_id)
    if profile_name_or_id in PROFILE_NAMES:
        _OPEN_PROFILES.discard(PROFILE_NAMES[profile_name_or_id])

def resolve_profile_id(profile_name_or_id):
    """
    Resolve either profile ID or mapped profile name to profile ID.
    """
    if profile_name_or_id in PROFILE_NAMES:
        return profile_name_or_id

    for pid, pname in PROFILE_NAMES.items():
        if str(profile_name_or_id).lower() == str(pname).lower():
            return pid

    return profile_name_or_id

def get_profile_home_url(profile_name_or_id):
    profile_id = resolve_profile_id(profile_name_or_id)
    if profile_id in PROFILE_HOME_URLS:
        return PROFILE_HOME_URLS[profile_id]
    return f"https://start.adspower.net/?id={profile_id}"

def return_to_profile_home(profile_name_or_id):
    """
    Navigate active profile browser tab back to AdsPower profile home page.
    """
    try:
        url = get_profile_home_url(profile_name_or_id)
        print(f"[INFO] Returning to AdsPower page: {url}")
        time.sleep(0.8)
        pyautogui.hotkey("ctrl", "l")
        time.sleep(0.4)
        pyautogui.write(url, interval=0.03)
        time.sleep(0.2)
        pyautogui.press("enter")
        time.sleep(2)
        return True
    except Exception as e:
        print(f"[WARN] Could not return to AdsPower page: {e}")
        return False

def _focus_existing_cv_window(profile_name, url=None):
    """
    Try to focus an already-open AdsPower profile window in CV mode.
    Returns True only if a matching window was actually focused.
    """
    focused = False

    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir not in sys.path:
            sys.path.insert(0, script_dir)
        from adspower_cv_launcher import AdsPowerLauncher
        launcher = AdsPowerLauncher(debug=True)
        focused = launcher.bring_profile_browser_to_front(profile_name)
    except Exception as e:
        print(f"[WARN] Could not focus by window title: {e}")

    if not focused:
        print("[INFO] Matching existing window not found/focused.")
        return False

    if url:
        print(f"[OK] Navigating to {url}...")
        time.sleep(0.8)
        pyautogui.hotkey("ctrl", "l")
        time.sleep(0.5)
        for char in url:
            pyautogui.write(char)
            time.sleep(0.05)
        pyautogui.press("enter")
        time.sleep(2)

    return True

def open_browser_cv(profile_name, url=None):
    try:
        script_dir = os.path.dirname(os.path.abspath(__file__))
        if script_dir not in sys.path:
            sys.path.insert(0, script_dir)
        from adspower_cv_launcher import AdsPowerLauncher
        launcher = AdsPowerLauncher(debug=True)
        success = launcher.open_profile_by_name(profile_name, url)
        if success:
            mark_browser_open(profile_name)
        else:
            mark_browser_closed(profile_name)
        return success
    except Exception as e:
        print(f"[ERROR] Computer Vision Launch Failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def open_browser_api(profile_id, url=None):
    try:
        if is_browser_open_api(profile_id):
            print(f"[OK] Browser {profile_id} is already open. Reusing existing session.")
            mark_browser_open(profile_id)
            if url:
                print(f"[OK] Navigating to {url}...")
                time.sleep(2)
                pyautogui.hotkey('ctrl', 'l')
                time.sleep(random.uniform(0.8, 1.5))
                human_type(url)
                time.sleep(0.5)
                pyautogui.press('enter')
            return True

        print(f"[OK] Opening AdsPower Profile {profile_id}...")
        api_url = f"{API_URL}/api/v1/browser/start"
        start_params = {
            "user_id": profile_id,
            "headless": 0,
            "clear_cache_after_closing": False
        }
        resp = requests.get(api_url, params=start_params, headers=get_headers(), timeout=10).json()
        if resp.get('code') == 0:
            print("[OK] Browser started successfully!")
            mark_browser_open(profile_id)
            time.sleep(5)
            if url:
                print(f"Navigating to {url}...")
                time.sleep(2)
                pyautogui.hotkey('ctrl', 'l')
                time.sleep(random.uniform(0.8, 1.5))
                human_type(url)
                time.sleep(0.5)
                pyautogui.press('enter')
            return True
        else:
            raise Exception(f"AdsPower Failed: {resp.get('msg')}")
    except Exception as e:
        print(f"Connection Error: {e}")
        raise e

def open_browser(profile_name_or_id, url=None, use_api=None):
    if use_api is None:
        use_api = not USE_CV_LAUNCHER
    if use_api:
        print("Using API method...")
        return open_browser_api(profile_name_or_id, url)
    else:
        print("Using Computer Vision method...")
        if profile_name_or_id in PROFILE_NAMES:
            profile_name = PROFILE_NAMES[profile_name_or_id]
            print(f"   Converted ID '{profile_name_or_id}' -> name '{profile_name}'")
        else:
            profile_name = profile_name_or_id
            print(f"   [WARN] '{profile_name_or_id}' is not in PROFILE_NAMES; window focus matching may fail.")
            print("   [INFO] Add/update PROFILE_NAMES mapping for reliable bring-to-front behavior.")
        return open_browser_cv(profile_name, url)

def close_browser(profile_id):
    ACTUALLY_CLOSE_BROWSERS = False
    if ACTUALLY_CLOSE_BROWSERS:
        print(f"[INFO] Closing browser profile {profile_id}...")
        try:
            close_url = f"{API_URL}/api/v1/browser/stop"
            close_resp = requests.get(
                close_url,
                params={"user_id": profile_id},
                headers=get_headers(),
                timeout=10
            ).json()
            if close_resp.get('code') == 0:
                print(f"[OK] Browser {profile_id} closed successfully")
            else:
                print(f"[WARN] Close response: {close_resp.get('msg', 'Unknown')}")
        except Exception as e:
            print(f"[WARN] Failed to close browser: {e}")
    else:
        print(f"[INFO] Keeping {profile_id} open to save API limit.")

def reset_browser_tracking():
    global _OPEN_PROFILES
    _OPEN_PROFILES.clear()
    print("[OK] Browser tracking state reset.")
def get_open_browsers():
    return list(_OPEN_PROFILES)
