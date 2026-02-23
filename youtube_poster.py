"""
YouTube Shorts Poster - Airtest Version (Updated with Robust Scrolling)
"""

import sys
import os
import time
import pyautogui  # <--- REQUIRED for scrolling

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'utils'))

from airtest.core.api import *
from airtest_helpers import AirtestHelper
import config

auto_setup(__file__, devices=["Windows:///"])

def optional_safe_touch(helper, template_name, **kwargs):
    """Attempt click without crashing when a template is missing."""
    try:
        return helper.safe_touch(template_name, **kwargs)
    except FileNotFoundError:
        return False

def optional_safe_exists(helper, template_name, **kwargs):
    """Attempt existence check without crashing when a template is missing."""
    try:
        return helper.safe_exists(template_name, **kwargs)
    except FileNotFoundError:
        return False

def run_youtube_bot():
    """Main YouTube posting workflow"""
    
    print("=" * 60)
    print("YOUTUBE SHORTS POSTER (AIRTEST)")
    print("=" * 60)
    
    helper = AirtestHelper('youtube', debug=getattr(config, 'DEBUG_MODE', False))
    
    try:
        # [Step 1] Open & Navigate
        print("\n[1/6] Opening AdsPower profile & Navigating to Studio...")
        if not config.open_browser(config.YT_PROFILE_ID, url=config.YT_START_URL):
            raise Exception("Failed to open browser")
        helper.human_delay(5, 8)

        # [Step 2] Click Create
        print("\n[2/6] Looking for 'Create' button...")
        if not helper.safe_touch('create_button', timeout=20):
            print("      'Create' button not found. Trying alternative...")
        helper.human_delay(1, 2)

        # [Step 3] Click Upload Videos
        print("\n[3/6] Clicking 'Upload videos'...")
        if not helper.safe_touch('upload_videos_menu', timeout=10):
            raise Exception("Could not find 'Upload videos' menu item")
        helper.human_delay(2, 4)
        
        # [Step 4] Upload File
        print(f"\n[4/6] Uploading file: {config.YT_VIDEO_PATH}")
        # Using the NEW upload_file method (pyautogui based)
        if not helper.upload_file(config.YT_VIDEO_PATH, 'select_files_button', method="pyautogui"):
            raise Exception("File upload failed")
        
        print("      Waiting for upload processing...")
        helper.human_delay(8, 12)
        
        # [Step 5] Fill Details
        print(f"\n[5/6] Entering Video Details...")
        
        # Title
        if helper.safe_touch('title_box', timeout=10):
            time.sleep(0.5)
            # Triple-click to select all text in the title field
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.3)
            pyautogui.press('backspace')
            time.sleep(0.3)
            # Double-check it's clear
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.2)
            pyautogui.press('backspace')
            time.sleep(0.3)
            helper.paste_text(config.YT_TITLE)
            helper.human_delay(1, 2)
            
        # Description
        if config.YT_DESC and helper.safe_touch('description_box', timeout=5):
             helper.paste_text(config.YT_DESC)

        # --- IMPROVED SCROLLING LOGIC FOR "NOT FOR KIDS" ---
        print("      Searching for 'Not made for kids' button...")
        
        # 1. Move mouse to center of screen to ensure scroll works on the page
        screen_w, screen_h = pyautogui.size()
        pyautogui.moveTo(screen_w // 2, screen_h // 2)
        pyautogui.click() # Click once to focus the content area
        time.sleep(0.5)

        found_radio = False
        
        # 2. Scroll Loop: Look -> Scroll -> Look
        for i in range(10): # Try scrolling 10 times
            if helper.safe_exists('not_for_kids_radio', timeout=1):
                print("      Found button!")
                helper.safe_touch('not_for_kids_radio')
                found_radio = True
                break
            
            print(f"      Scrolling down ({i+1}/10)...")
            pyautogui.scroll(-400) # Negative number scrolls DOWN
            time.sleep(1.5) # Wait for scroll animation to settle
            
        if not found_radio:
            print("⚠️ WARNING: Could not find 'Not made for kids' button even after scrolling.")
            print("   Trying blind PageDown as last resort...")
            keyevent("{PGDN}")
            time.sleep(1)
            helper.safe_touch('not_for_kids_radio', timeout=2)

        # [Step 6] Navigation & Publish
        print("\n[6/6] Navigating to Publish...")
        
        # Click Next 3 times
        for i in range(3):
            print(f"      Clicking Next ({i+1}/3)...")
            if not helper.safe_touch('next_button', timeout=10):
                # If Next hidden, scroll down
                pyautogui.scroll(-300)
                helper.safe_touch('next_button', timeout=5)
            helper.human_delay(2, 3)

        # Select 'Public'
        print("      Selecting 'Public' visibility...")
        if not helper.safe_touch('public_radio', timeout=10):
            # Might need to scroll up/down if not visible
            pyautogui.scroll(300) 
            helper.safe_touch('public_radio', timeout=5)
        helper.human_delay(1, 2)

        # Click Publish
        print("      Clicking PUBLISH...")
        if not helper.safe_touch('publish_button', timeout=10):
            raise Exception("Publish button not found")

        # Verify / Close dialog
        print("\n[OK] Verifying publication and closing dialog...")
        published = optional_safe_exists(helper, "video_published_text", timeout=20)

        closed = optional_safe_touch(helper, "close_button", timeout=8, threshold=0.75)
        if closed:
            print("      Closed processing dialog.")
            published = True
        else:
            print("      Close button not found. Trying ESC fallback...")
            pyautogui.press("esc")
            time.sleep(1)

        if published:
            print("\nSUCCESS: YouTube Short published!")
        else:
            print("\nWARNING: Could not verify publication explicitly.")
            
    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot('youtube_error')
        raise
    
    finally:
        print("\nReturning to AdsPower profile page...")
        config.return_to_profile_home(config.YT_PROFILE_ID)
        print("\nClosing browser...")
        config.close_browser(config.YT_PROFILE_ID)

if __name__ == "__main__":
    run_youtube_bot()
