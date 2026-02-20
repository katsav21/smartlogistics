from django.contrib import admin
from django.utils.html import format_html
from django.urls import reverse
from .models import Supplier, Product, WarehouseStock, Customer, Order, OrderItem

class WarehouseStockInline(admin.StackedInline):
    """ Allows editing stock and location directly within the Product page """
    model = WarehouseStock
    can_delete = False
    verbose_name_plural = 'Inventory & Location'

class OrderItemInline(admin.TabularInline):
    """ Enables adding multiple products to an order with automated pricing via JS """
    model = OrderItem
    extra = 1
    
    class Media:
        js = ('inventory/js/get_price.js',)

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    """ Custom admin view for Product management, including profit and stock visibility """
    list_display = ('name', 'sku', 'get_location', 'get_quantity', 'selling_price', 'get_profit')
    search_fields = ('name', 'sku')
    list_filter = ('supplier',)
    inlines = [WarehouseStockInline]

    def get_profit(self, obj):
        return f"{obj.profit_per_unit} $"
    get_profit.short_description = 'Profit per Unit'

    def get_location(self, obj):
        return obj.warehousestock.location if hasattr(obj, 'warehousestock') else "Not Defined"
    get_location.short_description = 'Location'

    def get_quantity(self, obj):
        return obj.warehousestock.quantity if hasattr(obj, 'warehousestock') else 0
    get_quantity.short_description = 'Stock'

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    """ Manages customer orders with a shortcut for PDF invoice generation """
    list_display = ('id', 'customer', 'created_at', 'status', 'download_pdf')
    list_filter = ('status', 'created_at')
    inlines = [OrderItemInline]

    def download_pdf(self, obj):
        url = reverse('order_pdf', args=[obj.id])
        return format_html('<a class="button" href="{}" target="_blank">Download PDF</a>', url)
    download_pdf.short_description = "Invoice"

admin.site.register(Supplier)
admin.site.register(Customer)
admin.site.register(WarehouseStock) 