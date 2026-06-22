import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'commission_engine.settings')
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
try:
    admin = User.objects.filter(username='admin').first()
    if admin:
        admin.role = 'ADMIN'
        admin.save()
        print("Set admin role to ADMIN")
    business = User.objects.filter(username='business').first()
    if not business:
        User.objects.create_user(username='business', password='business123', role='BUSINESS_USER')
        print("Created business user")
    for u in User.objects.all():
        print(f"User: {u.username}, Role: {u.role}")
except Exception as e:
    print("Error:", e)
