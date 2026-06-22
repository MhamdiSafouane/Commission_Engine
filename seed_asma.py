"""Seed test data for res_asma — invoices, contracts, activations for April 2026."""
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'commission_engine.settings')
django.setup()

from django.contrib.auth import get_user_model
from commissions.models import Invoice, Contract, Activation
from datetime import date

User = get_user_model()
reseller = User.objects.get(username='res_asma')
print(f'Found reseller: {reseller}')

# Create 7 invoices for April 2026
for i in range(7):
    Invoice.objects.get_or_create(
        legal_number=f'INV-ASMA-2026-04-{i+1:03d}',
        defaults=dict(
            start_date=date(2026, 4, 1),
            end_date=date(2026, 4, 30),
            issue_date=date(2026, 4, 10 + i),
            invoice_date=date(2026, 4, 10 + i),
            amount=120 + i * 40,
            reseller=reseller,
        )
    )
print('Created 7 invoices for res_asma')

# Create 4 contracts
for i in range(4):
    Contract.objects.get_or_create(
        legal_number=f'CTR-ASMA-2026-04-{i+1:03d}',
        defaults=dict(
            customer_name=f'Client Asma {i+1}',
            start_date=date(2026, 4, 5 + i * 3),
            total_amount=400 + i * 150,
            reseller=reseller,
        )
    )
print('Created 4 contracts for res_asma')

# Create 5 activations linked to contracts
contracts = Contract.objects.filter(reseller=reseller)
for idx, c in enumerate(contracts):
    Activation.objects.get_or_create(
        reference=f'ACT-ASMA-{c.legal_number}',
        defaults=dict(
            activation_date=date(2026, 4, 15 + idx),
            effective_date=date(2026, 4, 16 + idx),
            amount_base=180 + idx * 30,
            contract=c,
        )
    )
    # Add a second activation for the first 2 contracts
    if idx < 2:
        Activation.objects.get_or_create(
            reference=f'ACT-ASMA-{c.legal_number}-B',
            defaults=dict(
                activation_date=date(2026, 4, 20 + idx),
                effective_date=date(2026, 4, 21 + idx),
                amount_base=150 + idx * 25,
                contract=c,
            )
        )

total_act = Activation.objects.filter(contract__reseller=reseller).count()
print(f'Created {total_act} activations for res_asma')
print('DONE - res_asma test data ready!')
