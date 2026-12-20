"""Seed a safe, idempotent hackathon demo tenant for Gupta General Stores.

This command only creates or supplements the dedicated demo account. It never
touches any other owner and refuses to run if the requested phone number is
already assigned to a different shop.

Run from ``backend_app``:
    venv\Scripts\python.exe scripts\seed_gupta_general_stores_demo.py

For the demo login, use 8446117272 and OTP 112233 within 24 hours of seeding.
The OTP is created only for this locally controlled hackathon demo account.
"""

from __future__ import annotations

import asyncio
import random
from datetime import UTC, datetime, timedelta
from decimal import Decimal, ROUND_HALF_UP

from argon2 import PasswordHasher
from sqlalchemy import select

from app.config.settings import get_settings
from app.db.models import (
    Bill,
    Customer,
    CustomerLedgerEntry,
    GstConfiguration,
    GstInvoice,
    Item,
    OTP,
    SaleItem,
    User,
    VerifiedCustomer,
)
from app.db.session import get_session_factory
from app.gst.validation import gstin_checksum


PHONE = "+918446117272"
SHOP_NAME = "Gupta General Stores"
OWNER_NAME = "Ramesh Gupta"
SHOP_CATEGORY = "Kirana"
DEMO_OTP = "112233"
DEMO_GSTIN_PREFIX = "27ABCDE1234F1Z"


CATALOG: list[dict[str, object]] = [
    {"id": "atta-aashirvaad", "names": ["Atta", "Aashirvaad Atta", "aata", "आटा"], "price": "58", "unit": "kg", "category": "Flour & Grains", "gst": 0, "hsn": "1101"},
    {"id": "rice-basmati", "names": ["Chawal", "Basmati Chawal", "Basmati Rice", "rice", "चावल"], "price": "92", "unit": "kg", "category": "Flour & Grains", "gst": 0, "hsn": "1006"},
    {"id": "sugar", "names": ["Chini", "Sugar", "shakkar", "चीनी", "शक्कर"], "price": "48", "unit": "kg", "category": "Daily Essentials", "gst": 0, "hsn": "1701"},
    {"id": "moong-dal", "names": ["Moong Dal", "mung dal", "moong", "मूंग दाल"], "price": "142", "unit": "kg", "category": "Pulses", "gst": 5, "hsn": "0713"},
    {"id": "toor-dal", "names": ["Toor Dal", "arhar dal", "tuvar dal", "तुअर दाल"], "price": "168", "unit": "kg", "category": "Pulses", "gst": 5, "hsn": "0713"},
    {"id": "milk", "names": ["Doodh", "Amul Milk", "milk", "दूध"], "price": "64", "unit": "litre", "category": "Dairy", "gst": 0, "hsn": "0401"},
    {"id": "sunflower-oil", "names": ["Tel", "Sunflower Oil", "oil", "तेल"], "price": "148", "unit": "litre", "category": "Edible Oil", "gst": 5, "hsn": "1512"},
    {"id": "tea", "names": ["Chai Patti", "Tata Tea Gold", "tea", "चाय"], "price": "540", "unit": "kg", "category": "Beverages", "gst": 5, "hsn": "0902"},
    {"id": "salt", "names": ["Namak", "Tata Salt", "salt", "नमक"], "price": "24", "unit": "kg", "category": "Daily Essentials", "gst": 0, "hsn": "2501"},
    {"id": "poha", "names": ["Poha", "pohe", "पोहा"], "price": "72", "unit": "kg", "category": "Breakfast", "gst": 5, "hsn": "1904"},
    {"id": "besan", "names": ["Besan", "gram flour", "बेसन"], "price": "96", "unit": "kg", "category": "Flour & Grains", "gst": 5, "hsn": "1106"},
    {"id": "maggi", "names": ["Maggi Noodles", "maggi", "noodles"], "price": "14", "unit": "packet", "category": "Snacks", "gst": 12, "hsn": "1902"},
    {"id": "parle-g", "names": ["Parle-G Biscuits", "parle g", "biscuits"], "price": "10", "unit": "packet", "category": "Snacks", "gst": 18, "hsn": "1905"},
    {"id": "surf-excel", "names": ["Surf Excel", "detergent", "surf"], "price": "118", "unit": "kg", "category": "Home Care", "gst": 18, "hsn": "3402"},
    {"id": "lifebuoy", "names": ["Lifebuoy Soap", "soap", "sabun"], "price": "32", "unit": "piece", "category": "Personal Care", "gst": 18, "hsn": "3401"},
    {"id": "turmeric", "names": ["Haldi", "Turmeric Powder", "हल्दी"], "price": "280", "unit": "kg", "category": "Spices", "gst": 5, "hsn": "0910"},
]

