from PlanIt.models import EventReminder
from django.utils.timezone import now
from django.core.mail import send_mail
import importlib  # Import for lazy loading to fix circular imports

def send_due_reminder():
    """Send reminder emails for upcoming events."""
    
    reminders = EventReminder.objects.filter(email_sent=False, reminder_time__lte=now())

    for reminder in reminders:
        event = reminder.event
        user = event.user

        # ** Lazy Import Here - Avoid Circular Import **
        notifications_module = importlib.import_module("PlanIt.notifications")
        send_in_app_notification = getattr(notifications_module, "send_in_app_notification")

        # Send email notification
        send_mail(
            subject="Reminder: Upcoming Event",
            message=f"Hi {user.username}, your event '{event.description}' is coming up!",
            from_email="no-reply@example.com",
            recipient_list=[user.email],
            fail_silently=True,
        )

        # Send in-app notification
        send_in_app_notification(user, f"Your event '{event.description}' is coming up!")

        # Mark reminder as sent
        reminder.email_sent = True
        reminder.save()
