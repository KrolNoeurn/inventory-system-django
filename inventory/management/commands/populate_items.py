from django.core.management.base import BaseCommand
from inventory.models import Item, Category
import random

class Command(BaseCommand):
    help = 'Populates the database with 10 mock items'

    def handle(self, *args, **kwargs):
        self.stdout.write('Creating mock data...')

        # Ensure Categories exist
        categories_data = ['Electronics', 'Furniture', 'Office Supplies', 'Kitchen']
        
        for cat_name in categories_data:
            cat, created = Category.objects.get_or_create(name=cat_name, defaults={'description': f'{cat_name} category'})
            if created:
                self.stdout.write(f'Created category: {cat_name}')

        # Mock Items Data
        items_data = [
            {'name': 'MacBook Pro 16"', 'sku': 'APP-MBP-16', 'unit': 'pcs', 'cat': 'Electronics'},
            {'name': 'Ergonomic Office Chair', 'sku': 'FURN-CHR-01', 'unit': 'pcs', 'cat': 'Furniture'},
            {'name': 'Logitech MX Master 3', 'sku': 'LOG-MX3', 'unit': 'pcs', 'cat': 'Electronics'},
            {'name': 'Standing Desk Motorized', 'sku': 'FURN-DSK-02', 'unit': 'pcs', 'cat': 'Furniture'},
            {'name': 'A4 Copy Paper (500 sheets)', 'sku': 'OFF-PPR-A4', 'unit': 'ream', 'cat': 'Office Supplies'},
            {'name': 'Mechanical Keychron K2', 'sku': 'KEY-K2', 'unit': 'pcs', 'cat': 'Electronics'},
            {'name': 'Heavy Duty Stapler', 'sku': 'OFF-STP-01', 'unit': 'pcs', 'cat': 'Office Supplies'},
            {'name': 'Dell UltraSharp Monitor', 'sku': 'DEL-MON-27', 'unit': 'pcs', 'cat': 'Electronics'},
            {'name': 'Leather Sofa 3-Seater', 'sku': 'FURN-SOF-03', 'unit': 'pcs', 'cat': 'Furniture'},
            {'name': 'Coffee Maker', 'sku': 'KIT-COF-01', 'unit': 'pcs', 'cat': 'Kitchen'},
        ]

        for item_data in items_data:
            try:
                category = Category.objects.get(name=item_data['cat'])
                # Check if item exists by SKU to avoid uniqueness error
                if not Item.objects.filter(sku=item_data['sku']).exists():
                    Item.objects.create(
                        name=item_data['name'],
                        sku=item_data['sku'],
                        category=category,
                        unit=item_data['unit'],
                        min_stock=random.randint(5, 20),
                        current_stock=random.randint(10, 150),
                        description=f"High quality {item_data['name']} for your inventory."
                    )
                    self.stdout.write(self.style.SUCCESS(f"Created item: {item_data['name']}"))
                else:
                    self.stdout.write(self.style.WARNING(f"Item {item_data['name']} already exists"))
            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Error creating item {item_data['name']}: {e}"))

        self.stdout.write(self.style.SUCCESS('Successfully populated database with mock items'))
