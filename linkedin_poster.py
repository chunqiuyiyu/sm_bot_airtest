"""
LinkedIn Video Poster - Airtest Version (Fixed Pop-up)
"""
import sys
import os

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'utils'))

from airtest.core.api import *
from airtest_helpers import AirtestHelper
import config
import browser_manager

auto_setup(__file__, devices=["Windows:///"])

def run_linkedin_bot():
    print("=" * 60)
    print("LINKEDIN VIDEO POSTER (AIRTEST)")
    print("=" * 60)
    
    helper = AirtestHelper('linkedin', debug=True)
    LINKEDIN_URL = "https://www.linkedin.com/feed/"

    try:
        # [Step 1] Open & Pop-up (Crucial Fix)
        print("\n[1/6] Opening AdsPower & Navigating to LinkedIn...")
        # Passing url=LINKEDIN_URL forces the browser to focus and pop up
        if not browser_manager.open_browser(config.LI_PROFILE_ID, url=LINKEDIN_URL):
            raise Exception("Failed to open browser")
        
        helper.human_delay(8, 12)

        # Step 2: Click "Video" button
        print("\n[2/6] Clicking 'Video' button...")
        if not helper.safe_touch('video_button', timeout=20):
            raise Exception("Video button not found")
        helper.human_delay(2, 4)
        
        # Step 3: Upload file (Using pyautogui for reliability)
        print(f"\n[3/6] Uploading file: {config.LI_MEDIA_PATH}")
        if not helper.upload_file(config.LI_MEDIA_PATH, 'file_input_trigger', method="pyautogui"):
            raise Exception("File upload failed")
        
        print("      Waiting for upload preview...")
        helper.human_delay(10, 15)
        
        # Step 4: Click "Next" on preview screen
        print("\n[4/6] Clicking 'Next' on preview...")
        if helper.safe_touch('next_button_preview', timeout=15):
            helper.human_delay(2, 4)
        
        # Step 5: Enter caption (Using paste method for spaces)
        print(f"\n[5/6] Entering caption...")
        if helper.safe_touch('caption_editor', timeout=15):
            helper.paste_text(config.LI_CAPTION) #
            helper.human_delay(2, 4)
        
        # Step 6: Click Post
        print("\n[6/6] Clicking Post...")
        if not helper.safe_touch('post_button', timeout=10):
            raise Exception("Post button not found")
        
        print("\n✓ Verifying publication...")
        result = helper.verify_success(success_templates=['post_successful_text'], timeout=20)
        if result == 'success':
            print("\n✅ SUCCESS: LinkedIn video published!")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot('linkedin_error')
        raise
    finally:
        print("\nReturning to AdsPower profile page...")
        browser_manager.return_to_profile_home(config.LI_PROFILE_ID)
        browser_manager.close_browser(config.LI_PROFILE_ID)

if __name__ == "__main__":
    run_linkedin_bot()
