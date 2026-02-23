"""
Pinterest Idea Pin Poster - Airtest Version (Fixed Pop-up)
"""
import sys
import os
import time
import pyautogui

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'utils'))

from airtest.core.api import *
from airtest_helpers import AirtestHelper
import config

auto_setup(__file__, devices=["Windows:///"])

def run_pinterest_bot():
    print("=" * 60)
    print("PINTEREST IDEA PIN POSTER (AIRTEST)")
    print("=" * 60)
    
    helper = AirtestHelper('pinterest', debug=True)
    PINTEREST_URL = "https://www.pinterest.com/pin-builder/"

    try:
        # [Step 1] Open & Pop-up
        print("\n[1/6] Opening AdsPower & Navigating to Pinterest...")
        if not config.open_browser(config.PIN_PROFILE_ID, url=PINTEREST_URL):
            raise Exception("Failed to open browser")
        
        helper.human_delay(8, 12)
        
        # Step 2: Upload file
        print(f"\n[2/6] Uploading file: {config.PIN_MEDIA_PATH}")
        if not helper.upload_file(config.PIN_MEDIA_PATH, 'file_input', method="pyautogui"):
            raise Exception("File upload failed")
        
        helper.human_delay(10, 15)
        
        # Step 3: Fill title (Paste method)
        print(f"\n[3/6] Entering title...")
        title_focused = False
        for i in range(6):
            if helper.safe_touch('title_field', timeout=4):
                title_focused = True
                break
            if helper.safe_touch('title_field', timeout=2, threshold=0.7):
                title_focused = True
                break
            print(f"   [WARN] Title field not found; scrolling down ({i+1}/6)...")
            pyautogui.scroll(-400)
            time.sleep(0.8)

        if not title_focused and helper.safe_touch('description_field', timeout=5):
            pyautogui.hotkey('shift', 'tab')
            time.sleep(0.3)
            title_focused = True
        elif not title_focused:
            print("   [WARN] Title field still not found; attempting to focus with TAB")
            pyautogui.press('tab')
            time.sleep(0.3)
            title_focused = True

        if title_focused:
            helper.paste_text(config.PIN_TITLE)
            helper.human_delay(1, 2)
        
        # Step 4: Fill description
        print(f"\n[4/6] Entering description...")
        desc_focused = False
        for i in range(6):
            if helper.safe_touch('description_field', timeout=4):
                desc_focused = True
                break
            if helper.safe_touch('description_field', timeout=2, threshold=0.7):
                desc_focused = True
                break
            print(f"   [WARN] Description field not found; scrolling down ({i+1}/6)...")
            pyautogui.scroll(-400)
            time.sleep(0.8)

        if not desc_focused:
            print("   [WARN] Description field still not found; attempting to focus with TAB")
            pyautogui.press('tab')
            time.sleep(0.3)
            desc_focused = True

        if desc_focused:
            helper.paste_text(config.PIN_DESCRIPTION)
            helper.human_delay(1, 2)
        
         # Step 5: Select board
        print(f"\n[5/6] Selecting board: '{config.PIN_BOARD}'")
        if helper.safe_touch('board_dropdown', timeout=10):
            helper.human_delay(1.5, 2.5)
            
            # After clicking dropdown, Pinterest focuses a search field automatically.
            # Try clicking the search field template first; if not found, just type directly.
            helper.safe_touch('board_search_field', timeout=3)  # optional, non-blocking
            time.sleep(0.5)

            # Ensure focus by clicking the center of where the search box appears,
            # then paste the board name
            import pyperclip
            pyperclip.copy(config.PIN_BOARD)
            time.sleep(0.3)
            pyautogui.hotkey('ctrl', 'v')
            helper.human_delay(2, 3)

            # Wait for board option to appear and press Enter (or click first result)
            if not helper.safe_touch('board_option', timeout=5):
                pyautogui.press('enter')
        else:
            print("   [WARN] Board dropdown not found, skipping board selection")

        # Step 6: Publish
        print("\n[6/6] Publishing pin...")
        if not helper.safe_touch('publish_button', timeout=10):
            raise Exception("Publish button not found")
        
        # Verification (fallback if saved_text template doesn't exist)
        helper.human_delay(3, 5)
        saved_text_path = os.path.join('templates', 'pinterest', 'saved_text.png')
        if os.path.exists(saved_text_path):
            print("\nVerifying publication...")
            result = helper.verify_success(success_templates=['saved_text'], timeout=30)
            if result == 'success':
                print("\n[OK] SUCCESS: Pinterest pin published!")
            else:
                print("\n[WARN] Could not verify publication explicitly.")
        else:
            print("\nVerifying publication (fallback)...")
            if not helper.safe_exists('publish_button', timeout=5):
                print("\n[OK] Publish button gone (likely published).")
            else:
                print("\n[WARN] Publish button still visible - check manually.")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot('pinterest_error')
        raise
    finally:
        print("\nReturning to AdsPower profile page...")
        config.return_to_profile_home(config.PIN_PROFILE_ID)
        config.close_browser(config.PIN_PROFILE_ID)

if __name__ == "__main__":
    run_pinterest_bot()
