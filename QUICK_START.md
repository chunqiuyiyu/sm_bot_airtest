# 🚀 QUICK START GUIDE

## First Time Setup (Do Once)

### 1. Install Dependencies
```bash
pip install psycopg2 airtest requests pyautogui pyperclip tabulate
```

### 2. Create Database
Open pgAdmin → Create database named `sm_bot`

### 3. Update Database Config
Edit `db_config.py`:
```python
DB_PASS = "YourPasswordHere"  # ← Change this!
```

### 4. Run SQL Schema
In pgAdmin:
- Open `database_schema.sql`
- Select `sm_bot` database
- Execute (F5)

### 5. Verify Installation
```bash
python setup_verify.py
```
All checks should pass ✅

---

## Daily Workflow

### Step 1: Add Accounts (First Time Only)
```bash
python account_manager.py
```
- Choose option 1 (Add account)
- Select platform
- Enter account name
- Enter BitBrowser Profile ID
- Repeat for all accounts

### Step 2: Add Videos to Queue
```bash
python add_video.py
```
- Enter video path
- Enter title/caption
- (Optional) Description & link
- Video is added to queue ✅

### Step 3: Start Scheduler
```bash
python db_scheduler_airtest.py
```
Scheduler will:
- Create random posting times
- Wait until scheduled time
- Post to each platform automatically
- Retry failed posts
- Keep running 24/7

### Step 4: Monitor (Optional)
Open new terminal:
```bash
python dashboard.py
```
Live dashboard shows:
- Posts ready now
- Upcoming posts
- Recent posts
- Platform statistics

---

## Common Commands

### Manage Accounts
```bash
python account_manager.py
# 1. Add account
# 2. List accounts
# 3. Enable/Disable
# 4. Delete account
```

### Add Single Video
```bash
python add_video.py
```

### Add Multiple Videos (Batch)
Edit batch in `add_video.py`, then:
```bash
python add_video.py --batch
```

### Reset Stuck Browser
```bash
python force_reset.py              # Reset shared profile
python force_reset.py PROFILE_ID   # Reset specific profile
python force_reset.py --all        # Reset all
```

### Verify Templates Are Included
Check templates folder has .png files:
```bash
dir templates\youtube  # Windows
ls templates/youtube/  # Linux/Mac
```

### View Live Status
```bash
python dashboard.py
```

---

## Essential Database Queries

### View Upcoming Posts
```sql
SELECT * FROM v_upcoming_posts 
WHERE scheduled_time <= NOW() + INTERVAL '24 hours';
```

### Check Failed Posts
```sql
SELECT * FROM v_upcoming_posts 
WHERE retry_count > 0 AND posted = FALSE;
```

### Reset Failed Posts
```sql
UPDATE platform_schedules 
SET retry_count = 0, error_message = NULL 
WHERE posted = FALSE AND retry_count > 0;
```

### Change Posting Window
```sql
UPDATE platform_windows 
SET min_hour = 9, max_hour = 17 
WHERE platform = 'LinkedIn Video';
```

---

## Troubleshooting

### "Database Connection Failed"
1. Check PostgreSQL is running
2. Verify password in `db_config.py`
3. Run: `python setup_verify.py`

### "Template Not Found"
1. Check `templates/{platform}/` folders exist
2. Verify .png files are present
3. Re-download/clone complete repository

### "Browser Doesn't Open"
1. Make sure AdsPower is running
2. Verify Profile ID is correct
3. Try: `python force_reset.py`

### "Missing Spaces or Emojis"
✅ Already fixed! System uses clipboard paste.

---

## File Structure

```
project/
├── 📝 SETUP_GUIDE.md          ← Full documentation
├── 🚀 QUICK_START.md          ← This file
├── 💾 database_schema.sql     ← SQL schema
│
├── ⚙️  config.py               ← Main settings
├── 🔐 db_config.py            ← Database credentials
│
├── 👥 account_manager.py      ← Manage accounts
├── 📹 add_video.py            ← Add videos
├── 🤖 db_scheduler_airtest.py ← Main scheduler
├── 📊 dashboard.py            ← Live monitoring
├── 🔧 force_reset.py          ← Fix stuck browsers
├── ✅ setup_verify.py         ← Verify installation
│
├── 🎯 youtube_poster.py       ← YouTube bot
├── 🎯 linkedin_poster.py      ← LinkedIn bot
├── 🎯 tiktok_poster.py        ← TikTok bot
├── 🎯 pinterest_poster.py     ← Pinterest bot
├── 🎯 twitter_poster.py       ← Twitter bot
│
├── 🛠️  airtest_helpers.py      ← Bot utilities
│
├── 📁 templates/              ← Screenshot templates
└── 📁 screenshots/            ← Debug screenshots
```

---

## Typical Workflow

```
Morning:
  → Add 5 new videos to queue

Afternoon:
  → Check dashboard
  → See 15 posts scheduled across 5 accounts
  → Posts going out between 2pm - 9pm

Evening:
  → Dashboard shows all posts completed ✅
  → No failed posts
  → Ready for tomorrow
```

---

## Support Checklist

Before asking for help:
- [ ] Ran `python setup_verify.py`
- [ ] All checks passed
- [ ] Templates exist in `templates/` folders
- [ ] AdsPower is running
- [ ] Account is logged in
- [ ] Checked debug screenshots in `screenshots/`
- [ ] Read error message carefully

---

## Quick Tips

✅ **Start Small:** Test with 1-2 accounts first
✅ **Templates Included:** No need to capture, they're in the repo
✅ **Monitor First Day:** Watch scheduler to ensure it works
✅ **Backup Database:** Weekly backups recommended
✅ **Keep AdsPower Running:** Don't close during posting
✅ **Check Logs:** Terminal output shows detailed progress

---

## Need More Help?

📖 **Full Guide:** Read `SETUP_GUIDE.md`
🔍 **Verify:** Run `python setup_verify.py`
📊 **Monitor:** Run `python dashboard.py`

---

**You're all set! Happy posting! 🎉**