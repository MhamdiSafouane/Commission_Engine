import os, sys
os.environ['DJANGO_SETTINGS_MODULE'] = 'commission_engine.settings'
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import django
django.setup()

from django.contrib.auth import get_user_model
U = get_user_model()

# Grant is_staff + is_superuser to all ADMIN role users
admins = U.objects.filter(role='ADMIN')
for u in admins:
    u.is_staff = True
    u.is_superuser = True
    u.save()
    print(f"  Fixed: {u.username} → is_staff=True, is_superuser=True")

print("Done.")
