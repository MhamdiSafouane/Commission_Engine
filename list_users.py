import os, django
os.environ['DJANGO_SETTINGS_MODULE'] = 'commission_engine.settings'
django.setup()
from django.contrib.auth import get_user_model
User = get_user_model()
for u in User.objects.all().order_by('role'):
    print(f'{u.username} | {u.role} | zone: {u.zone}')
