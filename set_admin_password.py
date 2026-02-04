"""
Script to set admin password
Usage: python set_admin_password.py
"""
import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'crop_yield_system.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()
admin = User.objects.get(username='admin')
admin.set_password('admin123')
admin.save()

print("✅ Admin password set to: admin123")
print("Login at: http://127.0.0.1:8000/admin/")
print("Username: admin")
print("Password: admin123")
