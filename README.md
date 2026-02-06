# 🤖 Multi-Account Social Media Scheduler

An automated posting system for managing multiple social media accounts across 5 platforms using image-based automation (Airtest) and PostgreSQL database scheduling.

## 🎯 Features

- ✅ **Multi-Platform Support**: YouTube Shorts, Twitter/X, LinkedIn, TikTok, Pinterest
- ✅ **Multiple Accounts per Platform**: Manage unlimited accounts
- ✅ **Smart Scheduling**: Randomized posting times within custom windows
- ✅ **Image-Based Automation**: Uses Airtest for reliable UI interaction
- ✅ **Database-Driven**: PostgreSQL backend for robust queue management
- ✅ **Auto-Retry Logic**: Automatically retries failed posts up to 3 times
- ✅ **Real-Time Dashboard**: Live monitoring of posting status
- ✅ **Clipboard Paste Support**: Handles emojis and special characters perfectly
- ✅ **Browser Profile Management**: Uses AdsPower for multi-account handling

## 📋 Prerequisites

### Software Requirements
- **Windows 10/11** (required for Airtest automation)
- **Python 3.8+**
- **PostgreSQL 12+**
- **AdsPower Browser** (for managing multiple browser profiles)
- **pgAdmin** (recommended for database management)

### Python Packages
```bash
pip install psycopg2-binary airtest requests pyautogui pyperclip tabulate
```

## 🚀 Quick Start