CUSTOMERS = [
    ("Sunita Verma", "+919822001101"),
    ("Amit Kulkarni", "+919822001102"),
    ("Pooja Sharma", "+919822001103"),
    ("Vikram Patel", "+919822001104"),
    ("Neha Joshi", "+919822001105"),
    ("Sanjay Rao", "+919822001106"),
]


def money(value: Decimal) -> Decimal:
    return value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


async def seed() -> None:
    settings = get_settings()
    if settings.async_database_url is None:
        raise RuntimeError("DATABASE_URL is not configured; no data was changed.")
    factory = get_session_factory()
    if factory is None:
        raise RuntimeError("Database session factory is unavailable; no data was changed.")

    async with factory() as session:
        user = await session.scalar(select(User).where(User.phone_number == PHONE))
        if user is not None and user.shop_name != SHOP_NAME:
            raise RuntimeError(
                f"{PHONE} already belongs to a different shop; refusing to overwrite it."
            )
        if user is None:
            user = User(
                phone_number=PHONE,
                shop_name=SHOP_NAME,
                owner_name=OWNER_NAME,
                address="Shanti Nagar, Nagpur, Maharashtra - 440009",
                phone2="",
                shop_category=SHOP_CATEGORY,
                is_active=True,
                role="owner",
            )
            session.add(user)
            await session.flush()

        item_by_id = {
            item.master_id: item
            for item in (
                await session.scalars(
                    select(Item).where(
                        Item.owner_id == user.id,
                        Item.shop_category == SHOP_CATEGORY,
                    )
                )
            ).all()
        }
        for source in CATALOG:
            item = item_by_id.get(str(source["id"]))
            if item is None:
                session.add(
                    Item(
                        master_id=str(source["id"]),
                        owner_id=user.id,
                        shop_category=SHOP_CATEGORY,
                        names=list(source["names"]),
                        category=str(source["category"]),
                        price=Decimal(str(source["price"])),
                        unit=str(source["unit"]),
                        gst_rate_bps=int(source["gst"]) * 100,
                        hsn_code=str(source["hsn"]),
                        tax_category="Goods",
                    )
                )
            else:
                # This account is dedicated to the hackathon demo. Keep its
                # spoken Latin Hindi names, aliases, prices, and GST details
                # aligned on every safe re-run.
                item.names = list(source["names"])
                item.category = str(source["category"])
                item.price = Decimal(str(source["price"]))
                item.unit = str(source["unit"])
                item.gst_rate_bps = int(source["gst"]) * 100
                item.hsn_code = str(source["hsn"])
                item.tax_category = "Goods"
        await session.flush()

        verified_by_name = {
            customer.name: customer
            for customer in (
                await session.scalars(
                    select(VerifiedCustomer).where(
                        VerifiedCustomer.owner_id == user.id,
                        VerifiedCustomer.shop_category == SHOP_CATEGORY,
                    )
                )
            ).all()
        }
        for name, phone in CUSTOMERS:
            if name not in verified_by_name:
                customer = VerifiedCustomer(
                    owner_id=user.id,
                    shop_category=SHOP_CATEGORY,
                    name=name,
                    phone_number=phone,
                    total_bills=0,
                    total_spent=Decimal("0"),
                    ledger_balance=Decimal("0"),
                )
                session.add(customer)
                verified_by_name[name] = customer
        await session.flush()

        configuration = await session.scalar(
            select(GstConfiguration).where(GstConfiguration.owner_id == user.id)
        )
        if configuration is None:
            gstin = f"{DEMO_GSTIN_PREFIX}{gstin_checksum(DEMO_GSTIN_PREFIX)}"
            configuration = GstConfiguration(
                owner_id=user.id,
                is_enabled=True,
                business_name=SHOP_NAME,
                legal_name="Gupta General Stores (Hackathon Demo)",
                gstin=gstin,
                address_line="Shanti Nagar",
                city="Nagpur",
                state="Maharashtra",
                state_code="27",
                country="India",
                pincode="440009",
                contact_number=PHONE,
                email="ramesh.gupta@example.test",
                registration_type="regular",
                invoice_prefix="GGS",
                invoice_terms="Demo GST configuration — verify statutory details before production use.",
                allowed_gst_rates_bps=[0, 500, 1200, 1800, 2800],
                bank_name="Demo Bank",
                account_name=SHOP_NAME,
                account_number="000000000000",
                ifsc="DEMO0000001",
            )
            session.add(configuration)
            await session.flush()

        existing_bills = await session.scalar(
            select(Bill.id).where(
                Bill.owner_id == user.id,
                Bill.shop_category == SHOP_CATEGORY,
            ).limit(1)
        )
        if existing_bills is None:
            await _seed_sales_history(session, user.id, verified_by_name)

        existing_invoice = await session.scalar(
            select(GstInvoice.id).where(GstInvoice.owner_id == user.id).limit(1)
        )
        if existing_invoice is None:
            _seed_gst_invoice(session, user.id, configuration.id)

        open_otps = (
            await session.scalars(
                select(OTP).where(OTP.phone_number == PHONE, OTP.is_used.is_(False))
            )
        ).all()
        for otp in open_otps:
            otp.is_used = True
        now = datetime.now(UTC)
        session.add(
            OTP(
                phone_number=PHONE,
                code_hash=PasswordHasher().hash(DEMO_OTP),
                expires_at=now + timedelta(hours=24),
                is_used=False,
                failed_attempts=0,
            )
        )
        await session.commit()
        print(f"Demo ready: {SHOP_NAME} / {PHONE}")
        print(f"Login OTP: {DEMO_OTP} (valid for 24 hours from this seed run)")


