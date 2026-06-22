import os
import django
import random
from datetime import datetime, timedelta, date

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'commission_engine.settings')
django.setup()

from users.models import CustomUser
from commissions.models import Contract, Activation, Invoice
from decimal import Decimal

def get_random_date(year, month):
    start_date = date(year, month, 1)
    if month == 12:
        end_date = date(year + 1, 1, 1) - timedelta(days=1)
    else:
        end_date = date(year, month + 1, 1) - timedelta(days=1)
    
    random_days = random.randint(0, (end_date - start_date).days)
    return start_date + timedelta(days=random_days)

def run():
    resellers = list(CustomUser.objects.filter(role='RESELLER'))
    if not resellers:
        print("No resellers found. Creating a default reseller...")
        reseller = CustomUser.objects.create_user(username='historictest', password='password123', role='RESELLER', is_active=True)
        resellers.append(reseller)

    print("Generating data for the last 3 months (March, April, May 2026)...")

    # We will generate data for March (3), April (4), and May (5)
    months = [(2026, 3), (2026, 4), (2026, 5)]

    for year, month in months:
        for reseller in resellers:
            # Create 2-4 contracts per reseller per month
            for _ in range(random.randint(2, 4)):
                start_date = get_random_date(year, month)
                c = Contract.objects.create(
                    legal_number=f"CTR-{year}-{month:02d}-{random.randint(10000, 99999)}",
                    reseller=reseller,
                    customer_name=f"Historic Customer {random.randint(100, 999)}",
                    total_amount=Decimal(random.randint(500, 5000)),
                    start_date=start_date,
                    end_date=start_date + timedelta(days=365),
                    status='ACTIVE'
                )
                
                # Create 1-2 activations for this contract in the same month
                for _ in range(random.randint(1, 2)):
                    Activation.objects.create(
                        reference=f"ACT-{year}-{month:02d}-{random.randint(10000, 99999)}",
                        contract=c,
                        activation_date=get_random_date(year, month),
                        effective_date=get_random_date(year, month),
                        amount_base=c.total_amount * Decimal(random.uniform(0.1, 0.5)),
                        status='ACTIVE'
                    )

            # Create 3-6 invoices per reseller per month
            for _ in range(random.randint(3, 6)):
                amount = Decimal(random.randint(100, 3000))
                Invoice.objects.create(
                    legal_number=f"INV-{year}-{month:02d}-{random.randint(10000, 99999)}",
                    reseller=reseller,
                    start_date=get_random_date(year, month),
                    end_date=get_random_date(year, month) + timedelta(days=30),
                    issue_date=get_random_date(year, month),
                    invoice_date=get_random_date(year, month),
                    amount=amount,
                    amount_supported=amount * Decimal(random.uniform(0.5, 1.0)),
                    status='VALIDATED'
                )

    print(f"Generated Contracts, Activations, and Invoices for March, April, and May 2026.")
    
    print("Now triggering the calculation engine...")
    from django.core.management import call_command
    call_command('calculate_commissions')

if __name__ == '__main__':
    run()
