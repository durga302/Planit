from django.contrib import admin
from .models import (
    EventReminder, Quote, Reminder, Signup, TodoItem, StudyPlan, Question, 
    MonthlyProgress, UserProfile, Event, Subject, Note, 
    WeeklyProgress, Roadmap, RoadmapStep
)

# Register models
admin.site.register(Quote)
admin.site.register(Signup)
admin.site.register(TodoItem)
# admin.site.register(StudyPlan)
# admin.site.register(Event)
admin.site.register(Question)
admin.site.register(MonthlyProgress)
admin.site.register(Reminder)
# admin.site.register(Subject)
# admin.site.register(Note)
admin.site.register(WeeklyProgress)
# admin.site.register(Roadmap)
# admin.site.register(RoadmapStep)
admin.site.register(EventReminder)

# Customizing UserProfile in admin panel
@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'date_of_birth', 'gender')  
    search_fields = ('user__username', 'gender')  

# Customizing StudyPlan in admin panel
@admin.register(StudyPlan)
class StudyPlanAdmin(admin.ModelAdmin):
    list_display = ('user', 'subject', 'due_date')
    search_fields = ('user__username', 'subject')
    list_filter = ('due_date',)

# Customizing Event in admin panel
@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ('user', 'date', 'description')
    search_fields = ('user__username', 'description')
    list_filter = ('date',)

# Customizing Roadmap in admin panel
@admin.register(Roadmap)
class RoadmapAdmin(admin.ModelAdmin):
    list_display = ('user', 'title', 'created_at')
    search_fields = ('user__username', 'title')
    list_filter = ('created_at',)

# Customizing RoadmapStep in admin panel
@admin.register(RoadmapStep)
class RoadmapStepAdmin(admin.ModelAdmin):
    list_display = ('roadmap', 'step_title', 'due_date', 'completed')
    search_fields = ('roadmap__title', 'step_title')
    list_filter = ('due_date', 'completed')