async def _seed_sales_history(
    session: object,
    owner_id: int,
    verified_by_name: dict[str, VerifiedCustomer],
) -> None:
    rng = random.Random(8446117272)
    catalog = {str(row["id"]): row for row in CATALOG}
    catalog_rows = list(catalog.values())
    now = datetime.now(UTC)
    customer_totals: dict[str, tuple[int, Decimal, datetime]] = {}
    ledger_balances: dict[str, Decimal] = {name: Decimal("0") for name in verified_by_name}

    for index in range(42):
        # Create oldest-to-newest records so each ledger balance reflects the
        # amount outstanding at the time of that particular transaction.
        timestamp = now - timedelta(days=41 - index, hours=(index * 3) % 11)
        customer_name, customer_phone = CUSTOMERS[index % len(CUSTOMERS)]
        lines: list[dict[str, object]] = []
        selections = rng.sample(catalog_rows, k=2 + index % 3)
        total = Decimal("0")
        for source in selections:
            quantity = Decimal(str(rng.choice([1, 1, 1, 2, "0.5"])))
            price = Decimal(str(source["price"]))
            line_total = money(quantity * price)
            total += line_total
            lines.append(
                {
                    "name": list(source["names"])[0],
                    "quantity": str(quantity),
                    "unit": str(source["unit"]),
                    "price": str(price),
                    "total": str(line_total),
                    "_billing_source": "frequent" if index % 3 else "voice",
                }
            )
        total = money(total)
        is_udhaar = index % 7 == 0
        payment_method = "udhaar" if is_udhaar else ("upi" if index % 3 else "cash")
        verified = verified_by_name[customer_name]
        bill = Bill(
            owner_id=owner_id,
            shop_category=SHOP_CATEGORY,
            total_amount=total,
            total_items=len(lines),
            items=lines,
            customer_phone=customer_phone,
            customer_name=customer_name,
            verified_customer_id=verified.id,
            payment_method=payment_method,
            bill_type="virtual" if index % 5 == 0 else "printed",
            bill_date=timestamp,
        )
        session.add(bill)
        await session.flush()
        for line in lines:
            source = next(row for row in catalog_rows if list(row["names"])[0] == line["name"])
            session.add(
                SaleItem(
                    owner_id=owner_id,
                    bill_id=bill.id,
                    shop_category=SHOP_CATEGORY,
                    item_name=str(line["name"]),
                    item_category=str(source["category"]),
                    quantity=Decimal(str(line["quantity"])),
                    unit=str(line["unit"]),
                    price_per_unit=Decimal(str(line["price"])),
                    total_price=Decimal(str(line["total"])),
                    sale_date=timestamp,
                    hour_of_day=(10 + index * 3) % 12 + 8,
                )
            )
        count, spent, previous_purchase = customer_totals.get(
            customer_name, (0, Decimal("0"), timestamp)
        )
        customer_totals[customer_name] = (
            count + 1,
            spent + total,
            max(timestamp, previous_purchase),
        )
        if is_udhaar:
            ledger_balances[customer_name] += total
            session.add(
                CustomerLedgerEntry(
                    owner_id=owner_id,
                    shop_category=SHOP_CATEGORY,
                    verified_customer_id=verified.id,
                    bill_id=bill.id,
                    entry_type="udhaar",
                    amount=total,
                    balance_after=ledger_balances[customer_name],
                    source="demo_seed",
                    note="Demo udhaar sale",
                    occurred_at=timestamp,
                )
            )

    for name, phone in CUSTOMERS:
        count, spent, last_purchase = customer_totals[name]
        verified = verified_by_name[name]
        verified.total_bills = count
        verified.total_spent = money(spent)
        verified.ledger_balance = money(ledger_balances[name])
        verified.last_purchase_date = last_purchase
        session.add(
            Customer(
                owner_id=owner_id,
                shop_category=SHOP_CATEGORY,
                phone_number=phone,
                name=name,
                total_bills=count,
                total_spent=money(spent),
                last_purchase_date=last_purchase,
            )
        )