### 1. Clone Repository
```bash
git clone https://github.com/yourusername/multi-account-social-scheduler.git
cd multi-account-social-scheduler
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Database Setup

**Create database in pgAdmin:**
```sql
CREATE DATABASE sm_bot;
```

**Create configuration file:**
```bash
cp db_config.example.py db_config.py
```

**Edit `db_config.py` with your credentials:**
```python
DB_HOST = "localhost"
DB_NAME = "sm_bot"
DB_USER = "postgres"
DB_PASS = "YourPasswordHere"  # ← Change this!
DB_PORT = "5432"
```

**Run SQL schema:**
- Open `database_schema.sql` in pgAdmin
- Execute against `sm_bot` database

### 4. Verify Installation
```bash
python setup_verify.py
```

All checks should pass ✅

### 5. Add Accounts
```bash
python account_manager.py
```

Follow prompts to add your social media accounts.

### 6. Add Videos to Queue
```bash
python add_video.py
```

Enter video details and they'll be queued for posting.

### 7. Start Scheduler
```bash
python db_scheduler_airtest.py
```

The scheduler will automatically post to all accounts at randomized times!

## 📁 Project Structure

```
multi-account-social-scheduler/
├── 📝 README.md                    # This file
├── 📋 SETUP_GUIDE.md               # Detailed setup instructions
├── 🚀 QUICK_START.md               # Quick reference guide
├── 💾 database_schema.sql          # PostgreSQL database schema
├── 📦 requirements.txt             # Python dependencies
├── 🔒 .gitignore                   # Git ignore rules
│
├── ⚙️  config.py                    # AdsPower & browser settings
├── 🔐 db_config.example.py         # Database config template
├── 🔐 db_config.py                 # Your database credentials (git-ignored)
│
├── 👥 account_manager.py           # Account management CLI
├── 📹 add_video.py                 # Add videos to queue
├── 🤖 db_scheduler_airtest.py      # Main scheduler daemon
├── 📊 dashboard.py                 # Real-time monitoring dashboard
├── 🔧 force_reset.py               # Browser profile reset utility
├── ✅ setup_verify.py              # Installation verification
│
├── 🎯 youtube_poster.py            # YouTube Shorts bot
├── 🎯 linkedin_poster.py           # LinkedIn Video bot
├── 🎯 tiktok_poster.py             # TikTok bot
├── 🎯 pinterest_poster.py          # Pinterest Idea Pins bot
├── 🎯 twitter_poster.py            # Twitter/X bot
│
├── 🛠️  airtest_helpers.py           # Automation utilities
│
├── 📁 templates/                   # UI element screenshots (included)
│   ├── youtube/                   # Pre-captured templates
│   ├── linkedin/
│   ├── tiktok/
│   ├── pinterest/
│   └── twitter/
│
└── 📁 screenshots/                 # Debug screenshots (auto-generated)
```

## 🎮 Usage

### Add Multiple Videos (Batch Mode)
Edit the `batch_add()` function in `add_video.py`:
```python
videos = [
    {
        "path": r"C:\Videos\video1.mp4",
        "title": "Amazing Content! 🔥",
        "desc": "Check this out! #viral",
        "link": "https://example.com"
    },
    # Add more...
]
```

Run:
```bash
python add_video.py --batch
```

### Monitor in Real-Time
```bash
python dashboard.py
```

Shows live stats, upcoming posts, and recent activity.

### Manage Accounts
```bash
python account_manager.py
```

Options:
1. Add new account
2. List all accounts
3. Enable/Disable account
4. Delete account

### Configure Posting Windows
Edit in database or via SQL:
```sql
-- Set LinkedIn to post only during business hours (9 AM - 5 PM)
UPDATE platform_windows 
SET min_hour = 9, max_hour = 17 
WHERE platform = 'LinkedIn Video';
```

## 📊 Database Queries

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

### Reset Failed Posts for Retry
```sql
UPDATE platform_schedules 
SET retry_count = 0, error_message = NULL 
WHERE posted = FALSE AND retry_count > 0;
```

### Posting Statistics
```sql
SELECT * FROM v_posting_stats;
```

## 🔧 Configuration

### AdsPower Settings (`config.py`)
```python
API_URL = "http://127.0.0.1:50325"  # AdsPower API endpoint
```

### Platform Posting Windows (`platform_windows` table)
Each platform has configurable posting time windows (in 24-hour format).

### Debug Mode
Set `DEBUG_MODE = True` in `config.py` for verbose logging.

## 🐛 Troubleshooting

### Database Connection Failed
1. Verify PostgreSQL is running
2. Check credentials in `db_config.py`
3. Confirm database `sm_bot` exists
4. Run: `python setup_verify.py`

### Template Not Found
1. Verify templates exist in `templates/{platform}/` folder
2. Check template filenames match expected names
3. Contact repository maintainer if templates are missing
4. Ensure you cloned/downloaded the complete repository

### Browser Doesn't Pop Up
1. Ensure AdsPower is running
2. Verify Profile ID is correct
3. Try: `python force_reset.py`
4. Check API URL in `config.py`

### Missing Spaces or Emojis in Posts
✅ Already fixed! The system uses clipboard paste method.

## 🔐 Security

- **Never commit `db_config.py`** - It's in `.gitignore`
- **Use environment variables** for production
- **Enable 2FA** on all social media accounts
- **Backup AdsPower profiles** regularly
- **Restrict database access** with proper user permissions

## ⚠️ Disclaimer

This tool is for educational and automation purposes. Users are responsible for:
- Complying with each platform's Terms of Service
- Respecting rate limits and posting guidelines
- Ensuring content ownership and copyright compliance
- Following local laws and regulations

Use responsibly and ethically.

## 🙏 Acknowledgments

- [Airtest Project](https://airtest.netease.com/) - Image-based automation framework
- [AdsPower](https://www.adspower.com/) - Multi-account browser management
- PostgreSQL community

## 📞 Support

- 📖 **Documentation**: See [SETUP_GUIDE.md](SETUP_GUIDE.md)


## 🗺️ Roadmap

- [ ] Web-based dashboard UI
- [ ] Support for Instagram Reels
- [ ] Facebook video posting
- [ ] Webhook notifications
- [ ] Analytics integration
- [ ] A/B testing for post times
- [ ] Content calendar view
- [ ] Multi-language support

---

**Made with ❤️ for social media managers and content creators**

⭐ Star this repo if you find it helpful!