from django.db import models
from django.contrib.auth.models import User

class Supplier(models.Model):
    """ Represent a product supplier """
    name = models.CharField(max_length=200, verbose_name="Supplier Name")
    contact_email = models.EmailField(verbose_name="Contact Email")
    phone_number = models.CharField(max_length=20, verbose_name="Phone Number")
    address = models.TextField(blank=True, verbose_name="Address")

    def __str__(self):
        return self.name

class Product(models.Model):
    """ Represent a product in the catalog. """
    sku = models.CharField(max_length=50, unique=True, verbose_name="SKU")
    name = models.CharField(max_length=200, verbose_name="Product Name")
    supplier = models.ForeignKey(Supplier, on_delete=models.CASCADE, related_name='products', verbose_name="Supplier")
    
    cost_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Cost Price")
    selling_price = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Selling Price")
    
    min_stock_level = models.IntegerField(default=5, verbose_name="Minimum Stock Level")

    @property
    def profit_per_unit(self):
        """Calculates net profit per single unit sold. """
        return self.selling_price - self.cost_price

    @property
    def margin_percentage(self):
        """Calculates the profit margin percentage based on cost. """
        if self.cost_price > 0:
            return (self.profit_per_unit / self.cost_price) * 100
        return 0

    def __str__(self):
        return f"{self.name} ({self.sku})"

class WarehouseStock(models.Model):
    """Manages physical inventory levels and storage location for products. """
    product = models.OneToOneField(Product, on_delete=models.CASCADE, verbose_name="Product")
    quantity = models.IntegerField(default=0, verbose_name="Quantity in Stock")
    location = models.CharField(max_length=100, default="Not Defined", verbose_name="Warehouse Location")
    last_updated = models.DateTimeField(auto_now=True, verbose_name="Last Updated")

    def __str__(self):
        return f"Stock for {self.product.name}: {self.quantity} (Location: {self.location})"
    

class Customer(models.Model):
    """Represents a business or private customer """
    name = models.CharField(max_length=200, verbose_name="Customer Name")
    business_id = models.CharField(max_length=20, unique=True, verbose_name="Tax ID / Business ID")
    email = models.EmailField(verbose_name="Email")
    phone = models.CharField(max_length=20, verbose_name="Phone")

    def __str__(self):
        return self.name

class Order(models.Model):
    """Represents a sales order containing multiple products. """
    STATUS_CHOICES = [
        ('PENDING', 'Pending'),
        ('SHIPPED', 'Shipped'),
        ('CANCELLED', 'Cancelled'),
    ]

    customer = models.ForeignKey(Customer, on_delete=models.CASCADE, verbose_name="Customer")
    created_at = models.DateTimeField(auto_now_add=True, verbose_name="Order Date")
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='PENDING', verbose_name="Status")
    
    products = models.ManyToManyField(Product, through='OrderItem', verbose_name="Products")

    def __str__(self):
        return f"Order {self.id} - {self.customer.name}"
    
    def get_total_price(self):
        """Calculates the total order value """
        return sum(item.price_at_sale * item.quantity for item in self.orderitem_set.all())

class OrderItem(models.Model):
    """Intermediate model representing a specific product within an order """
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.CASCADE, verbose_name="Product")
    quantity = models.PositiveIntegerField(default=1, verbose_name="Quantity")
    price_at_sale = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Price at Sale", null=True, blank=True)

    def save(self, *args, **kwargs):
        """ Handles automatic price assignment and inventory deduction """
        if not self.price_at_sale:
            self.price_at_sale = self.product.selling_price

        stock = WarehouseStock.objects.get(product=self.product)
        if stock.quantity >= self.quantity:
            stock.quantity -= self.quantity
            stock.save()
            super().save(*args, **kwargs)
        else:
            raise ValueError(f"Insufficient stock for {self.product.name}. Available : {stock.quantity}")

    def __str__(self):
        return f"{self.quantity} units of {self.product.name}"
