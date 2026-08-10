"""Seed script for ModernMobilz development/demo data.

Idempotent: safe to run multiple times (uses get-or-create by unique
name/SKU). Run against the configured DATABASE_URL:

    cd backend
    .venv\\Scripts\\python.exe -m app.db.seed

This is NOT fake/AI-generated product info — it is realistic,
hand-authored sample data for local development and demos only.
"""
from __future__ import annotations

from decimal import Decimal
from typing import Dict, List, Optional

from app.db.session import SessionLocal
from app.models.brand import Brand
from app.models.category import Category
from app.models.product import Product
from app.models.product_specification import ProductSpecification


def get_or_create_category(
    db, name: str, *, parent_name: Optional[str] = None, cache: Dict[str, Category]
) -> Category:
    existing = db.query(Category).filter(Category.name == name).first()
    if existing:
        cache[name] = existing
        return existing
    parent_id = cache[parent_name].id if parent_name else None
    category = Category(name=name, parent_category_id=parent_id, active=True)
    db.add(category)
    db.flush()
    cache[name] = category
    return category


def get_or_create_brand(db, name: str, *, description: str = "", cache: Dict[str, Brand]) -> Brand:
    existing = db.query(Brand).filter(Brand.name == name).first()
    if existing:
        cache[name] = existing
        return existing
    brand = Brand(name=name, description=description, active=True)
    db.add(brand)
    db.flush()
    cache[name] = brand
    return brand


def create_product_if_missing(
    db,
    *,
    sku: str,
    name: str,
    description: str,
    brand: Brand,
    category: Category,
    price: str,
    discount_price: Optional[str],
    stock_quantity: int,
    rating: str,
    review_count: int,
    specs: List[tuple],
) -> Optional[Product]:
    if db.query(Product).filter(Product.sku == sku).first():
        return None

    product = Product(
        sku=sku,
        name=name,
        description=description,
        brand_id=brand.id,
        category_id=category.id,
        price=Decimal(price),
        discount_price=Decimal(discount_price) if discount_price else None,
        currency="INR",
        stock_quantity=stock_quantity,
        rating=Decimal(rating),
        review_count=review_count,
        active=True,
    )
    for order, (group, key, value, unit) in enumerate(specs):
        product.specifications.append(
            ProductSpecification(
                spec_group=group, spec_key=key, spec_value=value, spec_unit=unit, display_order=order
            )
        )
    db.add(product)
    return product


