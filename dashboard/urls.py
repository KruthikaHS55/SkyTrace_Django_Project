# from django.urls import path
# from . import views

# urlpatterns = [
#     path('', views.redirect_to_dashboard),
#     path('login/', views.login_view, name='login'),
#     path('logout/', views.logout_view, name='logout'),
#     path('dashboard/', views.dashboard_view, name='dashboard'),
#     path('logs/', views.logs_view, name='logs'),
#     path('run-test/', views.run_test_view, name='run_test'),
#     path('change-password/', views.change_password_view, name='change_password'),
#     path('api/log-preview/<int:log_id>/', views.log_preview_api, name='log_preview_api'),
#     path('api/execution-history/<int:config_id>/', views.execution_history_api, name='execution_history_api'),
#     path('upload-log/', views.logs_view, name='upload_log'),
# path('delete-logs/', views.delete_logs, name='delete_logs'),
# ]


from django.urls import path
from . import views

urlpatterns = [

    # 🔐 ROOT → LOGIN or DASHBOARD (based on auth)
    path('', views.redirect_to_dashboard, name='home'),

    # 🔐 AUTH
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),

    # 📊 MAIN PAGES
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('logs/', views.logs_view, name='logs'),

    # ⚙️ ACTIONS
    path('run-test/', views.run_test_view, name='run_test'),
    path('change-password/', views.change_password_view, name='change_password'),

    # 🗑️ DELETE LOGS
    path('delete-logs/', views.delete_logs, name='delete_logs'),

    # 🔍 APIs
    path('api/log-preview/<int:log_id>/', views.log_preview_api, name='log_preview_api'),
    path('api/execution-history/<int:config_id>/', views.execution_history_api, name='execution_history_api'),
]


