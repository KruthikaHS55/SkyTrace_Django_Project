from django.contrib import admin
from .models import Config, Execution, LogFile

@admin.register(Config)
class ConfigAdmin(admin.ModelAdmin):
    list_display = ('name', 'config_type', 'qrf', 'config_number', 'created_at')

@admin.register(Execution)
class ExecutionAdmin(admin.ModelAdmin):
    list_display = ('script_name', 'status', 'started_at', 'user')

@admin.register(LogFile)
class LogFileAdmin(admin.ModelAdmin):
    list_display = ('script_name', 'qrf', 'config_number', 'created_at')
