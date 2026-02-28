from django.urls import path

from PlanIt import views

urlpatterns = [
   path('',views.home,name='home'),
   path('index/',views.index,name='index'),
   path("signup/", views.signup_view, name="signup"),
   path("login/", views.login_view, name="login"),
   path("forgot-password/", views.send_otp, name="forgot_password"),
    path("verify-otp/", views.verify_otp, name="verify_otp"),
    path("reset-password/", views.reset_password, name="reset_password"),
   path("profile/", views.profile_view, name="profile"),
   path('logout/', views.logout_view, name='logout'),

   path('editprofile/',views.edit_profile,name='editprofile'),
   
   

   
   
   path('changepassword/', views.change_password, name='changepassword'),
   
  
   
   
  
   path('todolist/',views.todo_list, name='todolist'),
   path('delete/<int:task_id>/', views.delete_task, name='delete'),
   path('togglecompleted/<int:task_id>/', views.toggle_completed, name='togglecompleted'),
   
#--------------------------------------------------------------------------------------------------
   path('addstudyplan/',views.add_study_plan,name='addstudyplan'),
   
   path('studyplan/',views.study_plan,name='studyplan'),
   path('viewstudyplan/',views.viewstudyplan,name='viewstudyplan'),
   path('studyplandelete/<int:study_plan_id>/',views.delete_study_plan, name='deletestudyplan'),

   # path('planlist/',views.planlist,name='planlist'),
   
   
   path('studyplanlist/',views.study_plan_list,name='studyplanlist'),
   path('studyplandetails/<int:pk>/',views.study_plan_detail,name='studyplandetails'),
  
#--------------------------------------------------notes------------------------------------------------------
 
  
   path('subjectlist', views.subject_list, name='subjectlist'),
    path('addsubject/', views.add_subject, name='addsubject'),
    path('deletesubject/<int:subject_id>/', views.delete_subject, name='deletesubject'),
    path('subject/<int:subject_id>/', views.subject_notes, name='subjectnotes'),
    path('subject/<int:subject_id>/add_note/', views.add_note, name='addnote'),
   path('notedetail/<int:note_id>/', views.note_detail, name='notedetail'),
    path('notedelete/<int:note_id>/', views.delete_note, name='notedelete'),
   
   
   path('instructions', views.instructions_page, name='instructions'),
    path('test/', views.test_page, name='test'),
    path('result/', views.result_page, name='result'),
    path('performance/', views.performance_page, name='performance'),
   
 
 
 # URL to display monthly progress
    path('monthlyprogress/', views.monthly_progress, name='monthlyprogress'),

  
    
    
    path('calendar/<int:year>/<int:month>/', views.calendar_view, name="calendar"),
    path('calendar/<int:year>/<int:month>/<int:day>/add/', views.add_event, name="add_event"),
    path('edit_event/', views.edit_event, name='edit_event'),
    path('delete_event/', views.delete_event, name='delete_event'),
    
    
    
    
   path("createroadmap/", views.create_roadmap, name="create_roadmap"),
   path("roadmaps/", views.roadmap_list, name="roadmap_list"), 
   path("delete-roadmap/<int:roadmap_id>/", views.delete_roadmap, name="delete_roadmap"),
   path("roadmap/<int:roadmap_id>/", views.roadmap_view, name="roadmap_detail"),
   path('toggle-step/<int:step_id>/', views.toggle_step_completion, name='toggle-step'),

]



