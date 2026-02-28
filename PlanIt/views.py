import calendar

import json

from django.core.mail import send_mail

from django.conf import settings

import random

from datetime import date, datetime, timedelta

from django.http import HttpResponse, JsonResponse

from django.shortcuts import get_object_or_404, redirect, render

from datetime import datetime

from django.urls import reverse

from django.utils import timezone

from django.utils.timezone import get_current_timezone

from django.utils.timezone import make_aware, now

from django.contrib.auth.hashers import make_password

from django.contrib.auth.hashers import check_password


from django.contrib import messages

from PlanIt.forms import RoadmapForm

from .models import    EventReminder, MonthlyProgress, Question, Quote, Roadmap, RoadmapStep, Signup, StudyPlan, Subject, Note, TodoItem,Event,Reminder, UserProfile



# Create your views here.
#----------------------------------------------------HOME---------------------------------------------------------------------------------------------

def home(request):
    return render(request,'home.html')

#----------------------------------------------------signup------------------------------------------------------------------------------

def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        password = request.POST.get("password")

        print(f"Received: {username}, {email}, {password}")  # Debugging

        if not username or not email or not password:
            messages.error(request, "All fields are required.")
            return redirect("signup")  # Redirect back to signup page

        if Signup.objects.filter(username=username).exists():
            messages.error(request, "Username already exists.")
        elif Signup.objects.filter(email=email).exists():
            messages.error(request, "Email already registered.")
        else:
            try:
                hashed_password = make_password(password)
                new_user = Signup.objects.create(username=username, email=email, password=hashed_password)
                print(f"User created: {new_user}")  # Debugging
                messages.success(request, "Signup successful. Please log in.")
                return redirect("login")  
            except Exception as e:
                print(f"Error saving user: {e}")  # Debugging
                messages.error(request, "Error registering user. Try again.")

    return render(request, "signup.html")





#-----------------------------------------------------------login----------------------------------------------------------------------------------------
def login_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        password = request.POST.get("password")
        remember_me = request.POST.get("remember_me")  # Check if "Remember Me" is selected

        try:
            user = Signup.objects.get(username=username)
            if check_password(password, user.password):  # Check hashed password
                request.session["user_id"] = user.id  
                if not remember_me:
                    request.session.set_expiry(0)  # Expires session when the browser is closed
                else:
                    request.session.set_expiry(1209600)  # 2 weeks expiry if "Remember Me" is checked
                
                messages.success(request, "Login successful.")
                return redirect("index")  # Redirect to index or dashboard
            else:
                messages.error(request, "Invalid username or password.")
        except Signup.DoesNotExist:
            messages.error(request, "Invalid username or password.")

    return render(request, "login.html")




def send_otp(request):
    if request.method == "POST":
        email = request.POST.get("email")

        try:
            user = Signup.objects.get(email=email)
            otp = random.randint(100000, 999999)  # Generate a 6-digit OTP
            request.session["reset_otp"] = otp
            request.session["reset_email"] = email
            request.session.set_expiry(300)  # OTP expires in 5 minutes

            send_mail(
                "Password Reset OTP",
                f"Your OTP for password reset is {otp}. Do not share this code with anyone.",
                settings.EMAIL_HOST_USER,
                [email],
                fail_silently=False,
            )
            messages.success(request, "OTP sent to your email.")
            return redirect("verify_otp")

        except Signup.DoesNotExist:
            messages.error(request, "No account found with this email.")

    return render(request, "forgott_password.html")

def verify_otp(request):
    if request.method == "POST":
        entered_otp = request.POST.get("otp")
        stored_otp = request.session.get("reset_otp")

        if stored_otp and str(entered_otp) == str(stored_otp):
            return redirect("reset_password")  # Redirect to password reset page
        else:
            messages.error(request, "Invalid OTP. Please try again.")

    return render(request, "verify_otp.html")


# Reset Password
def reset_password(request):
    if request.method == "POST":
        new_password = request.POST.get("password")
        email = request.session.get("reset_email")

        if email:
            user = Signup.objects.get(email=email)
            user.password = make_password(new_password)  # Hash new password
            user.save()
            messages.success(request, "Password reset successful. You can now login.")
            return redirect("login")

    return render(request, "reset_password.html")

