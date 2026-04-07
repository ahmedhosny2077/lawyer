from django.urls import path

from . import views

app_name = 'settings_app'

urlpatterns = [
    path('', views.GeneralSettingsView.as_view(), name='general'),
    path('app/', views.AppSettingsView.as_view(), name='app_settings'),
    path('invoice/', views.InvoiceSettingsView.as_view(), name='invoice_settings'),
    path('users/', views.UsersSettingsView.as_view(), name='users'),
    path('users/create/', views.UserCreateView.as_view(), name='user_create'),
    path('users/<uuid:user_id>/toggle/', views.UserToggleActiveView.as_view(), name='user_toggle'),
    path('users/<uuid:user_id>/delete/', views.UserDeleteView.as_view(), name='user_delete'),
    path('users/<uuid:user_id>/permissions/', views.UserPermissionsView.as_view(), name='user_permissions'),
    path('change-password/', views.ChangePasswordView.as_view(), name='change_password'),
    path('working-hours/', views.WorkingHoursView.as_view(), name='working_hours'),
    path('backup/', views.BackupView.as_view(), name='backup'),
    path('backup/create/', views.BackupCreateView.as_view(), name='backup_create'),
    path('backup/download/<str:filename>/', views.BackupDownloadView.as_view(), name='backup_download'),
    path('backup/delete/<str:filename>/', views.BackupDeleteView.as_view(), name='backup_delete'),
    path('backup/restore/<str:filename>/', views.BackupRestoreView.as_view(), name='backup_restore'),
    path('backup/upload/', views.BackupUploadView.as_view(), name='backup_upload'),
    path('backup/settings/', views.BackupSettingsUpdateView.as_view(), name='backup_settings_update'),
    path('backup/health/', views.DatabaseHealthView.as_view(), name='db_health'),
    path('whatsapp/', views.WhatsAppSettingsView.as_view(), name='whatsapp'),
    path('whatsapp/test/', views.WhatsAppTestView.as_view(), name='whatsapp_test'),
    path('whatsapp/flush-queue/', views.WhatsAppFlushQueueView.as_view(), name='whatsapp_flush_queue'),
    path('notifications/', views.NotificationsSettingsView.as_view(), name='notifications'),
    path('activity-log/', views.ActivityLogView.as_view(), name='activity_log'),
    path('license/', views.LicenseView.as_view(), name='license'),
    path('dark-mode/', views.DarkModeToggleView.as_view(), name='dark_mode'),
    path('switch-user/', views.SwitchUserView.as_view(), name='switch_user'),
    path('export/', views.ExportDataView.as_view(), name='export_data'),
    path('export/csv/', views.ExportCSVView.as_view(), name='export_csv'),
    path('about/', views.AboutView.as_view(), name='about'),
    path('factory-reset/', views.FactoryResetView.as_view(), name='factory_reset'),
    path('courts/', views.CourtsListView.as_view(), name='courts'),

    # إعدادات القضايا والمحامين
    path('cases-lawyers/', views.CasesLawyersSettingsView.as_view(), name='cases_lawyers'),
    path('cases-lawyers/lawyer/add/', views.LawyerCreateView.as_view(), name='lawyer_create'),
    path('cases-lawyers/lawyer/<uuid:pk>/edit/', views.LawyerEditView.as_view(), name='lawyer_edit'),
    path('cases-lawyers/lawyer/<uuid:pk>/toggle/', views.LawyerToggleView.as_view(), name='lawyer_toggle'),
    path('cases-lawyers/lawyer/<uuid:pk>/delete/', views.LawyerDeleteView.as_view(), name='lawyer_delete'),
    path('cases-lawyers/category/add/', views.CaseCategoryCreateView.as_view(), name='category_create'),
    path('cases-lawyers/category/<uuid:pk>/edit/', views.CaseCategoryEditView.as_view(), name='category_edit'),
    path('cases-lawyers/category/<uuid:pk>/toggle/', views.CaseCategoryToggleView.as_view(), name='category_toggle'),
    path('cases-lawyers/category/<uuid:pk>/delete/', views.CaseCategoryDeleteView.as_view(), name='category_delete'),
    path('cases-lawyers/court/add/', views.CourtCreateView.as_view(), name='court_create'),
    path('cases-lawyers/court/<uuid:pk>/edit/', views.CourtEditView.as_view(), name='court_edit'),
    path('cases-lawyers/court/<uuid:pk>/toggle/', views.CourtToggleView.as_view(), name='court_toggle'),
    path('cases-lawyers/court/<uuid:pk>/delete/', views.CourtDeleteView.as_view(), name='court_delete'),
    path('cases-lawyers/session-type/add/', views.SessionTypeCreateView.as_view(), name='session_type_create'),
    path('cases-lawyers/session-type/<uuid:pk>/edit/', views.SessionTypeEditView.as_view(), name='session_type_edit'),
    path('cases-lawyers/session-type/<uuid:pk>/toggle/', views.SessionTypeToggleView.as_view(), name='session_type_toggle'),
    path('cases-lawyers/session-type/<uuid:pk>/delete/', views.SessionTypeDeleteView.as_view(), name='session_type_delete'),

    # قوالب الرسائل
    path('message-templates/', views.MessageTemplatesView.as_view(), name='message_templates'),
    path('message-templates/<uuid:pk>/update/', views.MessageTemplateUpdateView.as_view(), name='message_template_update'),
    path('message-templates/<uuid:pk>/reset/', views.MessageTemplateResetView.as_view(), name='message_template_reset'),

    # الموظفون
    path('employees/', views.EmployeesListView.as_view(), name='employees'),
    path('employees/add/', views.EmployeeCreateView.as_view(), name='employee_create'),
    path('employees/<uuid:pk>/edit/', views.EmployeeEditView.as_view(), name='employee_edit'),
    path('employees/<uuid:pk>/toggle/', views.EmployeeToggleView.as_view(), name='employee_toggle'),
    path('employees/<uuid:pk>/delete/', views.EmployeeDeleteView.as_view(), name='employee_delete'),
]
