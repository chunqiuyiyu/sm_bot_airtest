"""
Twitter/X Poster - Airtest Version (FINAL ROBUST)
Features: Pop-up Browser + Human Typing + Shortcuts + Paste Support
"""

import sys
import os
import time
import pyautogui

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'utils'))

from airtest.core.api import *
from airtest_helpers import AirtestHelper
import config

# Initialize Airtest
auto_setup(__file__, devices=["Windows:///"])

def force_navigate_twitter():
    """
    Forces the browser to focus and navigates to Twitter using human typing.
    Matches the robust behavior of the TikTok bot.
    """
    print("      Force-navigating to Twitter...")
    
    # 1. Focus Window (Click Center of Screen)
    # This is the "Pop Up" magic that was missing!
    sw, sh = pyautogui.size()
    pyautogui.click(sw//2, sh//2) 
    time.sleep(0.5)
    
    # 2. Highlight URL Bar
    pyautogui.hotkey('ctrl', 'l')
    time.sleep(1.0)
    
    # 3. Human Type the URL
    target_url = "https://x.com/home"
    try:
        config.human_type(target_url, mistake_chance=0.05)
    except AttributeError:
        # Fallback if config isn't updated
        pyautogui.write(target_url, interval=0.1)
    
    time.sleep(0.5)
    pyautogui.press('enter')

def run_twitter_bot():
    print("=" * 60)
    print("TWITTER/X POSTER (FINAL ROBUST)")
    print("=" * 60)
    
    helper = AirtestHelper('twitter', debug=True)

    try:
        # [Step 1] Open Browser (No URL passed, we handle it manually)
        print("\n[1/5] Opening AdsPower...")
        if not config.open_browser(config.TWITTER_PROFILE_ID, url=None):
            raise Exception("Failed to open browser")
        
        # [Step 2] FORCE FOCUS & NAVIGATE
        # This brings the window to the front and types the website
        force_navigate_twitter()
        
        print("      Waiting for Twitter to load...")
        helper.human_delay(8, 12)
        
        # [Step 3] Open Compose Window
        print("\n[2/5] Opening tweet composer...")
        
        # Check if the text box is already there (e.g. on homepage)
        if helper.safe_exists('tweet_text_area', timeout=5):
            print("      Compose area already visible.")
        else:
            # If not, try clicking the "Post" button
            print("      Compose area not found. Looking for 'Post' button...")
            if helper.safe_touch('tweet_compose_button', timeout=5):
                helper.human_delay(2, 3)
            else:
                # Fallback: Press 'N' (Twitter shortcut for New Tweet)
                print("      ⚠️ Button not found. Using keyboard shortcut 'N'...")
                pyautogui.press('n')
                time.sleep(3)
        
        # [Step 4] Upload Media (If exists)
        if config.TWITTER_MEDIA_PATH:
            print(f"\n[3/5] Uploading media: {config.TWITTER_MEDIA_PATH}")
            # Try to click the small image icon
            if helper.upload_file(config.TWITTER_MEDIA_PATH, 'file_input', method="pyautogui"):
                print("      Waiting for media preview...")
                helper.human_delay(5, 7)
            else:
                print("      ⚠️ Media upload skipped (Icon not found)")
        else:
            print("\n[3/5] No media to upload, skipping...")
        
        # [Step 5] Type Tweet (Paste Method)
        print(f"\n[4/5] Entering tweet text...")
        # Try to click the text area to focus it
        if helper.safe_touch('tweet_text_area', timeout=5):
            helper.paste_text(config.TWITTER_CAPTION)
            helper.human_delay(2, 4)
        else:
            # If we can't find the image match, assume focus is already there (from 'N' key)
            print("      ⚠️ Text area recognition failed. Pasting blindly...")
            helper.paste_text(config.TWITTER_CAPTION)
            helper.human_delay(2, 4)
        
        # [Step 6] Click Post
        print("\n[5/5] Clicking Post...")
        
        # Wait a moment for the button to turn blue (active)
        time.sleep(2)
        
        if helper.safe_touch('post_button', timeout=5):
            print("      Clicked 'Post' button.")
        else:
            # Fallback: Ctrl + Enter (Universal shortcut to send)
            print("      ⚠️ Post button not found. Using shortcut 'Ctrl+Enter'...")
            pyautogui.hotkey('ctrl', 'enter')
        
        # Verify Success
        print("\n✓ Verifying publication...")
        result = helper.verify_success(
            success_templates=['toast_notification'],
            timeout=15
        )
        
        if result == 'success':
            print("\n✅ SUCCESS: Tweet published!")
        else:
            # If the text area disappears, it usually means it posted
            if not helper.safe_exists('tweet_text_area', timeout=3):
                print("\n✅ SUCCESS: Compose window closed (Implicit Success)")
            else:
                print("\n⚠️  WARNING: Could not verify publication explicitly.")

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot('twitter_error')
        raise
    
    finally:
        # Don't close if you are testing limits
        config.close_browser(config.TWITTER_PROFILE_ID)

if __name__ == "__main__":
    run_twitter_bot()