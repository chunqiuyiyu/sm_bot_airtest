# Multi-Account Social Media Scheduler - Complete Setup Guide

## 🎯 System Overview

This is an automated social media posting system that supports multiple accounts across 5 platforms:
- YouTube Shorts
- Twitter/X
- LinkedIn Video
- TikTok
- Pinterest Idea Pins

### Key Features
✅ Multiple accounts per platform
✅ Randomized posting times per account
✅ Smart retry logic for failed posts
✅ Image-based automation (Airtest)
✅ Clipboard paste support (handles emojis & spaces)
✅ Database-driven scheduling
✅ Auto-detection of new videos

---

## 📋 Prerequisites

### 1. Software Requirements
- **Windows 10/11** (Required for Airtest automation)
- **PostgreSQL 12+** installed and running
- **Python 3.8+** installed
- **AdsPower Browser** installed and configured
- **pgAdmin** (for database management)

### 2. Python Packages
```bash
pip install psycopg2 airtest requests pyautogui pyperclip tabulate
```

### 3. AdsPower Setup
- Create browser profiles for each account
- Note down each profile's ID (looks like: `k19bbcoh`)
- Make sure each profile is logged into the respective platform

---

## 🚀 Installation Steps

### Step 1: Database Setup

1. **Open pgAdmin** and create a new database:
   ```sql
   CREATE DATABASE sm_bot;
   ```

2. **Update db_config.py** with your credentials:
   ```python
   DB_HOST = "localhost"
   DB_NAME = "sm_bot"
   DB_USER = "postgres"
   DB_PASS = "YourPasswordHere"  # ← Change this!
   DB_PORT = "5432"
   ```

3. **Run the SQL schema**:
   - Open `database_schema.sql` in pgAdmin
   - Select the `sm_bot` database
   - Click Execute (F5)
   - Verify all tables were created

### Step 2: Verify Installation

Run the verification script:
```bash
python setup_verify.py
```

This will check:
- ✅ Python dependencies
- ✅ Required files
- ✅ Database connection
- ✅ Database tables

**All checks must pass before proceeding!**

### Step 3: Configure Accounts

Run the account manager:
```bash
python account_manager.py
```

For each account:
1. Select platform (1-5)
2. Enter account name (e.g., "Main Channel", "@username")
3. Enter BitBrowser Profile ID
4. Confirm

**Repeat for all accounts you want to use.**

---

## 📹 Adding Videos to Queue

### Method 1: Interactive Mode
```bash
python add_video.py
```

Follow the prompts:
1. Enter full path to video file
2. Enter title/caption
3. (Optional) Enter description
4. (Optional) Enter link

### Method 2: Batch Mode

Edit `add_video.py` batch_add() function:
```python
videos = [
    {
        "path": r"C:\Videos\video1.mp4",
        "title": "Amazing Content! 🔥",
        "desc": "Check this out! #viral",
        "link": "https://example.com"
    },
    # Add more videos...
]
```

Run:
```bash
python add_video.py --batch
```

### Method 3: Programmatic

```python
from add_video import add_video_to_queue

add_video_to_queue(
    video_path=r"C:\Videos\test.mp4",
    title="My Video Title",
    description="Optional description",
    link="https://example.com"
)
```

---

## 🤖 Running the Scheduler

### Start the Scheduler
```bash
python db_scheduler_airtest.py
```

The scheduler will:
1. ✅ Check for new videos in queue
2. ✅ Create random posting times for all enabled accounts
3. ✅ Wait until scheduled time
4. ✅ Execute posting bot for each account
5. ✅ Retry failed posts (up to 3 times)
6. ✅ Repeat every 5 minutes

