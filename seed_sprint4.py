"""
Sprint 4 Seeder — Contracts & Activations
==========================================
Seeds 10+ Contracts and Activations per Reseller, dated in the previous month
so the calculate_commissions job has real data to process.

Run:
    python seed_sprint4.py
"""

import os
import sys
import django
from datetime import date, timedelta
import calendar
import random

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'commission_engine.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model
from commissions.models import Contract, Activation, CommissionRule, Zone

User = get_user_model()


def previous_month_dates():
    """Return (first_day, last_day) of previous calendar month."""
    today = date.today()
    first_this = today.replace(day=1)
    last_prev = first_this - timedelta(days=1)
    first_prev = last_prev.replace(day=1)
    return first_prev, last_prev


def random_date_in_month(first_day, last_day):
    delta = (last_day - first_day).days
    return first_day + timedelta(days=random.randint(0, delta))


def seed():
    first_day, last_day = previous_month_dates()
    month_label = first_day.strftime('%B %Y')
    print(f"Seeding Contracts & Activations for: {month_label}")

    resellers = User.objects.filter(role='RESELLER', is_active=True)
    if not resellers.exists():
        print("ERROR: No active Resellers found. Run sprint1/sprint3 seeders first.")
        return

    total_contracts = 0
    total_activations = 0

    for reseller in resellers:
        print(f"\n  Reseller: {reseller.username}")

        # Create 10–15 contracts
        num_contracts = random.randint(10, 15)
        created_contracts = []
        for i in range(1, num_contracts + 1):
            c_date = random_date_in_month(first_day, last_day)
            contract = Contract.objects.create(
                legal_number=f"CTR-{reseller.pk:03d}-{first_day.strftime('%Y%m')}-{i:03d}",
                customer_name=f"Customer {reseller.username.upper()} #{i}",
                start_date=c_date,
                end_date=c_date + timedelta(days=365),
                status='ACTIVE',
                total_amount=round(random.uniform(500, 5000), 2),
                reseller=reseller,
            )
            # Backdate created_at to be within the previous month
            Contract.objects.filter(pk=contract.pk).update(
                created_at=f"{c_date} 10:00:00"
            )
            created_contracts.append(contract)
            total_contracts += 1

        print(f"    Created {len(created_contracts)} contracts")

        # Activate 60–90% of contracts
        num_to_activate = random.randint(
            int(len(created_contracts) * 0.6),
            len(created_contracts)
        )
        contracts_to_activate = random.sample(created_contracts, num_to_activate)

        for j, contract in enumerate(contracts_to_activate, start=1):
            act_date = random_date_in_month(first_day, last_day)
            activation = Activation.objects.create(
                reference=f"ACT-{reseller.pk:03d}-{first_day.strftime('%Y%m')}-{j:03d}",
                activation_date=act_date,
                effective_date=act_date + timedelta(days=1),
                end_date=act_date + timedelta(days=365),
                status='ACTIVE',
                amount_base=round(random.uniform(50, 500), 2),
                contract=contract,
            )
            Activation.objects.filter(pk=activation.pk).update(
                created_at=f"{act_date} 11:00:00"
            )
            total_activations += 1

        print(f"    Created {num_to_activate} activations")

    # Make sure there are CommissionRules with a zone for testing
    zones = Zone.objects.all()
    if zones.exists():
        zone = zones.first()
        rule_count = CommissionRule.objects.filter(zone=zone).count()
        if rule_count == 0:
            print(f"\n  Adding sample CommissionRules for zone '{zone.name}'...")
            CommissionRule.objects.create(
                tier_name='Contract Flat Fee',
                entity_type='Contract',
                calculation_type='FIXED_AMOUNT',
                value=50,
                zone=zone,
                is_active=True,
            )
            CommissionRule.objects.create(
                tier_name='Activation Ratio',
                entity_type='Activation',
                calculation_type='RATIO',
                value=70,   # earn if 70% activation ratio
                min_value=5,  # and at least 5 activations
                zone=zone,
                is_active=True,
            )
            print("    Created 2 sample rules.")

    print(f"\n=== Seeding complete ===")
    print(f"  Contracts  : {total_contracts}")
    print(f"  Activations: {total_activations}")
    print(f"\nNow run:")
    print(f"  python manage.py calculate_commissions --month {first_day.strftime('%Y-%m')} --force")


if __name__ == '__main__':
    seed()
