import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'openshop.settings')
django.setup()

from products.models import Product

# Clear existing
Product.objects.all().delete()

# Add mock products
Product.objects.create(
    name="Sony WH-1000XM4 Wireless Headphones",
    sku="HEADPHONE-SONY-XM4",
    description="Premium noise-canceling headphones with outstanding sound.",
    shop="Sony Official Store",
    location="Jakarta",
    price=4200000,
    discount=5,
    category="Electronics",
    stock=50,
    is_available=True,
    picture="https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=500&auto=format&fit=crop"
)

Product.objects.create(
    name="Logitech MX Master 3S Wireless Mouse",
    sku="MOUSE-LOGI-MX3S",
    description="Ergonomic wireless mouse designed for developers and creators.",
    shop="Logitech Store",
    location="Bandung",
    price=1650000,
    discount=10,
    category="Electronics",
    stock=120,
    is_available=True,
    picture="https://images.unsplash.com/photo-1615663245857-ac93bb7c39e7?w=500&auto=format&fit=crop"
)

Product.objects.create(
    name="Python Programming Cookbook",
    sku="BOOK-PY-COOK",
    description="Recipes for mastering Python 3 programming.",
    shop="Tech Press",
    location="Jakarta",
    price=220000,
    discount=0,
    category="Books",
    stock=45,
    is_available=True,
    picture="https://images.unsplash.com/photo-1515879218367-8466d910aaa4?w=500&auto=format&fit=crop"
)

print("Mock data created successfully!")