### What Happens:
```
🆕 New job detected: #123
📅 Creating schedules for Job #123 across 5 accounts:
   ✅ YouTube Shorts (Main Channel): 02:30 PM on Feb 06
   ✅ Twitter (@myhandle): 03:45 PM on Feb 06
   ✅ LinkedIn Video (Professional): 11:20 AM on Feb 06
   ✅ TikTok (@username): 06:15 PM on Feb 06
   ✅ Pinterest Idea (Main Board): 01:50 PM on Feb 06

⏰ No posts ready. Next check in 5 minutes... (11:05 AM)

🎬 POSTING NOW
   Platform: LinkedIn Video
   Account: Professional
   Job ID: #123
   Title: Amazing Content! 🔥
   Scheduled: 11:20 AM
   Actual: 11:20 AM
   
[1/6] Opening AdsPower & Navigating...
[2/6] Clicking 'Video' button...
[3/6] Uploading file...
[4/6] Entering caption...
[5/6] Clicking Post...

✅ SUCCESS: LinkedIn video published!
```

---

## 🔧 Utility Scripts

### Force Reset AdsPower Profile
If a browser gets stuck:
```bash
python force_reset.py              # Reset shared profile
python force_reset.py PROFILE_ID   # Reset specific profile
python force_reset.py --all        # Reset all profiles
```

### Account Management
```bash
python account_manager.py
```
Options:
1. Add new account
2. List all accounts
3. Enable/Disable account
4. Delete account

### Verify Templates
Templates are pre-included in the repository. Check they exist:
```bash
dir templates\youtube  # Windows
ls templates/youtube/  # Mac/Linux
```

You should see .png files for each UI element.

---

## 📊 Monitoring & Database Queries

### Check Upcoming Posts
```sql
SELECT * FROM v_upcoming_posts 
WHERE scheduled_time <= NOW() + INTERVAL '24 hours';
```

### Check Failed Posts
```sql
SELECT * FROM v_upcoming_posts 
WHERE retry_count > 0 AND posted = FALSE;
```

### Posting Statistics
```sql
SELECT * FROM v_posting_stats;
```

### Queue Status
```sql
SELECT * FROM v_queue_status;
```

### Reset Failed Posts for Retry
```sql
UPDATE platform_schedules 
SET retry_count = 0, error_message = NULL 
WHERE posted = FALSE AND retry_count > 0;
```

---

## 🐛 Troubleshooting

### Issue: "Database Connection Failed"
**Solution:**
1. Check PostgreSQL is running
2. Verify credentials in `db_config.py`
3. Confirm database `sm_bot` exists
4. Test with: `python setup_verify.py`

### Issue: "Template Not Found"
**Solution:**
1. Verify `templates/{platform}/` folder exists
2. Check that .png files are in the folders
3. Re-clone repository if templates are missing
4. Ensure you downloaded the complete repository

### Issue: "Browser Doesn't Pop Up"
**Solution:**
1. AdsPower must be running
2. Profile ID must be correct
3. Try manual open first
4. Check `config.py` API_URL is correct

### Issue: "Text Has Missing Spaces or Emojis"
**Solution:**
✅ Already fixed! The system uses `paste_text()` method which handles:
- Emojis (🔥 💯 ✨)
- Special characters
- Spaces
- Long text

### Issue: "Post Button Not Found"
**Solution:**
1. Page might not be fully loaded - increase delays in config
2. UI might have changed - recapture template
3. Try scrolling - some buttons are off-screen
4. Check debug screenshots in `screenshots/` folder

### Issue: "Copyright Check Failed on TikTok"
**Solution:**
- Use original content only
- Avoid copyrighted music
- System includes `copyright_check` template for detection

---

## 📁 File Structure

```
project/
├── config.py                  # Global settings & AdsPower functions
├── db_config.py              # Database credentials
├── database_schema.sql       # PostgreSQL schema
├── setup_verify.py          # Verification script
│
├── account_manager.py       # Add/manage accounts
├── add_video.py            # Add videos to queue
├── db_scheduler_airtest.py # Main scheduler
├── force_reset.py          # AdsPower profile reset
│
├── airtest_helpers.py      # Automation utilities
├── youtube_poster.py       # YouTube bot
├── linkedin_poster.py      # LinkedIn bot
├── tiktok_poster.py       # TikTok bot
├── pinterest_poster.py    # Pinterest bot
├── twitter_poster.py      # Twitter bot
├── template_capture.py    # (NOT included - templates pre-captured)
│
├── templates/             # UI element screenshots
│   ├── youtube/
│   ├── linkedin/
│   ├── tiktok/
│   ├── pinterest/
│   └── twitter/
│
└── screenshots/          # Debug screenshots
```

