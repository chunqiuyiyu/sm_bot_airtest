
import time
import pyautogui
import browser_manager

def perform_google_hop(helper, search_term, result_template):
    """
    Bypass security by going to Google -> Searching -> Clicking Result via Airtest.

    
    """
    print(f"      Performing 'Google Hop' for {search_term}...")
    
    # 1. Immediately type the search term (Google auto-focuses the search box)
    print(f"      Searching for '{search_term}'...")
    browser_manager.human_type(search_term)
    time.sleep(0.5)
    pyautogui.press('enter')
    
    print("      Waiting for search results...")
    time.sleep(3) 
    
    # 2. Click the result using Airtest
    print(f"      Looking for search result link: {result_template}...")
    if helper.safe_touch(result_template, timeout=10):
        print(f"      ✅ Successfully clicked {search_term} link.")
    else:
        print(f"      ⚠️ Could not find the Airtest template '{result_template}' on screen.")