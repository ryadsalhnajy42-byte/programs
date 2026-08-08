'''from django.urls import path
from . import views
urlpatterns = [
    path('', views.home, name='posts'),
    path('about/', views.about, name='about'),

    
]'''

from django.urls import path
from .import views

urlpatterns = [
    path('', views.splash_view, name='splash_view'),#صفحه الترحيب 
    path('login/', views.login_view, name='login'),
    path('signup/', views.signup_view, name='signup_view'),
    path('update_profile/', views.update_profile, name='update_profile'),

    path('manage_users/', views.manage_users, name='manage_users'),
    path('delete/<int:user_id>/', views.delete_user, name='delete_user'),


    path('logout/', views.logout_view, name='logout'),
    path('home/', views.home_view, name='home'),
    path('search/', views.search_view, name='search'),
    path('course/<int:course_id>/', views.course_detail_view, name='course_detail'),
    path('course/<int:course_id>/video/', views.course_video_view, name='course_video'),
    path('course/<int:course_id>/quiz/', views.course_quiz_view, name='course_quiz'),
    path('courses/', views.course_list, name='course_list'),
    path('courses/add/', views.add_course, name='add_course'),

    path('notifications/', views.notifications_view, name='notifications'),
    path('profile/', views.profile_view, name='profile'),
    path('checkout/<int:course_id>/', views.checkout_view, name='checkout'),
    path('support/', views.support_view, name='support'),
    #path('settings/', views.set_language, name='settings'),
    path('support/messages/', views.support_messages_view, name='support_messages'),
    path('toggle-dark-mode/', views.toggle_dark_mode, name='toggle_dark_mode'),
    
    path('set-language/<str:lang_code>/', views.set_language, name='set_language'),

]