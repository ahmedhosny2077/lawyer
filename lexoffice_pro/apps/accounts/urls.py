from django.urls import path
from . import views

app_name = 'accounts'

urlpatterns = [
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('change-password/', views.change_password_view, name='change_password'),
    path('users/', views.UserListView.as_view(), name='user_list'),
    path('clear-login-welcome/', views.clear_login_welcome, name='clear_login_welcome'),
    path('whatsapp-otp/send/', views.whatsapp_send_otp, name='whatsapp_otp_send'),
    path('whatsapp-otp/verify/', views.whatsapp_verify_otp, name='whatsapp_otp_verify'),
    path('forgot-password/send/', views.forgot_password_send, name='forgot_password_send'),
    path('forgot-password/verify/', views.forgot_password_verify, name='forgot_password_verify'),
]