#-----------------------------------------------------------index----------------------------------------------------------------------------------------


def index(request):
    # Retrieve the logged-in user ID from the session
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')  
    # Fetch the logged-in user
    try:
        user = Signup.objects.get(id=user_id)
        user_name = user.username
        user_email = user.email  
        profile, created = UserProfile.objects.get_or_create(user=user)  
    except Signup.DoesNotExist:
        messages.error(request, "User not found.")
        return redirect('login')  
   

     # Get last shown quote ID from session
    last_quote_id = request.session.get('last_quote_id')
    current_date = datetime.now().date().isoformat()

    if request.session.get('last_quote_date') != current_date:
        next_quote = Quote.objects.filter(id__gt=last_quote_id).order_by('id').first() if last_quote_id else Quote.objects.order_by('id').first()
        if not next_quote:
            next_quote = Quote.objects.order_by('id').first()  # Restart from first quote

        request.session['last_quote_id'] = next_quote.id if next_quote else None
        request.session['last_quote_date'] = current_date
    else:
        next_quote = Quote.objects.filter(id=last_quote_id).first() if last_quote_id else Quote.objects.order_by('id').first()
    
    # Remove reminder creation for TodoItem
    if request.method == "POST":
        task_name = request.POST.get('task')
        if task_name:
            TodoItem.objects.create(task=task_name, user=user)  
        return redirect('index')  

    action = request.GET.get('action')
    task_id = request.GET.get('task_id')
    if action and task_id:
        task = get_object_or_404(TodoItem, id=task_id, user=user)  
        if action == "delete":
            task.delete()
        elif action == "toggle":
            task.is_completed = not task.is_completed
            task.save()
        return redirect('index')  

    tasks = TodoItem.objects.filter(user=user)

    # Fetch only study plan reminders
    # due_reminders = Reminder.objects.filter(
    #     study_plan__user=user, 
    #     remind_at__lte=now(),
    #     sent=False
    # )

    # # Send email reminders (only for study plans)
    # for reminder in due_reminders:
    #     send_mail(
    #         subject=f"Reminder: {reminder.title}",
    #         message=f"Hello {user_name},\n\n{reminder.message}",
    #         from_email="durgadd302@gmail.com",
    #         recipient_list=[user_email],
    #         fail_silently=False,  
    #     )
    #     reminder.sent = True  
    #     reminder.save()

   
    current_date = datetime.now()
    # Pass data to the template
    context = {
        'user_name': user_name or "Guest", 
        'next_quote': next_quote,
        'tasks': tasks,
        # 'reminders': due_reminders,  
        'profile': profile, 
        "current_year": current_date.year,
        "current_month": current_date.month,
    }
    return render(request, 'index.html', context)

#-----------------------------------------------------------login----------------------------------------------------------------------------------------



def logout_view(request):
    if "user_id" in request.session:  # Check if the user is logged in
        del request.session["user_id"]  # Remove user ID from session
        messages.success(request, "You have been logged out successfully.")
    else:
        messages.warning(request, "You are not logged in.")
    return redirect("login")  # Redirect to the login page


#-------------------------------------------------------------------------profile------------------------------------------


