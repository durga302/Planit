from apscheduler.schedulers.background import BackgroundScheduler
import atexit
from PlanIt.tasks import send_due_reminder

def schedule_reminders():
    """Schedule reminder emails every 5 minutes."""
    try:
        scheduler = BackgroundScheduler()
        scheduler.add_job(send_due_reminder, 'interval', minutes=5)  # Runs every 5 minutes
        scheduler.start()
        print("✅ Reminder Scheduler Started! Running every 5 minutes.")
        
        # Ensure the scheduler shuts down gracefully when the application exits
        atexit.register(lambda: shutdown_scheduler(scheduler))

    except Exception as e:
        print(f"❌ Failed to start Reminder Scheduler: {e}")

def shutdown_scheduler(scheduler):
    """Shutdown the APScheduler gracefully."""
    try:
        print("🛑 Shutting down Reminder Scheduler...")
        scheduler.shutdown(wait=False)
        print("✅ Reminder Scheduler Stopped.")
    except Exception as e:
        print(f"❌ Error while shutting down scheduler: {e}")