def _seed_gst_invoice(session: object, owner_id: int, configuration_id: int) -> None:
    taxable = 1200_00
    cgst = 30_00
    sgst = 30_00
    grand_total = taxable + cgst + sgst
    issued_at = datetime.now(UTC) - timedelta(days=2)
    invoice = {
        "is_gst_invoice": True,
        "status": "finalized",
        "invoice_number": "GGS-2026-00001",
        "seller": {"business_name": SHOP_NAME, "city": "Nagpur", "state": "Maharashtra"},
        "customer": {"name": "Sunita Verma", "city": "Nagpur", "state_code": "27"},
        "items": [
            {"name": "Moong Dal", "quantity": "5", "unit": "kg", "rate": "120", "gst_rate": "5"},
            {"name": "Sunflower Oil", "quantity": "4", "unit": "litre", "rate": "150", "gst_rate": "5"},
        ],
        "totals": {
            "taxable_value_paise": taxable,
            "cgst_amount_paise": cgst,
            "sgst_amount_paise": sgst,
            "igst_amount_paise": 0,
            "total_tax_paise": cgst + sgst,
            "grand_total_paise": grand_total,
        },
    }
    session.add(
        GstInvoice(
            owner_id=owner_id,
            configuration_id=configuration_id,
            invoice_number="GGS-2026-00001",
            financial_year="25-26",
            reference_number="DEMO-GST-001",
            status="finalized",
            issued_at=issued_at,
            invoice=invoice,
            taxable_value_paise=taxable,
            cgst_amount_paise=cgst,
            sgst_amount_paise=sgst,
            igst_amount_paise=0,
            total_tax_paise=cgst + sgst,
            grand_total_paise=grand_total,
        )
    )


if __name__ == "__main__":
    asyncio.run(seed())
