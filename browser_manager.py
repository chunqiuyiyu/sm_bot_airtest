# airtest_sm_bot/browser_manager.py
import requests
import time
import random
import pyautogui
import sys
import os
import config
from airtest_helpers import human_type

_OPEN_PROFILES = set()

def get_headers():
    return {"Content-Type": "application/json"}

def is_browser_open_api(profile_id):
    try:
        check_url = f"{config.API_URL}/api/v1/browser/active"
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
    profile_name = config.PROFILE_NAMES.get(profile_name_or_id, profile_name_or_id)
    return profile_name in _OPEN_PROFILES or profile_name_or_id in _OPEN_PROFILES

def mark_browser_open(profile_name_or_id):
    global _OPEN_PROFILES
    _OPEN_PROFILES.add(profile_name_or_id)
    if profile_name_or_id in config.PROFILE_NAMES:
        _OPEN_PROFILES.add(config.PROFILE_NAMES[profile_name_or_id])

def mark_browser_closed(profile_name_or_id):
    global _OPEN_PROFILES
    _OPEN_PROFILES.discard(profile_name_or_id)
    if profile_name_or_id in config.PROFILE_NAMES:
        _OPEN_PROFILES.discard(config.PROFILE_NAMES[profile_name_or_id])

def resolve_profile_id(profile_name_or_id):
    if profile_name_or_id in config.PROFILE_NAMES:
        return profile_name_or_id
    for pid, pname in config.PROFILE_NAMES.items():
        if str(profile_name_or_id).lower() == str(pname).lower():
            return pid
    return profile_name_or_id

def get_profile_home_url(profile_name_or_id):
    profile_id = resolve_profile_id(profile_name_or_id)
    return config.PROFILE_HOME_URLS.get(profile_id, f"https://start.adspower.net/?id={profile_id}")

def return_to_profile_home(profile_name_or_id):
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
        return False

def open_browser_api(profile_id, url=None):
    try:
        if is_browser_open_api(profile_id):
            print(f"[OK] Browser {profile_id} is already open. Reusing session.")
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
        api_url = f"{config.API_URL}/api/v1/browser/start"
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
        use_api = not config.USE_CV_LAUNCHER
    if use_api:
        print("Using API method...")
        return open_browser_api(profile_name_or_id, url)
    else:
        print("Using Computer Vision method...")
        profile_name = config.PROFILE_NAMES.get(profile_name_or_id, profile_name_or_id)
        return open_browser_cv(profile_name, url)

def close_browser(profile_name_or_id):
    """
    Instead of actually closing the browser (to save API limits), 
    we keep it open but minimize it to clear up the desktop.
    """
    print(f"\n[INFO] Keeping {profile_name_or_id} open to save API limit, but minimizing it.")
    
    # Resolve the profile name so we know what window title to look for
    profile_name = config.PROFILE_NAMES.get(profile_name_or_id, profile_name_or_id)
    
    try:
        # Check if PyAutoGUI has the window management features available
        get_all_windows = getattr(pyautogui, "getAllWindows", None)
        
        if callable(get_all_windows):
            windows = get_all_windows()
            for window in windows:
                title = (getattr(window, "title", "") or "").strip().lower()
                
                # If the window title matches our profile and it's not already minimized
                if profile_name.lower() in title and not getattr(window, "isMinimized", False):
                    window.minimize()
                    print(f"   🔽 Successfully minimized window: '{getattr(window, 'title', '')}'")
                    return
                    
    except Exception as e:
        print(f"   ⚠️ Could not minimize window via API: {e}")
        
    # Fallback: If window matching fails, use the Windows keyboard shortcut 
    # to minimize whatever the currently active window is
    print("   🔽 Using Windows keyboard shortcut to minimize active window...")
    pyautogui.hotkey('win', 'down')
    time.sleep(0.5)
    pyautogui.hotkey('win', 'down')  # Pressed twice in case the window was maximized
def reset_browser_tracking():
    global _OPEN_PROFILES
    _OPEN_PROFILES.clear()
    print("[OK] Browser tracking state reset.")

def get_open_browsers():
    return list(_OPEN_PROFILES)