def profile_view(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")  # Redirect to login if not logged in

    user_profile = UserProfile.objects.get(user_id=user_id)

    if request.method == "POST":
        user_profile.date_of_birth = request.POST.get("date_of_birth")
        user_profile.gender = request.POST.get("gender")
        user_profile.save()
        messages.success(request, "Profile updated successfully.")

    return render(request, "profileae.html", {"profile": user_profile})
def edit_profile(request):
    user_id = request.session.get("user_id")
    if not user_id:
        return redirect("login")

    try:
        user_profile = UserProfile.objects.get(user_id=user_id)
        user = Signup.objects.get(id=user_id)  # Get user from custom Signup model
    except (UserProfile.DoesNotExist, Signup.DoesNotExist):
        messages.error(request, "User profile not found.")
        return redirect("profile")

    default_image_path = "profile_images/default.jpeg"

    if request.method == "POST":
        # Update Username
        new_username = request.POST.get("username")
        if new_username and new_username != user.username:
            if Signup.objects.filter(username=new_username).exclude(id=user_id).exists():
                messages.error(request, "Username already taken.")
                return render(request, "profileedit.html", {"profile": user_profile})
            user.username = new_username

        # Update Email
        new_email = request.POST.get("email")
        if new_email and new_email != user.email:
            if Signup.objects.filter(email=new_email).exclude(id=user_id).exists():
                messages.error(request, "Email already in use.")
                return render(request, "profileedit.html", {"profile": user_profile})
            user.email = new_email

        # Handle Date of Birth
        date_of_birth = request.POST.get("date_of_birth")
        if date_of_birth:
            try:
                user_profile.date_of_birth = datetime.strptime(date_of_birth, "%Y-%m-%d").date()
            except ValueError:
                messages.error(request, "Invalid date format.")
                return render(request, "profileedit.html", {"profile": user_profile})

        # Handle Profile Image Deletion
        if request.POST.get("delete_image") == "true":
            if user_profile.image and user_profile.image.name != default_image_path:
                user_profile.image.delete(save=False) 
                user_profile.image = default_image_path  
            messages.success(request, "Profile image removed. Default image restored.")

        #  Handle Gender Update
        user_profile.gender = request.POST.get("gender")

        #  Handle Profile Image Upload
        if "image" in request.FILES:
            user_profile.image = request.FILES["image"]

        #  Save Changes
        user_profile.save()
        user.save()  
        messages.success(request, "Profile updated successfully.")
        return redirect("profile")

    return render(request, "profileedit.html", {"profile": user_profile})


#-----------------------------------------------------------change password----------------------------------------------------------------------------------------

def change_password(request):
    if request.method == "POST":
        # Get form data
        current_password = request.POST.get("currentpassword")
        new_password = request.POST.get("newpassword")
        confirm_password = request.POST.get("confirmpassword")

        # Check if the user is logged in
        user_id = request.session.get("user_id")
        if not user_id:
            messages.error(request, "You must be logged in to change your password.")
            return redirect("login")

        try:
            # Fetch the logged-in user
            user = Signup.objects.get(id=user_id)

            # Validate the current password
            if user.password != current_password:
                messages.error(request, "The current password is incorrect.")
                return redirect("index")  

            # Validate new password and confirmation
            if new_password != confirm_password:
                messages.error(request, "New password and confirmation do not match.")
                return redirect("changepassword1")

            # Update the password and save
            user.password = new_password
            user.save()
            messages.success(request, "Password changed successfully.")
            return redirect("index")  

        except Signup.DoesNotExist:
            messages.error(request, "User does not exist.")
            return redirect("login")

    return render(request, "changepassword.html")  


#-------------------------------------------------------to-do list--------------------------------------------------------------------------------------

def todo_list(request):
    user = get_object_or_404(Signup, id=request.session['user_id'])  
    if request.method == "POST":
        task = request.POST.get('task')
        if task:
            TodoItem.objects.create(task=task, user=user) 
        return redirect('todolist')

    tasks = TodoItem.objects.filter(user=user)  
    return render(request, 'todolist.html', {'tasks': tasks})

def delete_task(request, task_id):
    user = get_object_or_404(Signup, id=request.session['user_id'])
    task = get_object_or_404(TodoItem, id=task_id, user=user)  
    task.delete()
    return redirect('todolist')


def toggle_completed(request, task_id):
    user = get_object_or_404(Signup, id=request.session['user_id'])
    task = get_object_or_404(TodoItem, id=task_id, user=user)   
    task.is_completed = not task.is_completed
    task.save()
    return redirect('todolist')
   

#--------------------------------------------------------studyplan------------------------------------------------------------------------------




def add_study_plan(request):
    user = get_object_or_404(Signup, id=request.session.get('user_id'))  

    if request.method == 'POST':
        subject = request.POST.get('subject', '').strip()
        description = request.POST.get('description', '').strip()
        due_date_str = request.POST.get('due_date', '').strip()
        tasks_str = request.POST.get('tasks', '').strip()

        if not subject or not description or not due_date_str:
            messages.error(request, "All fields are required.")
            return redirect('addstudyplan')

        try:
            due_date = make_aware(datetime.strptime(due_date_str, "%Y-%m-%d %H:%M"))

            if due_date < now():
                messages.error(request, "Due date must be in the future.")
                return redirect('addstudyplan')

        except ValueError:
            messages.error(request, "Invalid date format. Use YYYY-MM-DD HH:MM.")
            return redirect('addstudyplan')

        # Save study plan
        study_plan = StudyPlan.objects.create(
            user=user, subject=subject, description=description, 
            due_date=due_date, tasks=tasks_str
        )

        # Schedule reminders (1 day before & on the due date)
        reminder_times = [
            study_plan.due_date - timedelta(days=1),  # 1 day before
            study_plan.due_date  # On the due date
        ]
        reminders = []
        for reminder_time in reminder_times:
            if reminder_time > now():
                reminder=Reminder.objects.create(
                    user=user,
                    title=f"Study Plan Reminder: {subject}",
                    message=f"Reminder: Complete your study plan for {subject}.",
                    due_date=reminder_time,
                    email=user.email
                )
                reminders.append(reminder)
        # Assign reminder_task_id
        if reminders:
            study_plan.reminder_task_id = reminders[0].id
            study_plan.save()
        messages.success(request, "Study plan added successfully!")
        return redirect('studyplan')

    return render(request, 'addstudyplan.html')



def delete_study_plan(request, study_plan_id):
    user_id = request.session.get("user_id")
    if not user_id:
        return HttpResponse("User not logged in", status=401)

    study_plan = get_object_or_404(StudyPlan, id=study_plan_id)

    # Ensure the logged-in user is the owner of the study plan
    if study_plan.user.id != user_id:
        messages.error(request, "You are not authorized to delete this study plan.")
        return redirect("studyplan")

    #  Delete both reminders linked to the study plan
    Reminder.objects.filter(title__icontains="Study Plan Reminder", due_date__range=[study_plan.due_date - timedelta(days=1), study_plan.due_date]).delete()

    #  Delete the study plan
    study_plan.delete()

    messages.success(request, "Study plan deleted successfully.")
    return redirect("studyplan")


def study_plan(request):
    user = get_object_or_404(Signup, id=request.session['user_id'])  
    study_plans = StudyPlan.objects.filter(user=user).order_by('-id')  
    return render(request, 'studyplan.html', {'study_plans': study_plans})

def viewstudyplan(request):
    user = get_object_or_404(Signup, id=request.session['user_id'])
    reminders = Reminder.objects.filter(study_plan__user=user, remind_at__lte=timezone.now()).order_by('-remind_at')
    
    return render(request, 'studyplan.html', {'reminders': reminders})

def study_plan_list(request):
    plans = StudyPlan.objects.all()
    return render(request, 'index.html', {'plans': plans})

# Detail view for a single study plan
def study_plan_detail(request, pk):
    user = get_object_or_404(Signup, id=request.session['user_id'])
    plan = get_object_or_404(StudyPlan, pk=pk, user=user)
    
    # Fetch related steps if they exist
    steps = plan.steps.all() if hasattr(plan, 'steps') else []

    return render(request, 'studyplandetails.html', {'plan': plan, 'steps': steps})



#---------------------------------------------------notes-----------------------------------------------------------------------
def subject_list(request):
    user_id = request.session.get('user_id')

    if not user_id:
        return HttpResponse("User not logged in", status=401)

    print(f"User ID in session: {user_id}")  
    try:
        user = Signup.objects.get(id=user_id)  
        subjects = Subject.objects.filter(user=user)
        return render(request, 'subjects.html', {'subjects': subjects})
    except Signup.DoesNotExist:
        return HttpResponse("User not found", status=404)



def add_subject(request):
    if request.method == 'POST':
        subject_name = request.POST.get('name')

        if 'user_id' in request.session:  
            user_id = request.session['user_id']
            try:
                signup_user = Signup.objects.get(id=user_id) 
            except Signup.DoesNotExist:
                return redirect('login')

            #  Ensure user is assigned to the subject
            new_subject = Subject(name=subject_name, user=signup_user)
            new_subject.save()

            return redirect('subjectlist')

    return render(request, 'addsubject.html')




def delete_subject(request, subject_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    subject = get_object_or_404(Subject, id=subject_id, user_id=user_id)  
    
    # Deleting the subject will also delete all related notes due to CASCADE in the Note model
    subject.delete()

    messages.success(request, "Subject and all related notes deleted successfully.")
    return redirect('subjectlist')

def subject_notes(request, subject_id):
    if 'user_id' not in request.session:
        return redirect('login')

    user_id = request.session['user_id']
    user = Signup.objects.get(id=user_id)
    
    try:
        subject = Subject.objects.get(id=subject_id, user=user)  
        notes = Note.objects.filter(subject=subject, user=user)  

        return render(request, 'notes.html', {'notes': notes, 'subject': subject})

    except Subject.DoesNotExist:
        return redirect('subjectlist')  




def add_note(request, subject_id):
    if 'user_id' not in request.session:
        return redirect('login')  

    user_id = request.session['user_id']
    subject = get_object_or_404(Subject, id=subject_id, user__id=user_id)  
    if request.method == "POST":
        title = request.POST.get("title")
        content = request.POST.get("content")

        if title and content:
            Note.objects.create(
                user=Signup.objects.get(id=user_id),  
                subject=subject,
                title=title,
                content=content,
                created_at=now()
            )

        return redirect("subjectnotes", subject_id=subject.id)

    return render(request, "addnote.html", {'subject': subject})

def note_detail(request, note_id):
    if 'user_id' not in request.session:
        return redirect('login')

    user_id = request.session['user_id']
    note = get_object_or_404(Note, id=note_id, user_id=user_id)  

    return render(request, 'notedetails.html', {'note': note, 'subject': note.subject})

def delete_note(request, note_id):
    user_id = request.session.get('user_id')
    if not user_id:
        return redirect('login')

    note = get_object_or_404(Note, id=note_id, user_id=user_id)  
    subject_id = note.subject.id
    note.delete()

    return redirect('subjectnotes', subject_id=subject_id)



#------------------------------------------assessment------------------------------------------------------------------------------------------------------------------------



def instructions_page(request):
    fields = Question.objects.values_list('field', flat=True).distinct()
    subfields = {field: list(Question.objects.filter(field=field).values_list('subfield', flat=True).distinct()) for field in fields}
    return render(request, "instructions.html", {"fields": fields, "subfields": subfields})



def test_page(request):
    if request.method == "GET":
        field = request.GET.get('field')
        subfield = request.GET.get('subfield')

        questions = Question.objects.filter(field=field, subfield=subfield)
        selected_questions = random.sample(list(questions), min(len(questions), 10))  

        return render(request, "test.html", {"questions": selected_questions})


def result_page(request):
    if request.method == "POST":
        question_ids = request.POST.getlist('question_ids')
        answers = {key.split('_')[1]: value for key, value in request.POST.items() if key.startswith('answer_')}

        questions = Question.objects.filter(id__in=question_ids)
        total_score = 0
        total_questions = len(questions)
        detailed_results = []

        for question in questions:
            user_answer = answers.get(str(question.id))
            is_correct = user_answer == question.correct_option
            total_score += 1 if is_correct else 0

            detailed_results.append({
                "question": question.question_text,
                "user_answer": user_answer,
                "correct_answer": question.correct_option,
            })

        # Calculate percentages
        correct_percentage = (total_score / total_questions) * 100 if total_questions > 0 else 0
        incorrect_percentage = 100 - correct_percentage

        # Save detailed results and score to the session
        request.session['detailed_results'] = detailed_results
        request.session['total_score'] = total_score

        return render(request, "result.html", {
            "score": total_score,
            "correct_percentage": correct_percentage,
            "incorrect_percentage": incorrect_percentage,
        })



def performance_page(request):
    detailed_results = request.session.get('detailed_results', [])
    total_score = request.session.get('total_score', 0)
    return render(request, "performance.html", {"results": detailed_results, "score": total_score})



def monthly_progress(request):
    user_id = request.session.get('user_id')  
    if not user_id:
        return render(request, "monthlyprogress.html", {"message": "Please log in to view your progress."})

    user = get_object_or_404(Signup, id=user_id) 
    today = date.today()

    # Get monthly progress
    monthly_progress = MonthlyProgress.objects.filter(user=user, month=today.month, year=today.year)

    # Get start of the current week (Monday)
    start_of_week = today - timedelta(days=today.weekday())

    # Get weekly progress (if applicable in your model)
    weekly_progress = MonthlyProgress.objects.filter(
        user=user,
        month=today.month,  # Same month
        year=today.year  # Same year
    ).filter(
        id__in=[p.id for p in monthly_progress if start_of_week <= today]  
    )

    context = {
        "user": user,
        "monthly_progress": monthly_progress,
        "weekly_progress": weekly_progress,
        "monthly_message": "No progress recorded for this month." if not monthly_progress.exists() else None,
        "weekly_message": "No progress recorded for this week." if not weekly_progress.exists() else None,
    }

    return render(request, "monthlyprogress.html", context)




#---------------------------------------------------------------calendar-------------------------------------------------------------------------------
def calendar_view(request, year, month):
    print(f"Calendar View Called: year={year}, month={month}")

    if "user_id" not in request.session:  
        return redirect("login")  

    user = Signup.objects.get(id=request.session["user_id"])
    year, month = int(year), int(month)

    today = date.today()
    current_day = today.day if today.year == year and today.month == month else None  

    if request.method == "POST":
        print(f"Processing POST request for {year}-{month}")
        try:
            event_id = request.POST.get("event_id")
            event_date = date(int(request.POST["year"]), int(request.POST["month"]), int(request.POST["day"]))
            description = request.POST["description"]

            if event_id:
                event = Event.objects.get(id=event_id, user=user)
                event.description = description
                event.save()
            else:
                Event.objects.create(user=user, date=event_date, description=description)

        except Exception as e:
            print(f"Error processing event: {e}")

        return redirect(reverse("calendar", args=[year, month]))  # Ensure correct redirect

    # Fix first_day calculation
    first_day, num_days = calendar.monthrange(year, month)
    first_day = (first_day + 1) % 7  

    month_days = [0] * first_day + list(range(1, num_days + 1))

    events = Event.objects.filter(user=user, date__year=year, date__month=month)
    event_dict = {event.date.day: {"id": event.id, "description": event.description} for event in events}

    prev_month = (month - 1) if month > 1 else 12
    prev_year = year if month > 1 else year - 1
    next_month = (month + 1) if month < 12 else 1
    next_year = year if month < 12 else year + 1

    return render(request, "calendar.html", {
        "year": year,
        "month": month,
        "month_name": calendar.month_name[month],
        "month_days": month_days,
        "event_dict": event_dict,
        "prev_year": prev_year,
        "prev_month": prev_month,
        "next_year": next_year,
        "next_month": next_month,
        "current_day": current_day,
    })




def add_event(request, year, month, day):
    if "user_id" not in request.session:
        return redirect("login")  

    user = get_object_or_404(Signup, id=request.session["user_id"])
    
    if request.method == "POST":
        description = request.POST.get("description", "").strip()
        if not description:
            messages.error(request, "Description is required.")
            return redirect("calendar", year=year, month=month)

        try:
            # ✅ Convert to timezone-aware datetime
            event_date = make_aware(datetime(year, month, day, 12, 0, 0))  
            current_time = now()

            print(f"📝 Creating Event: {event_date} (Now: {current_time})")

            if event_date < current_time:
                messages.error(request, "Event date must be in the future.")
                return redirect("calendar", year=year, month=month)

        except ValueError:
            messages.error(request, "Invalid date format.")
            return redirect("calendar", year=year, month=month)

        # ✅ Save the event in the database
        event = Event.objects.create(user=user, date=event_date, description=description)
        print(f"✅ Event Created: {event.id} at {event.date}")

        # ✅ Reminder times
        reminder_times = [
            event.date - timedelta(days=1),  
            event.date - timedelta(hours=10)
        ]

        created_reminders = []
        for reminder_time in reminder_times:
            print(f"🔍 Checking reminder time: {reminder_time}")

            if reminder_time > current_time:
                reminder = EventReminder.objects.create(
                    event=event, 
                    reminder_time=reminder_time, 
                    email_sent=False  
                )
                created_reminders.append(reminder)
                print(f"✅ Reminder Created: {reminder.id} at {reminder.reminder_time}")
            else:
                print(f"⚠️ Skipping Reminder: {reminder_time} is in the past!")

        if created_reminders:
            event.reminder_task_id = str(created_reminders[0].id)  
            event.save()

        messages.success(request, "Event added successfully with reminders!")
        return redirect("calendar", year=year, month=month)

    return render(request, "calendar.html", {"year": year, "month": month})


def edit_event(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)  # Get JSON data from the request
            event_id = data.get("event_id")
            new_description = data.get("description")

            # Fetch the event from the database
            event = Event.objects.get(id=event_id)

            # Update the event description
            event.description = new_description
            event.save()

            return JsonResponse({"success": True})
        except Exception as e:
            return JsonResponse({"error": str(e)})
def delete_event(request):
    if request.method == "POST":
        try:
            data = json.loads(request.body)
            event_id = data.get("event_id")

            # Fetch and delete the event
            event = Event.objects.get(id=event_id)
            event.delete()

            return JsonResponse({"success": True})
        except Event.DoesNotExist:
            return JsonResponse({"error": "Event not found"})

#----------------------------------------------------------------------Roadmap-----------------------------------------------------------------------------------------------------
def create_roadmap(request):
    if "user_id" not in request.session:
        return redirect("login")  

    if request.method == "POST":
        roadmap_form = RoadmapForm(request.POST)
        if roadmap_form.is_valid():
            roadmap = roadmap_form.save(commit=False)
            roadmap.user_id = request.session["user_id"]
            roadmap.save()
            roadmap.refresh_from_db()

            step_titles = request.POST.getlist("step_title[]")
            descriptions = request.POST.getlist("description[]")
            due_dates = request.POST.getlist("due_date[]")

            user = get_object_or_404(Signup, id=request.session["user_id"])

            for index in range(len(step_titles)):
                try:
                    due_date = make_aware(datetime.strptime(due_dates[index], "%Y-%m-%d"))
                except ValueError:
                    continue  

                step = RoadmapStep.objects.create(
                    roadmap=roadmap,
                    step_title=step_titles[index],
                    description=descriptions[index],
                    due_date=due_date,
                    order=index + 1
                )

                if step.due_date > now():
                    reminder = Reminder.objects.create(
                        user=user,
                        title=f"Roadmap Reminder: {step.step_title}",
                        message=f"Step '{step.step_title}' is due today in your roadmap.",
                        due_date=step.due_date,
                        email=user.email
                    )

                    #  Assign `reminder_task_id`
                    step.reminder_task_id = reminder.id
                    step.save()
                    print(f" Reminder ID {reminder.id} saved for step {step.step_title}")

            return redirect(reverse("roadmap_detail", kwargs={"roadmap_id": roadmap.id}))

    else:
        roadmap_form = RoadmapForm()
    
    return render(request, "roadmap_create.html", {"roadmap_form": roadmap_form})


def roadmap_view(request, roadmap_id):
    roadmap = Roadmap.objects.get(id=roadmap_id)
    steps = RoadmapStep.objects.filter(roadmap=roadmap).order_by("order")  # Fetch steps
    return render(request, "display_roadmap.html", {"roadmap": roadmap, "steps": steps})




def roadmap_list(request):
    roadmaps = Roadmap.objects.all()  # Fetch all roadmaps
    return render(request, "roadmaplist.html", {"roadmaps": roadmaps})


def delete_roadmap(request, roadmap_id):
    if "user_id" not in request.session:
        return redirect("login")

    roadmap = get_object_or_404(Roadmap, id=roadmap_id, user_id=request.session["user_id"])

    #  Delete all roadmap-related reminders (both roadmap and steps)
    Reminder.objects.filter(
        user_id=request.session["user_id"]
    ).filter(
        title__icontains=f"Roadmap Reminder - {roadmap.title}"  # Roadmap-level reminders
    ).delete()

    #  Delete step-specific reminders
    step_titles = RoadmapStep.objects.filter(roadmap=roadmap).values_list("step_title", flat=True)
    for step_title in step_titles:
        Reminder.objects.filter(
            user_id=request.session["user_id"],
            title=f"Roadmap Reminder: {step_title}"
        ).delete()

    #  Delete roadmap steps
    RoadmapStep.objects.filter(roadmap=roadmap).delete()

    #  Delete the roadmap itself
    roadmap.delete()

    return redirect("roadmap_list")



def toggle_step_completion(request, step_id):
    if request.method == "POST":
        step = get_object_or_404(RoadmapStep, id=step_id)
        step.completed = not step.completed  # Toggle status
        step.save()
        return JsonResponse({"completed": step.completed})
#--------------------------------------------end---------------------------------------------------------------









