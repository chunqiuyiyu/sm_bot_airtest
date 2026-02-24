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