def run_seed() -> None:
    db = SessionLocal()
    try:
        cat_cache: Dict[str, Category] = {}
        brand_cache: Dict[str, Brand] = {}

        # --- Categories (10, hierarchical) ---------------------------------
        get_or_create_category(db, "Mobiles", cache=cat_cache)
        get_or_create_category(db, "Tablets", cache=cat_cache)
        get_or_create_category(db, "Laptops", cache=cat_cache)
        get_or_create_category(db, "Smart Watches", cache=cat_cache)
        get_or_create_category(db, "Accessories", cache=cat_cache)
        db.flush()

        get_or_create_category(db, "Smartphones", parent_name="Mobiles", cache=cat_cache)
        get_or_create_category(db, "Gaming Phones", parent_name="Mobiles", cache=cat_cache)
        get_or_create_category(db, "Earphones", parent_name="Accessories", cache=cat_cache)
        get_or_create_category(db, "Chargers", parent_name="Accessories", cache=cat_cache)
        get_or_create_category(db, "Power Banks", parent_name="Accessories", cache=cat_cache)
        db.flush()

        # --- Brands (10) -----------------------------------------------------
        for bname, bdesc in [
            ("Apple", "Consumer electronics and premium smartphones"),
            ("Samsung", "South Korean electronics manufacturer"),
            ("OnePlus", "Flagship killer smartphones"),
            ("Google", "Pixel smartphones and Android hardware"),
            ("Xiaomi", "Value-for-money smartphones and accessories"),
            ("Motorola", "Legacy mobile phone manufacturer"),
            ("Sony", "Japanese electronics and audio equipment"),
            ("boAt", "Indian audio and accessories brand"),
            ("ASUS", "Gaming hardware and ROG Phone series"),
            ("Nubia", "ZTE sub-brand focused on gaming phones"),
        ]:
            get_or_create_brand(db, bname, description=bdesc, cache=brand_cache)
        db.flush()

        B = brand_cache
        C = cat_cache

        # --- Products (39) -----------------------------------------------------
        products = [
            # Smartphones
            dict(sku="APL-IP15-128-BLK", name="iPhone 15 128GB Black", brand="Apple", category="Smartphones",
                 price="79900.00", discount_price="76900.00", stock=25, rating="4.6", reviews=1240,
                 specs=[("Memory", "RAM", "6GB", None), ("Memory", "Storage", "128GB", None),
                        ("Display", "Size", "6.1", "inch"), ("Battery", "Capacity", "3349", "mAh"),
                        ("Camera", "Main", "48MP", None), ("Performance", "Processor", "A16 Bionic", None)]),
            dict(sku="APL-IP15P-256-BLU", name="iPhone 15 Pro 256GB Blue Titanium", brand="Apple", category="Smartphones",
                 price="139900.00", discount_price=None, stock=15, rating="4.8", reviews=860,
                 specs=[("Memory", "RAM", "8GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.1", "inch"), ("Battery", "Capacity", "3274", "mAh"),
                        ("Camera", "Main", "48MP", None), ("Performance", "Processor", "A17 Pro", None)]),
            dict(sku="SAM-S24-256-GRY", name="Galaxy S24 256GB Gray", brand="Samsung", category="Smartphones",
                 price="74999.00", discount_price="69999.00", stock=30, rating="4.5", reviews=980,
                 specs=[("Memory", "RAM", "8GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.2", "inch"), ("Battery", "Capacity", "4000", "mAh"),
                        ("Camera", "Main", "50MP", None), ("Performance", "Processor", "Exynos 2400", None)]),
            dict(sku="SAM-S24U-512-BLK", name="Galaxy S24 Ultra 512GB Titanium Black", brand="Samsung", category="Smartphones",
                 price="139999.00", discount_price="134999.00", stock=12, rating="4.7", reviews=1520,
                 specs=[("Memory", "RAM", "12GB", None), ("Memory", "Storage", "512GB", None),
                        ("Display", "Size", "6.8", "inch"), ("Battery", "Capacity", "5000", "mAh"),
                        ("Camera", "Main", "200MP", None), ("Performance", "Processor", "Snapdragon 8 Gen 3", None)]),
            dict(sku="ONP-12-256-EMR", name="OnePlus 12 256GB Flowy Emerald", brand="OnePlus", category="Smartphones",
                 price="64999.00", discount_price="61999.00", stock=20, rating="4.5", reviews=610,
                 specs=[("Memory", "RAM", "12GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.82", "inch"), ("Battery", "Capacity", "5400", "mAh"),
                        ("Camera", "Main", "50MP", None), ("Performance", "Processor", "Snapdragon 8 Gen 3", None)]),
            dict(sku="GGL-P8-128-OBS", name="Google Pixel 8 128GB Obsidian", brand="Google", category="Smartphones",
                 price="52999.00", discount_price="49999.00", stock=18, rating="4.4", reviews=430,
                 specs=[("Memory", "RAM", "8GB", None), ("Memory", "Storage", "128GB", None),
                        ("Display", "Size", "6.2", "inch"), ("Battery", "Capacity", "4575", "mAh"),
                        ("Camera", "Main", "50MP", None), ("Performance", "Processor", "Google Tensor G3", None)]),
            dict(sku="GGL-P8P-256-BAY", name="Google Pixel 8 Pro 256GB Bay", brand="Google", category="Smartphones",
                 price="99999.00", discount_price="94999.00", stock=10, rating="4.6", reviews=290,
                 specs=[("Memory", "RAM", "12GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.7", "inch"), ("Battery", "Capacity", "5050", "mAh"),
                        ("Camera", "Main", "50MP", None), ("Performance", "Processor", "Google Tensor G3", None)]),
            dict(sku="XMI-14-256-BLK", name="Xiaomi 14 256GB Black", brand="Xiaomi", category="Smartphones",
                 price="69999.00", discount_price="64999.00", stock=22, rating="4.3", reviews=340,
                 specs=[("Memory", "RAM", "12GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.36", "inch"), ("Battery", "Capacity", "4610", "mAh"),
                        ("Camera", "Main", "50MP", None), ("Performance", "Processor", "Snapdragon 8 Gen 3", None)]),
            dict(sku="MOT-EDGE50-256-BLU", name="Moto Edge 50 Pro 256GB Blue", brand="Motorola", category="Smartphones",
                 price="31999.00", discount_price="29999.00", stock=28, rating="4.2", reviews=210,
                 specs=[("Memory", "RAM", "12GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.7", "inch"), ("Battery", "Capacity", "4500", "mAh"),
                        ("Camera", "Main", "50MP", None), ("Performance", "Processor", "Snapdragon 7 Gen 3", None)]),
            dict(sku="SNY-X1VI-256-BLK", name="Sony Xperia 1 VI 256GB Black", brand="Sony", category="Smartphones",
                 price="119999.00", discount_price=None, stock=6, rating="4.1", reviews=75,
                 specs=[("Memory", "RAM", "12GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.5", "inch"), ("Battery", "Capacity", "5000", "mAh"),
                        ("Camera", "Main", "48MP", None), ("Performance", "Processor", "Snapdragon 8 Gen 3", None)]),

            # Gaming Phones
            dict(sku="ASU-ROG8-256-PHT", name="ASUS ROG Phone 8 256GB Phantom Black", brand="ASUS", category="Gaming Phones",
                 price="89999.00", discount_price="84999.00", stock=8, rating="4.6", reviews=140,
                 specs=[("Memory", "RAM", "16GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.78", "inch"), ("Battery", "Capacity", "5500", "mAh"),
                        ("Performance", "Processor", "Snapdragon 8 Gen 3", None), ("Performance", "Refresh Rate", "165", "Hz")]),
            dict(sku="ASU-ROG8P-512-STM", name="ASUS ROG Phone 8 Pro 512GB Storm White", brand="ASUS", category="Gaming Phones",
                 price="109999.00", discount_price=None, stock=5, rating="4.7", reviews=95,
                 specs=[("Memory", "RAM", "24GB", None), ("Memory", "Storage", "512GB", None),
                        ("Display", "Size", "6.78", "inch"), ("Battery", "Capacity", "5500", "mAh"),
                        ("Performance", "Processor", "Snapdragon 8 Gen 3", None), ("Performance", "Refresh Rate", "165", "Hz")]),
            dict(sku="NBA-RM9P-256-BLK", name="Nubia RedMagic 9 Pro 256GB Black", brand="Nubia", category="Gaming Phones",
                 price="54999.00", discount_price="49999.00", stock=14, rating="4.4", reviews=180,
                 specs=[("Memory", "RAM", "12GB", None), ("Memory", "Storage", "256GB", None),
                        ("Display", "Size", "6.8", "inch"), ("Battery", "Capacity", "6000", "mAh"),
                        ("Performance", "Processor", "Snapdragon 8 Gen 3", None), ("Performance", "Refresh Rate", "120", "Hz")]),
            dict(sku="NBA-RM9SP-512-RED", name="Nubia RedMagic 9S Pro 512GB Nebula Red", brand="Nubia", category="Gaming Phones",
                 price="64999.00", discount_price=None, stock=9, rating="4.5", reviews=60,
                 specs=[("Memory", "RAM", "16GB", None), ("Memory", "Storage", "512GB", None),
                        ("Display", "Size", "6.85", "inch"), ("Battery", "Capacity", "6500", "mAh"),
                        ("Performance", "Processor", "Snapdragon 8 Gen 3", None), ("Performance", "Refresh Rate", "120", "Hz")]),

            # Tablets
            dict(sku="APL-IPAD10-64-BLU", name="iPad 10th Gen 64GB Blue", brand="Apple", category="Tablets",
                 price="34900.00", discount_price="32900.00", stock=20, rating="4.5", reviews=520,
                 specs=[("Memory", "RAM", "4GB", None), ("Memory", "Storage", "64GB", None),
                        ("Display", "Size", "10.9", "inch"), ("Battery", "Capacity", "7606", "mAh")]),
            dict(sku="APL-IPADAIR-128-STR", name="iPad Air 128GB Space Gray", brand="Apple", category="Tablets",
                 price="59900.00", discount_price=None, stock=12, rating="4.7", reviews=340,
                 specs=[("Memory", "RAM", "8GB", None), ("Memory", "Storage", "128GB", None),
                        ("Display", "Size", "10.9", "inch"), ("Battery", "Capacity", "7606", "mAh")]),
            dict(sku="SAM-TABS9-128-GRA", name="Galaxy Tab S9 128GB Graphite", brand="Samsung", category="Tablets",
                 price="72999.00", discount_price="67999.00", stock=10, rating="4.5", reviews=180,
                 specs=[("Memory", "RAM", "8GB", None), ("Memory", "Storage", "128GB", None),
                        ("Display", "Size", "11.0", "inch"), ("Battery", "Capacity", "8400", "mAh")]),
            dict(sku="XMI-PAD6-128-GRY", name="Xiaomi Pad 6 128GB Gray", brand="Xiaomi", category="Tablets",
                 price="26999.00", discount_price="24999.00", stock=25, rating="4.3", reviews=150,
                 specs=[("Memory", "RAM", "8GB", None), ("Memory", "Storage", "128GB", None),
                        ("Display", "Size", "11.0", "inch"), ("Battery", "Capacity", "8840", "mAh")]),

            # Laptops
            dict(sku="APL-MBA-M3-256-MID", name="MacBook Air M3 256GB Midnight", brand="Apple", category="Laptops",
                 price="114900.00", discount_price="109900.00", stock=8, rating="4.8", reviews=410,
                 specs=[("Memory", "RAM", "8GB", None), ("Memory", "Storage", "256GB SSD", None),
                        ("Display", "Size", "13.6", "inch"), ("Performance", "Processor", "Apple M3", None)]),
            dict(sku="APL-MBP14-M3P-512-SLV", name="MacBook Pro 14 M3 Pro 512GB Silver", brand="Apple", category="Laptops",
                 price="194900.00", discount_price=None, stock=5, rating="4.9", reviews=210,
                 specs=[("Memory", "RAM", "18GB", None), ("Memory", "Storage", "512GB SSD", None),
                        ("Display", "Size", "14.2", "inch"), ("Performance", "Processor", "Apple M3 Pro", None)]),
            dict(sku="SAM-BOOK4-512-GRY", name="Galaxy Book4 512GB Gray", brand="Samsung", category="Laptops",
                 price="79999.00", discount_price="72999.00", stock=10, rating="4.3", reviews=95,
                 specs=[("Memory", "RAM", "16GB", None), ("Memory", "Storage", "512GB SSD", None),
                        ("Display", "Size", "15.6", "inch"), ("Performance", "Processor", "Intel Core i5", None)]),
            dict(sku="XMI-NBPRO-512-SLV", name="Xiaomi Notebook Pro 120G 512GB Silver", brand="Xiaomi", category="Laptops",
                 price="64999.00", discount_price="59999.00", stock=9, rating="4.1", reviews=60,
                 specs=[("Memory", "RAM", "16GB", None), ("Memory", "Storage", "512GB SSD", None),
                        ("Display", "Size", "14.0", "inch"), ("Performance", "Processor", "Intel Core i5", None)]),

            # Smart Watches
            dict(sku="APL-AWS9-45-MID", name="Apple Watch Series 9 45mm Midnight", brand="Apple", category="Smart Watches",
                 price="45900.00", discount_price="42900.00", stock=18, rating="4.7", reviews=610,
                 specs=[("Display", "Size", "1.9", "inch"), ("Battery", "Life", "18", "hours"),
                        ("Connectivity", "Type", "GPS + Cellular", None)]),
            dict(sku="SAM-GW6-44-BLK", name="Galaxy Watch 6 44mm Graphite", brand="Samsung", category="Smart Watches",
                 price="33999.00", discount_price="29999.00", stock=15, rating="4.5", reviews=290,
                 specs=[("Display", "Size", "1.5", "inch"), ("Battery", "Life", "40", "hours"),
                        ("Connectivity", "Type", "Bluetooth", None)]),
            dict(sku="ONP-WATCH2-46-BLK", name="OnePlus Watch 2 46mm Black Steel", brand="OnePlus", category="Smart Watches",
                 price="24999.00", discount_price="22999.00", stock=20, rating="4.4", reviews=110,
                 specs=[("Display", "Size", "1.43", "inch"), ("Battery", "Life", "100", "hours"),
                        ("Connectivity", "Type", "Bluetooth", None)]),
            dict(sku="BOA-WAVE-46-BLK", name="boAt Wave Pro 46mm Black", brand="boAt", category="Smart Watches",
                 price="3999.00", discount_price="2499.00", stock=60, rating="4.0", reviews=1800,
                 specs=[("Display", "Size", "1.83", "inch"), ("Battery", "Life", "7", "days"),
                        ("Connectivity", "Type", "Bluetooth Calling", None)]),

            # Earphones
            dict(sku="APL-APP2-WHT", name="Apple AirPods Pro 2nd Gen White", brand="Apple", category="Earphones",
                 price="24900.00", discount_price="21900.00", stock=30, rating="4.7", reviews=2100,
                 specs=[("Audio", "Type", "TWS", None), ("Battery", "Life", "6", "hours"), ("Feature", "ANC", "Yes", None)]),
            dict(sku="SAM-BUDS2P-GRA", name="Galaxy Buds 2 Pro Graphite", brand="Samsung", category="Earphones",
                 price="17999.00", discount_price="14999.00", stock=25, rating="4.5", reviews=980,
                 specs=[("Audio", "Type", "TWS", None), ("Battery", "Life", "5", "hours"), ("Feature", "ANC", "Yes", None)]),
            dict(sku="BOA-AIRD141-BLK", name="boAt Airdopes 141 Black", brand="boAt", category="Earphones",
                 price="1999.00", discount_price="1199.00", stock=150, rating="4.1", reviews=45000,
                 specs=[("Audio", "Type", "TWS", None), ("Battery", "Life", "42", "hours"), ("Feature", "ANC", "No", None)]),
            dict(sku="SNY-WF1000XM5-BLK", name="Sony WF-1000XM5 Black", brand="Sony", category="Earphones",
                 price="24990.00", discount_price="22990.00", stock=14, rating="4.8", reviews=520,
                 specs=[("Audio", "Type", "TWS", None), ("Battery", "Life", "8", "hours"), ("Feature", "ANC", "Yes", None)]),
            dict(sku="ONP-BUDS3-GRN", name="OnePlus Buds 3 Green", brand="OnePlus", category="Earphones",
                 price="8999.00", discount_price="6999.00", stock=40, rating="4.3", reviews=210,
                 specs=[("Audio", "Type", "TWS", None), ("Battery", "Life", "7", "hours"), ("Feature", "ANC", "Yes", None)]),

            # Chargers
            dict(sku="APL-CHG20W-USBC", name="Apple 20W USB-C Power Adapter", brand="Apple", category="Chargers",
                 price="1900.00", discount_price="1699.00", stock=100, rating="4.4", reviews=890,
                 specs=[("Power", "Output", "20W", None), ("Port", "Type", "USB-C", None)]),
            dict(sku="SAM-CHG25W-USBC", name="Samsung 25W Super Fast Charger", brand="Samsung", category="Chargers",
                 price="1499.00", discount_price="1199.00", stock=120, rating="4.3", reviews=640,
                 specs=[("Power", "Output", "25W", None), ("Port", "Type", "USB-C", None)]),
            dict(sku="BOA-CHG65W-GAN", name="boAt 65W GaN Fast Charger", brand="boAt", category="Chargers",
                 price="1999.00", discount_price="1399.00", stock=80, rating="4.2", reviews=310,
                 specs=[("Power", "Output", "65W", None), ("Port", "Type", "USB-C + USB-A", None)]),
            dict(sku="XMI-CHG67W-USBC", name="Xiaomi 67W Turbo Charger", brand="Xiaomi", category="Chargers",
                 price="1799.00", discount_price="1299.00", stock=90, rating="4.1", reviews=270,
                 specs=[("Power", "Output", "67W", None), ("Port", "Type", "USB-C", None)]),

            # Power Banks
            dict(sku="BOA-PB10000-BLK", name="boAt 10000mAh Power Bank Black", brand="boAt", category="Power Banks",
                 price="1499.00", discount_price="999.00", stock=200, rating="4.0", reviews=5200,
                 specs=[("Battery", "Capacity", "10000", "mAh"), ("Power", "Output", "18W", None)]),
            dict(sku="XMI-PB20000-SLV", name="Xiaomi 20000mAh Power Bank Silver", brand="Xiaomi", category="Power Banks",
                 price="2499.00", discount_price="1999.00", stock=110, rating="4.3", reviews=1600,
                 specs=[("Battery", "Capacity", "20000", "mAh"), ("Power", "Output", "22.5W", None)]),
            dict(sku="SAM-PB25W-BLK", name="Samsung 25W Fast Charge Power Bank", brand="Samsung", category="Power Banks",
                 price="3499.00", discount_price="2999.00", stock=60, rating="4.2", reviews=340,
                 specs=[("Battery", "Capacity", "10000", "mAh"), ("Power", "Output", "25W", None)]),
            dict(sku="MOT-PB10000-BLK", name="Motorola 10000mAh Power Bank Black", brand="Motorola", category="Power Banks",
                 price="1799.00", discount_price="1399.00", stock=75, rating="3.9", reviews=210,
                 specs=[("Battery", "Capacity", "10000", "mAh"), ("Power", "Output", "20W", None)]),
        ]

        created_count = 0
        for p in products:
            product = create_product_if_missing(
                db,
                sku=p["sku"],
                name=p["name"],
                description=f"{p['name']} — genuine product, brand warranty included.",
                brand=B[p["brand"]],
                category=C[p["category"]],
                price=p["price"],
                discount_price=p["discount_price"],
                stock_quantity=p["stock"],
                rating=p["rating"],
                review_count=p["reviews"],
                specs=p["specs"],
            )
            if product is not None:
                created_count += 1

        db.commit()
        print(f"Seed complete. Categories: {len(cat_cache)}, Brands: {len(brand_cache)}, "
              f"Products newly created: {created_count} (of {len(products)} defined).")
    finally:
        db.close()


if __name__ == "__main__":
    run_seed()
