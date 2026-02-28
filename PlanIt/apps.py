from django.apps import AppConfig
from django.conf import settings
import threading
import os

class PlanItConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "PlanIt"

    def ready(self):
        """Start the reminder scheduler only in the main thread to avoid duplicates."""
        if settings.DEBUG:  # Optional: Prevent execution in production
            from PlanIt.scheduler import schedule_reminders

            if os.environ.get("RUN_MAIN") == "true":  # Ensure scheduler runs only once
                print("🔄 Starting APScheduler for reminders...")
                
                # Run the scheduler in a daemon thread
                scheduler_thread = threading.Thread(target=schedule_reminders, daemon=True)
                scheduler_thread.start()
                print("✅ APScheduler thread started successfully.")



