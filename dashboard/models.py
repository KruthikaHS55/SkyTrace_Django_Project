from django.db import models
from django.contrib.auth.models import User

class Config(models.Model):
    CONFIG_TYPES = [
        ('ethernet', 'Ethernet'),
        ('fibre_channel', 'Fibre Channel'),
    ]
    name = models.CharField(max_length=200)
    config_type = models.CharField(max_length=50, choices=CONFIG_TYPES, default='ethernet')
    qrf = models.IntegerField(default=200)
    config_number = models.IntegerField(default=6)
    data = models.JSONField(default=dict, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.name} (QRF:{self.qrf} Config:{self.config_number})"

class Execution(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('running', 'Running'),
        ('success', 'Success'),
        ('failed', 'Failed'),
    ]
    config = models.ForeignKey(Config, on_delete=models.CASCADE, related_name='executions')
    script_name = models.CharField(max_length=200)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    started_at = models.DateTimeField(auto_now_add=True)
    finished_at = models.DateTimeField(null=True, blank=True)
    output = models.TextField(blank=True, default='')
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"{self.script_name} - {self.status}"

class LogFile(models.Model):
    execution = models.ForeignKey(Execution, on_delete=models.CASCADE, related_name='logs', null=True, blank=True)

    qrf = models.IntegerField(default=200)
    config_number = models.IntegerField(default=6)
    script_name = models.CharField(max_length=200)

    log_file = models.FileField(upload_to='logs/', null=True, blank=True)  # ✅ FILE UPLOAD
    log_content = models.TextField(blank=True, default='')

    file_count = models.IntegerField(default=1)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.script_name} - QRF:{self.qrf}"