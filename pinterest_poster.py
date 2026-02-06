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
        if helper.safe_touch('title_field', timeout=15):
            helper.paste_text(config.PIN_TITLE) #
            helper.human_delay(1, 2)
        
        # Step 4: Fill description
        print(f"\n[4/6] Entering description...")
        pyautogui.press('tab')
        time.sleep(0.5)
        helper.paste_text(config.PIN_DESCRIPTION) #
        helper.human_delay(1, 2)
        
        # Step 5: Select board
        print(f"\n[5/6] Selecting board: '{config.PIN_BOARD}'")
        if helper.safe_touch('board_dropdown', timeout=10):
            helper.human_delay(1, 2)
            if helper.safe_touch('board_search_field', timeout=5):
                helper.paste_text(config.PIN_BOARD)
                helper.human_delay(2, 3)
                pyautogui.press('enter')
        
        # Step 6: Publish
        print("\n[6/6] Publishing pin...")
        if not helper.safe_touch('publish_button', timeout=10):
            raise Exception("Publish button not found")
        
        print("\n✓ Verifying publication...")
        result = helper.verify_success(success_templates=['saved_text'], timeout=30)
        if result == 'success':
            print("\n✅ SUCCESS: Pinterest pin published!")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot('pinterest_error')
        raise
    finally:
        config.close_browser(config.PIN_PROFILE_ID)

if __name__ == "__main__":
    run_pinterest_bot()