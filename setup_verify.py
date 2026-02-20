"""
Setup & Verification Script for Multi-Account Social Media Scheduler
Run this to verify your installation and database setup
"""

import psycopg2
import sys
import os
from tabulate import tabulate

try:
    import db_config
except ImportError:
    print("❌ ERROR: db_config.py not found!")
    print("Please make sure db_config.py exists with your database credentials.")
    sys.exit(1)


def test_database_connection():
    """Test if we can connect to the database"""
    print("\n" + "=" * 60)
    print("🔍 TESTING DATABASE CONNECTION")
    print("=" * 60)
    
    try:
        conn = psycopg2.connect(
            host=db_config.DB_HOST,
            database=db_config.DB_NAME,
            user=db_config.DB_USER,
            password=db_config.DB_PASS,
            port=db_config.DB_PORT
        )
        print("✅ Database connection successful!")
        print(f"   Host: {db_config.DB_HOST}")
        print(f"   Database: {db_config.DB_NAME}")
        print(f"   Port: {db_config.DB_PORT}")
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Database connection failed!")
        print(f"   Error: {e}")
        print("\n💡 TROUBLESHOOTING:")
        print("   1. Make sure PostgreSQL is running")
        print("   2. Check credentials in db_config.py")
        print("   3. Verify database 'sm_bot' exists")
        return False


def check_tables():
    """Check if all required tables exist"""
    print("\n" + "=" * 60)
    print("📊 CHECKING DATABASE TABLES")
    print("=" * 60)
    
    required_tables = [
        'platform_windows',
        'social_accounts',
        'social_queue',
        'platform_schedules'
    ]
    
    try:
        conn = psycopg2.connect(
            host=db_config.DB_HOST,
            database=db_config.DB_NAME,
            user=db_config.DB_USER,
            password=db_config.DB_PASS,
            port=db_config.DB_PORT
        )
        cur = conn.cursor()
        
        all_good = True
        for table in required_tables:
            cur.execute(f"""
                SELECT EXISTS (
                    SELECT FROM information_schema.tables 
                    WHERE table_name = '{table}'
                )
            """)
            exists = cur.fetchone()[0]
            
            if exists:
                cur.execute(f"SELECT COUNT(*) FROM {table}")
                count = cur.fetchone()[0]
                print(f"✅ {table:25} ({count} rows)")
            else:
                print(f"❌ {table:25} MISSING!")
                all_good = False
        
        cur.close()
        conn.close()
        
        if not all_good:
            print("\n❌ Some tables are missing!")
            print("💡 Run the database_schema.sql file in pgAdmin or psql")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Error checking tables: {e}")
        return False


def show_accounts():
    """Display all configured accounts"""
    print("\n" + "=" * 60)
    print("👥 CONFIGURED ACCOUNTS")
    print("=" * 60)
    
    try:
        conn = psycopg2.connect(
            host=db_config.DB_HOST,
            database=db_config.DB_NAME,
            user=db_config.DB_USER,
            password=db_config.DB_PASS,
            port=db_config.DB_PORT
        )
        cur = conn.cursor()
        
        cur.execute("""
            SELECT id, platform, account_name, 
                   SUBSTRING(bitbrowser_profile_id, 1, 15) || '...' as profile_id,
                   CASE WHEN enabled THEN 'Active' ELSE 'Disabled' END as status
            FROM social_accounts
            ORDER BY platform, account_name
        """)
        
        rows = cur.fetchall()
        
        if rows:
            headers = ['ID', 'Platform', 'Account Name', 'Profile ID', 'Status']
            print(tabulate(rows, headers=headers, tablefmt='grid'))
            print(f"\n📊 Total: {len(rows)} accounts")
        else:
            print("\n📭 No accounts configured yet.")
            print("💡 Run 'python account_manager.py' to add accounts")
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")


def show_platform_windows():
    """Display posting time windows"""
    print("\n" + "=" * 60)
    print("⏰ PLATFORM POSTING WINDOWS")
    print("=" * 60)
    
    try:
        conn = psycopg2.connect(
            host=db_config.DB_HOST,
            database=db_config.DB_NAME,
            user=db_config.DB_USER,
            password=db_config.DB_PASS,
            port=db_config.DB_PORT
        )
        cur = conn.cursor()
        
        cur.execute("""
            SELECT platform, 
                   min_hour || ':00' as start_time,
                   max_hour || ':00' as end_time,
                   CASE WHEN enabled THEN 'Active' ELSE 'Disabled' END as status
            FROM platform_windows
            ORDER BY platform
        """)
        
        rows = cur.fetchall()
        
        if rows:
            headers = ['Platform', 'Start Time', 'End Time', 'Status']
            print(tabulate(rows, headers=headers, tablefmt='grid'))
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")


