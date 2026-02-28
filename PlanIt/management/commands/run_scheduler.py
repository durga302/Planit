import time
from django.core.management.base import BaseCommand
from apscheduler.schedulers.background import BackgroundScheduler
from PlanIt.tasks import send_due_reminder

def schedule_jobs():
    """Schedule the reminder checking job."""
    scheduler = BackgroundScheduler()
    scheduler.add_job(send_due_reminder, "interval", minutes=10)  # Check every 10 minutes
    scheduler.start()
    
    print("Reminder scheduler started.")
    try:
        while True:
            time.sleep(60)
    except (KeyboardInterrupt, SystemExit):
        scheduler.shutdown()
        print("Scheduler stopped.")

class Command(BaseCommand):
    help = "Runs APScheduler for email reminders."

    def handle(self, *args, **options):
        schedule_jobs()