---

## ⚙️ Configuration Options

### config.py - Main Settings

```python
# AdsPower API
API_URL = "http://127.0.0.1:50325"

# Shared Profile (for testing)
SHARED_ID = "k19bbcoh"

# Debug Mode (verbose logging)
DEBUG_MODE = True

# Focus Browser Window (fixes pop-up issues)
FOCUS_BROWSER_WINDOW = True
```

### Platform-Specific Settings

Each platform has variables in `config.py`:
- `{PLATFORM}_PROFILE_ID` - AdsPower profile ID
- `{PLATFORM}_MEDIA_PATH` - Default video path
- `{PLATFORM}_TITLE/CAPTION` - Default text
- `{PLATFORM}_DESC` - Default description

**Note:** These are overridden by scheduler when using the database queue.

### Posting Time Windows

Edit in database:
```sql
UPDATE platform_windows 
SET min_hour = 9, max_hour = 17 
WHERE platform = 'LinkedIn Video';
```

---

## 🔐 Security Best Practices

1. **Never commit db_config.py** to version control
   - Add to `.gitignore`
   
2. **Use environment variables** for production:
   ```python
   import os
   DB_PASS = os.getenv('DB_PASSWORD', 'default_pass')
   ```

3. **Restrict database access**
   - Create dedicated user with limited permissions
   
4. **Keep AdsPower profiles secure**
   - Use 2FA on social accounts
   - Regular profile backups

---

## 📈 Scaling Tips

### Multiple Machines
- Each machine can run its own scheduler
- Point to same central database
- Assign different accounts to each machine

### High Volume Posting
- Add delays between posts (avoid rate limits)
- Monitor retry counts
- Use multiple profiles per platform

### Template Updates
- Platforms update their UI occasionally
- Keep template library updated
- Test bots weekly

---

## 🆘 Support & Maintenance

### Regular Maintenance Tasks
- ✅ Weekly: Verify templates still work
- ✅ Monthly: Clean old completed jobs
- ✅ Monthly: Review failed posts
- ✅ Quarterly: Update dependencies

### Database Cleanup
```sql
-- Delete old completed jobs (30+ days)
DELETE FROM social_queue 
WHERE completed = TRUE 
AND completed_at < NOW() - INTERVAL '30 days';
```

### Backup Database
```bash
pg_dump -U postgres sm_bot > backup_$(date +%Y%m%d).sql
```

---

## 🎓 Advanced Usage

### Custom Posting Logic
Edit `db_scheduler_airtest.py`:
- Modify `generate_random_time_today()` for custom scheduling
- Add platform-specific delays
- Implement A/B testing logic

### Webhook Integration
Add webhook notification on successful post:
```python
import requests

def notify_success(platform, title):
    requests.post('https://your-webhook.com', json={
        'platform': platform,
        'title': title,
        'status': 'success'
    })
```

### Analytics Integration
Log posts to analytics:
```python
def log_post_analytics(schedule_id, platform, posted_at):
    # Your analytics code here
    pass
```

---

## ✅ Final Checklist

Before going live:
- [ ] PostgreSQL installed and running
- [ ] All Python dependencies installed
- [ ] Database schema created successfully
- [ ] Accounts added and enabled
- [ ] Templates captured for all platforms
- [ ] Test video posted successfully
- [ ] AdsPower profiles logged in
- [ ] Scheduler runs without errors
- [ ] Backup strategy in place

---

## 🎉 You're Ready!

The system is now fully operational. Start adding videos and let the automation handle the rest!

**Need help?** Check the troubleshooting section or review debug screenshots in `screenshots/` folder.

**Happy Posting! 🚀**