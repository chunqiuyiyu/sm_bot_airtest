
import sys
import os
import time
import pyautogui

# Try to import clipboard tool
try:
    import pyperclip
    HAS_CLIPBOARD = True
except ImportError:
    HAS_CLIPBOARD = False

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'utils'))

from airtest.core.api import *
from airtest_helpers import AirtestHelper
import config

# Initialize Airtest
auto_setup(__file__, devices=["Windows:///"])


def navigate_via_google_search():
    """
    Bypass potential 'Access Denied' / bot-detection by going:
      Google -> Search "facebook" -> Click first result
    This adds a Referer header which makes the session look organic.
    """
    print("      Performing 'Google Hop' to bypass security...")

    sw, sh = pyautogui.size()

    # 1. Navigate to Google
    pyautogui.hotkey('ctrl', 'l')
    time.sleep(1)
    config.human_type("google.com")
    pyautogui.press('enter')

    print("      Waiting for Google to load...")
    time.sleep(3)

    # 2. Click center to ensure focus, then search
    pyautogui.click(sw // 2, sh // 2)
    time.sleep(0.5)

    print("      Searching for Facebook...")
    config.human_type("facebook")
    time.sleep(0.5)
    pyautogui.press('enter')
    time.sleep(3)  # Wait for search results

    # 3. Click first result (coordinate-based, most reliable)
    print("      Clicking first result (Coordinate Method)...")

    # Left side ~18% of screen width, ~32% down — typically hits first result title
    target_x = int(sw * 0.18)
    target_y = int(sh * 0.32)

    pyautogui.moveTo(target_x, target_y)
    time.sleep(0.5)
    pyautogui.click()

    # Second attempt slightly lower in case first missed
    time.sleep(0.5)
    pyautogui.moveTo(target_x, target_y + 60)
    pyautogui.click()

    print("      Navigation click attempt complete.")


def run_facebook_bot():
    print("=" * 60)
    print("FACEBOOK POSTER (GOOGLE BYPASS MODE)")
    print("=" * 60)

    print("[INFO] Google-hop bypass active")
    print("[INFO] Bot will open/focus AdsPower profile browser automatically.")
    print("=" * 60)

    if not HAS_CLIPBOARD:
        print("[WARN] 'pyperclip' not installed. Emojis/spaces might fail.")

    for i in range(5, 0, -1):
        print(f"Starting in {i}...")
        time.sleep(1)

    helper = AirtestHelper('facebook', debug=True)

    try:
        # ── [Step 1] Open AdsPower profile, land on Google ──────────────────
        print("\n[1/6] Opening AdsPower profile browser (starting at Google)...")
        if not config.open_browser(config.FB_PROFILE_ID, url="https://www.google.com"):
            raise Exception("Failed to open/focus AdsPower browser")
        helper.human_delay(4, 6)

        # Ensure the browser content area has focus
        sw, sh = pyautogui.size()
        pyautogui.click(sw // 2, sh // 2)
        time.sleep(0.5)

        # ── [Step 2] Google Hop → Facebook ──────────────────────────────────
        navigate_via_google_search()

        print("      Waiting for Facebook to load...")
        helper.human_delay(8, 12)

        # Fallback: direct navigation if Google hop didn't land on Facebook
        if not helper.safe_exists('whats_on_your_mind', timeout=5):
            print("[WARN] Google hop may have failed. Trying direct navigation...")
            pyautogui.hotkey('ctrl', 'l')
            time.sleep(0.8)
            config.human_type("https://www.facebook.com")
            pyautogui.press('enter')
            helper.human_delay(8, 10)

        # ── [Step 3] Open "Create Post" dialog ──────────────────────────────
        print("\n[3/6] Opening Create Post dialog...")

        # Primary: click the "What's on your mind?" prompt on the feed
        if helper.safe_touch('whats_on_your_mind', timeout=15):
            print("      Clicked 'What's on your mind?' prompt.")
            helper.human_delay(2, 3)
        else:
            print("[WARN] Prompt not found. Trying scroll-up + retry...")
            pyautogui.hotkey('ctrl', 'Home')
            time.sleep(1)
            if not helper.safe_touch('whats_on_your_mind', timeout=8):
                raise Exception("Could not open Create Post dialog")

        # ── [Step 4] (Optional) Upload photo / video ─────────────────────────
        has_media = False
        if hasattr(config, 'FB_MEDIA_PATH') and config.FB_MEDIA_PATH:
            print(f"\n[4/6] Uploading media: {config.FB_MEDIA_PATH}")

            # Look for the photo/video icon inside the dialog
            upload_success = False
            for attempt in range(3):
                if helper.upload_file(
                    config.FB_MEDIA_PATH,
                    'photo_video_button',   # template: the camera/photo icon
                    method="pyautogui",
                    threshold=0.65
                ):
                    upload_success = True
                    break
                print(f"      Retry upload ({attempt + 1}/3)...")
                time.sleep(2)

            if not upload_success:
                print("[WARN] Media upload failed. Continuing as text-only post.")
            else:
                has_media = True
                print("      Waiting for media to process...")
                helper.human_delay(8, 12)
        else:
            print("\n[4/6] No media path set — text-only post.")
            # Text-only: need to click into the text area to get focus
            has_media = False

        # ── [Step 5] Enter post text ─────────────────────────────────────────
        print(f"\n[5/6] Entering post text...")
        if not has_media:
            # No upload happened — click the text area to focus it first
            print("      Clicking post text area to focus...")
            if not helper.safe_touch('post_text_area', timeout=10):
                print("      Template not found. Using coordinate fallback...")
                pyautogui.click(sw // 2, int(sh * 0.42))
                time.sleep(0.5)
            helper.human_delay(0.5, 1)
        else:
            # After upload the dialog text area already has focus — paste straight away
            print("      Cursor already in text area after upload — pasting directly.")
            helper.human_delay(0.5, 1)
        helper.paste_text(config.FB_CAPTION)
        helper.human_delay(2, 3)

        # ── [Step 6] Click Post ──────────────────────────────────────────────
        print("\n[6/6] Clicking Post button...")

        if helper.safe_touch('post_button', timeout=10):
            print("      Clicked Post button.")
        else:
            # Fallback: the Post button is typically at ~50% x, ~85% y of dialog
            print("      Post button template not found. Trying coordinate fallback...")
            pyautogui.click(int(sw * 0.50), int(sh * 0.85))
            time.sleep(1)

        # ── Verify ───────────────────────────────────────────────────────────
        print("\n✔ Verifying publication...")
        helper.human_delay(3, 5)

        # Success indicators: dialog closes (whats_on_your_mind reappears on feed)
        # or a toast notification appears
        posted = False
        if helper.safe_exists('whats_on_your_mind', timeout=10):
            print("      Create Post dialog closed — post likely published.")
            posted = True
        elif helper.safe_exists('post_success_toast', timeout=5):
            print("      Success toast detected.")
            posted = True

        if posted:
            print("\n✅ SUCCESS: Facebook post published!")
        else:
            print("\n[WARN] Could not explicitly verify publication — check browser manually.")
            helper.error_screenshot('facebook_verify_uncertain')

    except Exception as e:
        print(f"\n❌ ERROR: {e}")
        helper.error_screenshot('facebook_error')
        raise

    finally:
        print("\nReturning to AdsPower profile page...")
        config.return_to_profile_home(config.FB_PROFILE_ID)
        print("\nClosing browser...")
        config.close_browser(config.FB_PROFILE_ID)

if __name__ == "__main__":
    run_facebook_bot()