def show_queue_status():
    """Display current queue status"""
    print("\n" + "=" * 60)
    print("📝 QUEUE STATUS")
    print("=" * 60)
    
    try:
        conn = psycopg2.connect(
            host=db_config.DB_HOST,
            database=db_config.DB_NAME,
            user=db_config.DB_USER,
            password=db_config.DB_PASS,
            port=db_config.DB_PORT
        )
        cur = conn.cursor()
        
        # Total jobs
        cur.execute("SELECT COUNT(*) FROM social_queue")
        total_jobs = cur.fetchone()[0]
        
        # Pending schedules
        cur.execute("""
            SELECT COUNT(*) FROM platform_schedules 
            WHERE posted = FALSE AND scheduled_time <= NOW()
        """)
        ready_now = cur.fetchone()[0]
        
        # Upcoming schedules
        cur.execute("""
            SELECT COUNT(*) FROM platform_schedules 
            WHERE posted = FALSE AND scheduled_time > NOW()
        """)
        upcoming = cur.fetchone()[0]
        
        # Failed posts
        cur.execute("""
            SELECT COUNT(*) FROM platform_schedules 
            WHERE posted = FALSE AND retry_count > 0
        """)
        failed = cur.fetchone()[0]
        
        print(f"📊 Total Videos in Queue: {total_jobs}")
        print(f"🚀 Ready to Post Now: {ready_now}")
        print(f"⏳ Upcoming Posts: {upcoming}")
        print(f"❌ Failed Posts: {failed}")
        
        # Show next 5 upcoming posts
        cur.execute("""
            SELECT 
                ps.platform,
                sa.account_name,
                sq.title,
                TO_CHAR(ps.scheduled_time, 'Mon DD HH24:MI') as scheduled
            FROM platform_schedules ps
            JOIN social_queue sq ON ps.queue_id = sq.id
            JOIN social_accounts sa ON ps.account_id = sa.id
            WHERE ps.posted = FALSE
            ORDER BY ps.scheduled_time ASC
            LIMIT 5
        """)
        
        next_posts = cur.fetchall()
        
        if next_posts:
            print("\n📅 Next 5 Scheduled Posts:")
            headers = ['Platform', 'Account', 'Title', 'Scheduled']
            print(tabulate(next_posts, headers=headers, tablefmt='grid'))
        
        cur.close()
        conn.close()
        
    except Exception as e:
        print(f"❌ Error: {e}")


def check_required_files():
    """Check if all required Python files exist"""
    print("\n" + "=" * 60)
    print("📁 CHECKING REQUIRED FILES")
    print("=" * 60)
    
    required_files = [
        'config.py',
        'db_config.py',
        'account_manager.py',
        'add_video.py',
        'db_scheduler_airtest.py',
        'force_reset.py',
        'airtest_helpers.py',
        'youtube_poster.py',
        'linkedin_poster.py',
        'tiktok_poster.py',
        'pinterest_poster.py',
        'twitter_poster.py'
        'facebook_poster.py'
    ]
    
    all_good = True
    for file in required_files:
        if os.path.exists(file):
            print(f"✅ {file}")
        else:
            print(f"❌ {file} MISSING!")
            all_good = False
    
    return all_good


def check_dependencies():
    """Check if required Python packages are installed"""
    print("\n" + "=" * 60)
    print("📦 CHECKING PYTHON DEPENDENCIES")
    print("=" * 60)
    
    required_packages = {
        'psycopg2': 'psycopg2',
        'airtest': 'airtest',
        'requests': 'requests',
        'pyautogui': 'pyautogui',
        'pyperclip': 'pyperclip',
        'tabulate': 'tabulate'
    }
    
    all_good = True
    for package, import_name in required_packages.items():
        try:
            __import__(import_name)
            print(f"✅ {package}")
        except ImportError:
            print(f"❌ {package} NOT INSTALLED!")
            all_good = False
    
    if not all_good:
        print("\n💡 Install missing packages with:")
        print("   pip install psycopg2 airtest requests pyautogui pyperclip tabulate")
    
    return all_good


def main():
    print("=" * 60)
    print("🚀 MULTI-ACCOUNT SOCIAL MEDIA SCHEDULER")
    print("   SETUP & VERIFICATION")
    print("=" * 60)
    
    # Run all checks
    checks = []
    
    checks.append(("Dependencies", check_dependencies()))
    checks.append(("Required Files", check_required_files()))
    checks.append(("Database Connection", test_database_connection()))
    
    # Only check tables if DB connection works
    if checks[-1][1]:
        checks.append(("Database Tables", check_tables()))
    
    # Summary
    print("\n" + "=" * 60)
    print("📋 VERIFICATION SUMMARY")
    print("=" * 60)
    
    for check_name, passed in checks:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{check_name:25} {status}")
    
    all_passed = all(result for _, result in checks)
    
    if all_passed:
        print("\n" + "=" * 60)
        print("🎉 ALL CHECKS PASSED!")
        print("=" * 60)
        
        # Show current status
        show_platform_windows()
        show_accounts()
        show_queue_status()
        
        print("\n" + "=" * 60)
        print("🚀 READY TO USE!")
        print("=" * 60)
        print("\nNext Steps:")
        print("  1. Add accounts: python account_manager.py")
        print("  2. Add videos: python add_video.py")
        print("  3. Start scheduler: python db_scheduler_airtest.py")
        print("\n" + "=" * 60)
    else:
        print("\n" + "=" * 60)
        print("⚠️  SETUP INCOMPLETE")
        print("=" * 60)
        print("\nPlease fix the failed checks above before proceeding.")


if __name__ == "__main__":
    main()