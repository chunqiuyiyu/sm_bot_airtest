"""
Real-Time Monitoring Dashboard
Shows live status of the scheduler, queue, and accounts
"""

import psycopg2
import db_config
import time
import os
import sys
from datetime import datetime, timedelta

def clear_screen():
    """Clear terminal screen"""
    os.system('cls' if os.name == 'nt' else 'clear')

def get_stats(conn):
    """Get current statistics"""
    cur = conn.cursor()
    
    stats = {}
    
    # Total accounts
    cur.execute("SELECT COUNT(*) FROM social_accounts WHERE enabled = TRUE")
    stats['total_accounts'] = cur.fetchone()[0]
    
    # Total jobs
    cur.execute("SELECT COUNT(*) FROM social_queue")
    stats['total_jobs'] = cur.fetchone()[0]
    
    # Posts ready now
    cur.execute("""
        SELECT COUNT(*) FROM platform_schedules 
        WHERE posted = FALSE AND scheduled_time <= NOW()
    """)
    stats['ready_now'] = cur.fetchone()[0]
    
    # Posts in next hour
    cur.execute("""
        SELECT COUNT(*) FROM platform_schedules 
        WHERE posted = FALSE 
        AND scheduled_time > NOW() 
        AND scheduled_time <= NOW() + INTERVAL '1 hour'
    """)
    stats['next_hour'] = cur.fetchone()[0]
    
    # Posts today
    cur.execute("""
        SELECT COUNT(*) FROM platform_schedules 
        WHERE posted = FALSE 
        AND DATE(scheduled_time) = CURRENT_DATE
    """)
    stats['today'] = cur.fetchone()[0]
    
    # Posted today
    cur.execute("""
        SELECT COUNT(*) FROM platform_schedules 
        WHERE posted = TRUE 
        AND DATE(posted_at) = CURRENT_DATE
    """)
    stats['posted_today'] = cur.fetchone()[0]
    
    # Failed posts
    cur.execute("""
        SELECT COUNT(*) FROM platform_schedules 
        WHERE posted = FALSE AND retry_count > 0
    """)
    stats['failed'] = cur.fetchone()[0]
    
    cur.close()
    return stats

def get_next_posts(conn, limit=10):
    """Get next upcoming posts"""
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            ps.platform,
            sa.account_name,
            sq.title,
            ps.scheduled_time,
            ps.retry_count,
            CASE 
                WHEN ps.scheduled_time <= NOW() THEN '⚡ NOW'
                WHEN ps.scheduled_time <= NOW() + INTERVAL '1 hour' THEN '🔜 Soon'
                ELSE '⏳ Later'
            END as urgency
        FROM platform_schedules ps
        JOIN social_queue sq ON ps.queue_id = sq.id
        JOIN social_accounts sa ON ps.account_id = sa.id
        WHERE ps.posted = FALSE
        ORDER BY ps.scheduled_time ASC
        LIMIT %s
    """, (limit,))
    
    posts = cur.fetchall()
    cur.close()
    return posts

def get_recent_posts(conn, limit=5):
    """Get recently completed posts"""
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            ps.platform,
            sa.account_name,
            sq.title,
            ps.posted_at
        FROM platform_schedules ps
        JOIN social_queue sq ON ps.queue_id = sq.id
        JOIN social_accounts sa ON ps.account_id = sa.id
        WHERE ps.posted = TRUE
        ORDER BY ps.posted_at DESC
        LIMIT %s
    """, (limit,))
    
    posts = cur.fetchall()
    cur.close()
    return posts

def get_platform_stats(conn):
    """Get stats by platform"""
    cur = conn.cursor()
    
    cur.execute("""
        SELECT 
            ps.platform,
            COUNT(*) as total,
            SUM(CASE WHEN ps.posted THEN 1 ELSE 0 END) as posted,
            SUM(CASE WHEN NOT ps.posted AND ps.scheduled_time <= NOW() THEN 1 ELSE 0 END) as ready,
            SUM(CASE WHEN ps.retry_count > 0 THEN 1 ELSE 0 END) as failed
        FROM platform_schedules ps
        WHERE ps.posted = FALSE OR DATE(ps.posted_at) = CURRENT_DATE
        GROUP BY ps.platform
        ORDER BY ps.platform
    """)
    
    platforms = cur.fetchall()
    cur.close()
    return platforms

