import random
from django.core.management.base import BaseCommand
from django.utils import timezone
from inventory.models import Product, Order, OrderItem, WarehouseStock, Supplier, Customer

class Command(BaseCommand):
    help = 'Seeds the database with logistics data including low stock alerts'

    def handle(self, *args, **kwargs):
        self.stdout.write("Starting database seeding process...")

        # 1. Create Suppliers
        suppliers_data = ["Global Tech Corp", "Prime Logistics", "Nexus Supplies", "Elite Hardware"]
        suppliers = []
        for name in suppliers_data:
            s, _ = Supplier.objects.get_or_create(
                name=name, 
                defaults={
                    'contact_email': f"info@{name.lower().replace(' ', '')}.com",
                    'phone_number': "050-1234567"
                }
            )
            suppliers.append(s)

        # 2. Create Customers
        customers_data = [
            {"name": "Tech Solutions Ltd", "id": "51423301"},
            {"name": "Ariel Electronics", "id": "30294857"},
            {"name": "Home Office Depot", "id": "20394851"}
        ]
        customers = []
        for c_data in customers_data:
            c, _ = Customer.objects.get_or_create(
                business_id=c_data['id'],
                defaults={'name': c_data['name'], 'email': f"contact@{c_data['name'].lower().replace(' ', '')}.com", 'phone': "03-9876543"}
            )
            customers.append(c)

        # 3. List of Products
        products_list = [
            ("Wireless Mouse", "MS-202"), ("Mechanical Keyboard", "KB-500"), ("27-inch Monitor", "MN-99"),
            ("USB-C Hub", "HB-10"), ("Laptop Stand", "LS-44"), ("External SSD 1TB", "SS-1000"),
            ("Webcam 4K", "WC-4K"), ("Noise Cancelling Headphones", "HP-700"), ("Desk Lamp LED", "DL-05"),
            ("Ethernet Cable 5m", "EC-05"), ("Vertical Mouse", "MS-303"), ("Laptop Charger", "LC-90")
        ]

        # 4. Create Products and Stock
        all_products = []
        for i, (name, sku) in enumerate(products_list):
            cost = random.randint(50, 300)
            p, created = Product.objects.get_or_create(
                sku=sku,
                defaults={
                    'name': name,
                    'cost_price': cost,
                    'selling_price': cost + random.randint(100, 300),
                    'min_stock_level': 10,
                    'supplier': random.choice(suppliers)
                }
            )
            all_products.append(p)
            
            # Initialize Warehouse Stock
            stock, _ = WarehouseStock.objects.get_or_create(product=p)
            
            # LOGIC FOR ALERTS:
            # For the first 3 products, set stock below min_stock_level (10)
            if i < 3:
                stock.quantity = random.randint(1, 5) # This will trigger the Alert
            else:
                stock.quantity = random.randint(20, 100)
                
            stock.location = f"Aisle-{random.randint(1, 10)}"
            stock.save()

        # 5. Create Orders
        for i in range(15):
            order = Order.objects.create(
                customer=random.choice(customers),
                status='SHIPPED'
            )
            
            sampled_products = random.sample(all_products, random.randint(1, 3))
            for prod in sampled_products:
                # We wrap this in try-except because your OrderItem.save() 
                # raises ValueError if stock is insufficient
                try:
                    OrderItem.objects.create(
                        order=order,
                        product=prod,
                        quantity=random.randint(1, 2)
                    )
                except ValueError:
                    continue

        self.stdout.write(self.style.SUCCESS("Seeding complete! You should now see 3 Low Stock Alerts."))