
from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.login_page, name='login'),
    path('register/', views.register_page, name='register'),
    path('dashboard/', views.dashboard_page, name='dashboard'),
    path('generator/', views.generator_page, name='generator'),
    path('history/', views.history_page, name='history'),
    path('settings/', views.settings_page, name='settings'),
    path('update-username/', views.update_username, name='update_username'),
    path('change-password/', views.change_password, name='change_password'),
    path('delete-account/', views.delete_account, name='delete_account'),
    path('send-otp/', views.send_otp, name='send_otp'),
    path('verify-otp/', views.verify_otp, name='verify_otp'),
    path('reset-password/', views.reset_password, name='reset_password'),
    path('logout/', views.logout_page, name='logout'),
    path(
    'save-generated-image/',
    views.save_generated_image,
    name='save_generated_image'
),
    path(
    'delete-generated-image/<int:image_id>/',
    views.delete_generated_image,
    name='delete_generated_image'
),

path(
    'clear-generated-images/',
    views.clear_generated_images,
    name='clear_generated_images'
),
path('chatbot-api/', views.chatbot_api, name='chatbot_api'),
path('select-plan/', views.select_plan, name='select_plan'),
path('subscribe-newsletter/', views.subscribe_newsletter, name='subscribe_newsletter'),

]