def format_time_diff(dt):
    """Format time difference from now"""
    if dt is None:
        return "Never"
    
    now = datetime.now()
    
    # Make dt timezone-naive if it's timezone-aware
    if dt.tzinfo is not None:
        dt = dt.replace(tzinfo=None)
    
    diff = dt - now
    
    if diff.total_seconds() < 0:
        # Past time
        diff = now - dt
        if diff.total_seconds() < 60:
            return "Just now"
        elif diff.total_seconds() < 3600:
            return f"{int(diff.total_seconds() / 60)}m ago"
        elif diff.total_seconds() < 86400:
            return f"{int(diff.total_seconds() / 3600)}h ago"
        else:
            return f"{int(diff.total_seconds() / 86400)}d ago"
    else:
        # Future time
        if diff.total_seconds() < 60:
            return "< 1m"
        elif diff.total_seconds() < 3600:
            return f"in {int(diff.total_seconds() / 60)}m"
        elif diff.total_seconds() < 86400:
            return f"in {int(diff.total_seconds() / 3600)}h"
        else:
            return f"in {int(diff.total_seconds() / 86400)}d"

def print_dashboard(conn):
    """Print the dashboard"""
    clear_screen()
    
    now = datetime.now()
    
    print("=" * 80)
    print("🎯 MULTI-ACCOUNT SOCIAL MEDIA SCHEDULER - LIVE DASHBOARD")
    print("=" * 80)
    print(f"🕐 Current Time: {now.strftime('%I:%M:%S %p, %A %B %d, %Y')}")
    print("=" * 80)
    
    # Get stats
    stats = get_stats(conn)
    
    print("\n📊 OVERVIEW")
    print("-" * 80)
    print(f"  Active Accounts:     {stats['total_accounts']}")
    print(f"  Total Jobs in Queue: {stats['total_jobs']}")
    print(f"  Posted Today:        {stats['posted_today']}")
    print(f"  Ready to Post Now:   {stats['ready_now']} {'⚡' if stats['ready_now'] > 0 else ''}")
    print(f"  Posting Next Hour:   {stats['next_hour']}")
    print(f"  Scheduled Today:     {stats['today']}")
    print(f"  Failed Posts:        {stats['failed']} {'⚠️' if stats['failed'] > 0 else '✅'}")
    
    # Platform breakdown
    platforms = get_platform_stats(conn)
    if platforms:
        print("\n📱 BY PLATFORM")
        print("-" * 80)
        print(f"{'Platform':<20} {'Total':>8} {'Posted':>8} {'Ready':>8} {'Failed':>8}")
        print("-" * 80)
        for platform, total, posted, ready, failed in platforms:
            print(f"{platform:<20} {total:>8} {posted:>8} {ready:>8} {failed:>8}")
    
    # Next upcoming posts
    next_posts = get_next_posts(conn, limit=8)
    if next_posts:
        print("\n📅 NEXT SCHEDULED POSTS")
        print("-" * 80)
        for platform, account, title, scheduled, retries, urgency in next_posts:
            time_str = scheduled.strftime('%I:%M %p')
            time_diff = format_time_diff(scheduled)
            title_short = title[:35] + "..." if len(title) > 35 else title
            retry_str = f" (Retry {retries})" if retries > 0 else ""
            
            print(f"{urgency} {platform:<18} @ {time_str} ({time_diff:>8})")
            print(f"     └─ {account}: {title_short}{retry_str}")
    else:
        print("\n📅 NEXT SCHEDULED POSTS")
        print("-" * 80)
        print("  No posts scheduled")
    
    # Recent posts
    recent = get_recent_posts(conn, limit=5)
    if recent:
        print("\n✅ RECENTLY POSTED")
        print("-" * 80)
        for platform, account, title, posted_at in recent:
            time_diff = format_time_diff(posted_at)
            title_short = title[:40] + "..." if len(title) > 40 else title
            print(f"  {platform:<18} ({time_diff:>8}) - {account}: {title_short}")
    
    print("\n" + "=" * 80)
    print("Press Ctrl+C to exit • Auto-refresh: 10 seconds")
    print("=" * 80)

def main():
    """Main dashboard loop"""
    print("=" * 80)
    print("🚀 STARTING DASHBOARD")
    print("=" * 80)
    print("\nConnecting to database...")
    
    try:
        conn = psycopg2.connect(
            host=db_config.DB_HOST,
            database=db_config.DB_NAME,
            user=db_config.DB_USER,
            password=db_config.DB_PASS,
            port=db_config.DB_PORT
        )
        print("✅ Connected successfully!")
        time.sleep(2)
        
        while True:
            try:
                print_dashboard(conn)
                time.sleep(10)  # Refresh every 10 seconds
                
            except KeyboardInterrupt:
                print("\n\n👋 Exiting dashboard...")
                break
            except Exception as e:
                print(f"\n❌ Error: {e}")
                print("Retrying in 5 seconds...")
                time.sleep(5)
        
        conn.close()
        
    except Exception as e:
        print(f"\n❌ Database connection failed: {e}")
        print("\nTroubleshooting:")
        print("  1. Check PostgreSQL is running")
        print("  2. Verify credentials in db_config.py")
        print("  3. Confirm database 'sm_bot' exists")
        sys.exit(1)

if __name__ == "__main__":
    main()