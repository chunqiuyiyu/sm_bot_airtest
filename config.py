import requests
import time
import random
import pyautogui

# --- ADSPOWER SETTINGS ---
API_URL = "http://127.0.0.1:50325"

def get_headers():
    return {"Content-Type": "application/json"}

def human_type(text, mistake_chance=0.15):
    """Types like a real human with typos and variable speed"""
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

def open_browser(profile_id, url=None):
    """Smart Open with Safety Checks"""
    try:
        check_url = f"{API_URL}/api/v1/browser/active"
        params = {"user_id": profile_id}
        
        is_open = False
        try:
            resp = requests.get(check_url, params=params, headers=get_headers(), timeout=5).json()
            if resp.get('code') == 0 and resp.get('data', {}).get('status') == 'Active':
                print(f"✅ Browser {profile_id} is already open. Attaching...")
                is_open = True
        except:
            pass

        if not is_open:
            print(f"--- Opening AdsPower Profile {profile_id} ---")
            api_url = f"{API_URL}/api/v1/browser/start"
            start_params = {
                "user_id": profile_id,
                "headless": 0,
                "clear_cache_after_closing": False
            }
            resp = requests.get(api_url, params=start_params, headers=get_headers(), timeout=10).json()

            if resp.get('code') == 0:
                print("✅ Browser started successfully!")
                time.sleep(5)
            else:
                raise Exception(f"AdsPower Failed: {resp.get('msg')}")
        
        if url:
            print(f"🔍 Navigating to {url}...")
            time.sleep(2)
            pyautogui.hotkey('ctrl', 'l')
            time.sleep(random.uniform(0.8, 1.5))
            human_type(url)
            time.sleep(0.5)
            pyautogui.press('enter')
            
        return True
            
    except Exception as e:
        print(f"Connection Error: {e}")
        raise e

def close_browser(profile_id):
    print(f"⚠️ Keeping {profile_id} open to save API limit.")
    pass