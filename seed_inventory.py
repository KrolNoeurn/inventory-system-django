import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'warehouse_project.settings')
django.setup()

from inventory.models import Category, Item, Transaction
from django.utils import timezone

def seed_data():
    # Categories
    electronics, _ = Category.objects.get_or_create(name='Electronics', description='Gadgets and devices')
    furniture, _ = Category.objects.get_or_create(name='Furniture', description='Office and home furniture')
    
    # Items
    laptop, _ = Item.objects.get_or_create(
        name='MacBook Pro 14"',
        sku='MBP14',
        category=electronics,
        unit='units',
        min_stock=5,
        current_stock=10
    )
    
    chair, _ = Item.objects.get_or_create(
        name='Ergonomic Chair',
        sku='CHAIR01',
        category=furniture,
        unit='units',
        min_stock=10,
        current_stock=8
    )
    
    # Transactions
    Transaction.objects.get_or_create(
        item=laptop,
        quantity=10,
        type='IN',
        reference='Initial Stock',
        remarks='Opening balance'
    )
    
    Transaction.objects.get_or_create(
        item=chair,
        quantity=8,
        type='IN',
        reference='Initial Stock',
        remarks='Opening balance'
    )

    print("Sample data seeded successfully!")

if __name__ == '__main__':
    seed_data()
