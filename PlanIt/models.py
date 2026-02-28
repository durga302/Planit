from django.db import models
from datetime import timedelta


from django.utils.timezone import now

# Create your models here.

class Quote(models.Model):
    text = models.TextField()
    author = models.CharField(max_length=100, blank=True, null=True)

    def __str__(self):
        return self.text[:50]  # Display first 50 characters




class Signup(models.Model):
    username = models.CharField(max_length=150, unique=True)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=128)

    def __str__(self):
        return self.username


class UserProfile(models.Model):
    user = models.OneToOneField(Signup, on_delete=models.CASCADE, related_name="profile", null=True)
    image = models.ImageField(upload_to='profile_images/', null=True, blank=True, default='profile_images/default.jpeg')
    date_of_birth = models.DateField(null=True, blank=True)
    gender = models.CharField(max_length=10, choices=[('Male', 'Male'), ('Female', 'Female'), ('Other', 'Other')], blank=True)

    def __str__(self):
        return f"Profile of {self.user.username}"


    
class Subject(models.Model):
    name = models.CharField(max_length=255)
    user = models.ForeignKey(Signup, on_delete=models.CASCADE, related_name='subjects', null=True, blank=True)  # Allow nulls temporarily
    def __str__(self):
        return self.name

class Note(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE, related_name='notes', null=True, blank=True)  # Allow nulls temporarily
    subject = models.ForeignKey(Subject, on_delete=models.CASCADE)
    title = models.CharField(max_length=255)
    content = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title

    
    
    
class TodoItem(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE, related_name='todos', null=True)  
    task = models.CharField(max_length=255)
    is_completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(default=now)  # Store the creation date and time

    def __str__(self):
        return self.task
    
    

class StudyPlan(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE, related_name='study_plans',null=True)  # Associate with user
    subject = models.CharField(max_length=100)
    description = models.TextField()
    due_date = models.DateTimeField()
    tasks = models.TextField()
    reminder_task_id = models.CharField(max_length=255, null=True, blank=True)  # Add this line
  # Store tasks as a comma-separated string

    def get_tasks(self):
        return self.tasks.split(',') if self.tasks else []

    def __str__(self):
        return self.subject
    




class Question(models.Model):
    field = models.CharField(max_length=100)  # Example: Science, Math
    subfield = models.CharField(max_length=100)  # Example: Physics, Algebra
    question_text = models.TextField()
    option1 = models.CharField(max_length=255)
    option2 = models.CharField(max_length=255)
    option3 = models.CharField(max_length=255)
    option4 = models.CharField(max_length=255)
    correct_option = models.CharField(max_length=255)  # Must match one of the options

    def __str__(self):
        return self.question_text


class MonthlyProgress(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE)  # ForeignKey to Signup model
    marks = models.IntegerField(default=0)
    percentage = models.DecimalField(max_digits=5, decimal_places=2, default=0.00)
    month = models.IntegerField()  # Month number (1-12)
    year = models.IntegerField()  # Year
    
    def __str__(self):
        return f"{self.user.username} - {self.year}-{self.month}"



class WeeklyProgress(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE)
    week_start = models.DateField()  # Monday of the week
    progress = models.TextField()  # Store progress summary
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} - Week of {self.week_start}"



from django.utils import timezone



class Event(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE)  
    date = models.DateTimeField()
    description = models.CharField(max_length=255)
    reminder_task_id = models.CharField(max_length=255, null=True, blank=True)  # Track first reminder ID

    def __str__(self):
        return f"{self.date}: {self.description}"

    # ✅ Add this method to create reminders
    def create_reminders(self):
        """Automatically create reminders for this event"""
        reminder_times = [
            self.date - timedelta(days=1),  # Reminder 1 day before
            self.date - timedelta(hours=10) # Reminder 10 hours before
        ]
        
        for reminder_time in reminder_times:
            EventReminder.objects.create(event=self, reminder_time=reminder_time)
            
            
            
class EventReminder(models.Model):
    event = models.ForeignKey(Event, on_delete=models.CASCADE)  # Link to Event
    reminder_time = models.DateTimeField()  # When the reminder should be sent
    email_sent = models.BooleanField(default=False)  # Track email status

    def __str__(self):
        return f"Reminder for {self.event.description} at {self.reminder_time} - Sent: {self.email_sent}"


class Roadmap(models.Model):
    user = models.ForeignKey("Signup", on_delete=models.CASCADE)  # Use your custom user model
    title = models.CharField(max_length=255)
    created_at = models.DateTimeField(auto_now_add=True)


class RoadmapStep(models.Model):
    roadmap = models.ForeignKey(Roadmap, on_delete=models.CASCADE, related_name="steps")
    step_title = models.CharField(max_length=255)
    description = models.TextField()
    due_date = models.DateField()
    order = models.IntegerField()# Order of steps in roadmap
    completed = models.BooleanField(default=False)  # New field
    reminder_task_id = models.CharField(max_length=255, null=True, blank=True)  # Add this line



class Reminder(models.Model):
    user = models.ForeignKey(Signup, on_delete=models.CASCADE)  # Link to the user
    title = models.CharField(max_length=255)  # Reminder title
    message = models.TextField()  # Reminder message
    due_date = models.DateTimeField()  # When the reminder should be sent
    email = models.EmailField()  # User's email
    sent = models.BooleanField(default=False)  # Track if the reminder has been sent

    def __str__(self):
        return f"{self.title} - {self.user.email}"

 
 
 
