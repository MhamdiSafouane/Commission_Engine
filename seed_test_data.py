"""Seed test data for commission calculation testing."""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'commission_engine.settings')
django.setup()

from django.contrib.auth import get_user_model
from commissions.models import Invoice, Contract, Activation
from datetime import date

User = get_user_model()
reseller = User.objects.get(username='res_ahmed')
print(f'Found reseller: {reseller}')

# Create 5 invoices for April 2026
for i in range(5):
    Invoice.objects.get_or_create(
        legal_number=f'INV-2026-04-{i+1:03d}',
        defaults=dict(
            start_date=date(2026, 4, 1),
            end_date=date(2026, 4, 30),
            issue_date=date(2026, 4, 15),
            invoice_date=date(2026, 4, 15),
            amount=100 + i * 50,
            reseller=reseller,
        )
    )
print('Created 5 invoices')

# Create 3 contracts
for i in range(3):
    Contract.objects.get_or_create(
        legal_number=f'CTR-2026-04-{i+1:03d}',
        defaults=dict(
            customer_name=f'Customer {i+1}',
            start_date=date(2026, 4, 10),
            total_amount=500 + i * 100,
            reseller=reseller,
        )
    )
print('Created 3 contracts')

# Create activations linked to contracts
contracts = Contract.objects.filter(reseller=reseller)
for c in contracts:
    Activation.objects.get_or_create(
        reference=f'ACT-{c.legal_number}',
        defaults=dict(
            activation_date=date(2026, 4, 20),
            effective_date=date(2026, 4, 21),
            amount_base=200,
            contract=c,
        )
    )
print(f'Created {contracts.count()} activations')
print('DONE - Test data ready!')
