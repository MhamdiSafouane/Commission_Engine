#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
seed_sprint3.py -- Sprint 3 seeder for Commission Engine.

Run from the project root:
    python seed_sprint3.py

Creates realistic fake data for Zones, ZoneManagers, Resellers,
Invoices, Commissions, and CommissionDetails.
Prints a credentials table at the end.
"""

import os
import sys
import django

# Fix Windows console encoding
if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8')
from decimal import Decimal
from datetime import date, timedelta
import random

# ── Django setup ─────────────────────────────────────────────────────────────
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "commission_engine.settings")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from users.models import CustomUser
from commissions.models import Zone, Invoice, Commission, CommissionDetail, CommissionRule

# ── Helpers ───────────────────────────────────────────────────────────────────

def d(delta_days):
    return date.today() - timedelta(days=delta_days)


def rand_amount(lo, hi):
    return Decimal(str(round(random.uniform(lo, hi), 2)))


created_users = []  # list of (username, role, zone, password)

def make_user(username, first, last, email, role, password, zone=None):
    if CustomUser.objects.filter(username=username).exists():
        print(f"  [SKIP] User '{username}' already exists.")
        return CustomUser.objects.get(username=username)
    u = CustomUser.objects.create_user(
        username=username,
        email=email,
        password=password,
        first_name=first,
        last_name=last,
        role=role,
        zone=zone,
    )
    created_users.append((username, role, zone.name if zone else '—', password))
    return u


# ── 1. Zones ─────────────────────────────────────────────────────────────────
print("\n[1/6] Creating zones…")
zone_data = [
    ("Zone Nord",     "Tunis"),
    ("Zone Sahel",    "Sousse"),
    ("Zone Sud",      "Sfax"),
    ("Zone Ouest",    "Kairouan"),
    ("Zone Cap Bon",  "Nabeul"),
    ("Zone Sahara",   "Tataouine"),
    ("Zone Centre",   "Sidi Bouzid"),
]
zones = []
for name, region in zone_data:
    z, cr = Zone.objects.get_or_create(name=name, defaults={"region": region})
    zones.append(z)
    print(f"  {'[NEW]' if cr else '[EXISTS]'} {z}")

print(f"  >> {len(zones)} zones ready.")


# ── 2. Seed base roles (admin, business, viewer) ─────────────────────────────
print("\n[2/6] Creating base role users…")
admin = make_user("admin_s3",    "Samira",   "Admin",    "admin_s3@topnet.tn",     "ADMIN",         "Admin@Sprint3!")
bus   = make_user("business_01", "Houssem",  "Bourguiba","business01@topnet.tn",  "BUSINESS_USER", "Bus@Sprint3!")
bus2  = make_user("business_02", "Nadia",    "Ferchichi","business02@topnet.tn",  "BUSINESS_USER", "Bus2@Sprint3!")
viewer= make_user("viewer_01",   "Leila",    "Trabelsi", "viewer01@topnet.tn",    "VIEWER",        "View@Sprint3!")
viewer2=make_user("viewer_02",   "Amine",    "Saidi",    "viewer02@topnet.tn",    "VIEWER",        "View2@Sprint3!")


# ── 3. Zone Managers (one per zone) ──────────────────────────────────────────
print("\n[3/6] Creating zone managers…")
zm_data = [
    ("zm_nord",    "Karim",    "Mansouri",  "zm_nord@topnet.tn",    zones[0]),
    ("zm_sahel",   "Yasmine",  "Gharbi",    "zm_sahel@topnet.tn",   zones[1]),
    ("zm_sud",     "Bilel",    "Jemli",     "zm_sud@topnet.tn",     zones[2]),
    ("zm_ouest",   "Fatma",    "Chaari",    "zm_ouest@topnet.tn",   zones[3]),
    ("zm_capbon",  "Sonia",    "Hammami",   "zm_capbon@topnet.tn",  zones[4]),
    ("zm_sahara",  "Youssef",  "Haddad",    "zm_sahara@topnet.tn",  zones[5]),
    ("zm_centre",  "Rim",      "Khelifi",   "zm_centre@topnet.tn",  zones[6]),
]
zone_managers = []
pwd = "ZM@Sprint3!"
for un, fn, ln, em, z in zm_data:
    u = make_user(un, fn, ln, em, "ZONE_MANAGER", pwd, zone=z)
    zone_managers.append(u)


# ── 4. Resellers (≥10, distributed across zones) ─────────────────────────────
print("\n[4/6] Creating resellers…")
reseller_data = [
    ("res_ahmed",   "Ahmed",   "Ben Ali",   "res.ahmed@example.com",   zones[0]),
    ("res_sarra",   "Sarra",   "Karray",    "res.sarra@example.com",   zones[0]),
    ("res_foulen",  "Mohamed", "Foulen",    "res.foulen@example.com",  zones[1]),
    ("res_bechir",  "Bechir",  "Hamdi",     "res.bechir@example.com",  zones[1]),
    ("res_asma",    "Asma",    "Toumi",     "res.asma@example.com",    zones[2]),
    ("res_nabil",   "Nabil",   "Cherif",    "res.nabil@example.com",   zones[2]),
    ("res_imen",    "Imen",    "Jebali",    "res.imen@example.com",    zones[3]),
    ("res_khaled",  "Khaled",  "Amor",      "res.khaled@example.com",  zones[4]),
    ("res_rania",   "Rania",   "Marzouki",  "res.rania@example.com",   zones[5]),
    ("res_tarek",   "Tarek",   "Aouini",    "res.tarek@example.com",   zones[6]),
    ("res_dorra",   "Dorra",   "Sfaxi",     "res.dorra@example.com",   zones[2]),
    ("res_wael",    "Wael",    "Slimani",   "res.wael@example.com",    zones[0]),
]
resellers = []
pwd_r = "Res@Sprint3!"
for un, fn, ln, em, z in reseller_data:
    u = make_user(un, fn, ln, em, "RESELLER", pwd_r, zone=z)
    resellers.append(u)

print(f"  >> {len(resellers)} resellers ready.")


# ── 5. Invoices (≥10, linked to resellers) ───────────────────────────────────
print("\n[5/6] Creating invoices…")
invoice_statuses = ['PENDING', 'VALIDATED', 'VALIDATED', 'CANCELLED', 'VALIDATED']
inv_rows = [
    ("INV-2025-001", resellers[0],  d(90),  d(60),  d(91), d(88),  rand_amount(800, 3000),  "VALIDATED"),
    ("INV-2025-002", resellers[1],  d(85),  d(55),  d(86), d(83),  rand_amount(500, 2500),  "VALIDATED"),
    ("INV-2025-003", resellers[2],  d(80),  d(50),  d(81), d(79),  rand_amount(1200, 4000), "VALIDATED"),
    ("INV-2025-004", resellers[3],  d(75),  d(45),  d(76), d(74),  rand_amount(300, 1500),  "PENDING"),
    ("INV-2025-005", resellers[4],  d(70),  d(40),  d(71), d(69),  rand_amount(600, 2000),  "VALIDATED"),
    ("INV-2025-006", resellers[5],  d(65),  d(35),  d(66), d(64),  rand_amount(900, 3500),  "VALIDATED"),
    ("INV-2025-007", resellers[6],  d(60),  d(30),  d(61), d(59),  rand_amount(400, 1800),  "PENDING"),
    ("INV-2025-008", resellers[7],  d(55),  d(25),  d(56), d(54),  rand_amount(1000, 5000), "CANCELLED"),
    ("INV-2025-009", resellers[8],  d(50),  d(20),  d(51), d(49),  rand_amount(700, 2800),  "VALIDATED"),
    ("INV-2025-010", resellers[9],  d(45),  d(15),  d(46), d(44),  rand_amount(500, 2000),  "VALIDATED"),
    ("INV-2025-011", resellers[10], d(40),  d(10),  d(41), d(39),  rand_amount(300, 1200),  "PENDING"),
    ("INV-2025-012", resellers[11], d(35),  d(5),   d(36), d(34),  rand_amount(800, 3000),  "VALIDATED"),
]
invoices = []
for legal, reseller, sd, ed, isd, invd, amt, status in inv_rows:
    inv, created = Invoice.objects.get_or_create(
        legal_number=legal,
        defaults=dict(
            reseller=reseller,
            start_date=sd,
            end_date=ed,
            issue_date=isd,
            invoice_date=invd,
            invoice_amount=amt,
            status=status,
        )
    )
    invoices.append(inv)
    print(f"  {'[NEW]' if created else '[EXISTS]'} Invoice {legal} – {reseller.username} – {amt} TND")

print(f"  >> {len(invoices)} invoices ready.")


# ── 6. Commissions + CommissionDetails ───────────────────────────────────────
print("\n[6/6] Creating commissions & details…")

# Use first available CommissionRule or create a fallback
rule = CommissionRule.objects.filter(is_active=True).first()
if not rule:
    rule = CommissionRule.objects.create(
        tier_name="Default Sprint3 Rule",
        entity_type="Invoice",
        calculation_type="Percentage",
        value=Decimal("5.00"),
        min_value=Decimal("0.00"),
    )
    print(f"  [NEW] Created fallback CommissionRule: {rule}")

comm_rows = [
    (resellers[0],  "Commission Q1 – Ahmed",   Decimal("150.00"), "APPROVED", invoices[0]),
    (resellers[1],  "Commission Q1 – Sarra",   Decimal("112.50"), "APPROVED", invoices[1]),
    (resellers[2],  "Commission Q1 – Foulen",  Decimal("200.00"), "PAID",     invoices[2]),
    (resellers[3],  "Commission Q1 – Bechir",  Decimal("67.50"),  "PENDING",  invoices[3]),
    (resellers[4],  "Commission Q1 – Asma",    Decimal("130.00"), "APPROVED", invoices[4]),
    (resellers[5],  "Commission Q1 – Nabil",   Decimal("175.00"), "PAID",     invoices[5]),
    (resellers[6],  "Commission Q1 – Imen",    Decimal("90.00"),  "PENDING",  invoices[6]),
    (resellers[7],  "Commission Q1 – Khaled",  Decimal("250.00"), "REJECTED", invoices[7]),
    (resellers[8],  "Commission Q1 – Rania",   Decimal("140.00"), "APPROVED", invoices[8]),
    (resellers[9],  "Commission Q1 – Tarek",   Decimal("100.00"), "PAID",     invoices[9]),
    (resellers[10], "Commission Q1 – Dorra",   Decimal("60.00"),  "PENDING",  invoices[10]),
    (resellers[11], "Commission Q1 – Wael",    Decimal("150.00"), "APPROVED", invoices[11]),
]

commissions = []
for reseller, label, total, status, inv in comm_rows:
    com, created = Commission.objects.get_or_create(
        label=label,
        defaults=dict(
            reseller=reseller,
            total_amount=total,
            status=status,
            rule=rule,
        )
    )
    commissions.append(com)

    # Create one CommissionDetail per commission
    det, _ = CommissionDetail.objects.get_or_create(
        commission=com,
        invoice=inv,
        defaults=dict(
            amount=total,
            date=inv.invoice_date,
            status='APPROVED' if status in ('APPROVED', 'PAID') else 'PENDING',
        )
    )
    print(f"  {'[NEW]' if created else '[EXISTS]'} {label} – {total} TND ({status})")

print(f"\n  >> {len(commissions)} commissions + {len(commissions)} details ready.")


# ── Print credentials table ───────────────────────────────────────────────────
print("\n" + "═" * 78)
print("  SEEDER COMPLETE — TEST CREDENTIALS")
print("═" * 78)
print(f"  {'Username':<20} {'Role':<16} {'Zone':<18} {'Password'}")
print("  " + "─" * 74)
for username, role, zone, pwd in created_users:
    print(f"  {username:<20} {role:<16} {zone:<18} {pwd}")
print("═" * 78 + "\n")
