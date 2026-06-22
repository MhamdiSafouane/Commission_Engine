import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'commission_engine.settings')
django.setup()

from django.contrib.auth import get_user_model
User = get_user_model()

if not User.objects.filter(username='admin').exists():
    admin_user = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    admin_user.role = 'ADMIN'
    admin_user.save()
    print("Superuser 'admin' created successfully with password 'admin123' and role 'ADMIN'.")
else:
    print("Superuser 'admin' already exists.")
