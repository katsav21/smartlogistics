import os
import base64
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse,  HttpResponse
from django.db.models import Sum, F, Q
from .models import Product, WarehouseStock, Order, OrderItem
from django.contrib.auth.decorators import login_required
from django.template.loader import render_to_string
from django.conf import settings
from weasyprint import HTML
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm


def get_product_price(request, product_id):
    """ API endpoint to fetch the selling price of a specific product """
    try:
        product = Product.objects.get(pk=product_id)
        return JsonResponse({'price': float(product.selling_price)})
    except Product.DoesNotExist:
        return JsonResponse({'error': 'Product not found'}, status=404)

@login_required
def admin_dashboard(request):
    """ Renders the main dashboard with inventory stats and financial summaries """

    total_inventory_items = WarehouseStock.objects.aggregate(Sum('quantity'))['quantity__sum'] or 0
    low_stock_products = WarehouseStock.objects.filter(quantity__lte=F('product__min_stock_level'))
    warehouse_items = WarehouseStock.objects.select_related('product').all()

    total_profit = OrderItem.objects.annotate(
        item_profit=(F('price_at_sale') - F('product__cost_price')) * F('quantity')
    ).aggregate(Sum('item_profit'))['item_profit__sum'] or 0

    context = {

        'total_inventory': total_inventory_items,
        'low_stock_count': low_stock_products.count(),
        'low_stock_list': low_stock_products,
        'total_profit': total_profit,
        'warehouse_items': warehouse_items,

    }
    
    return render(request, 'inventory/dashboard.html', context)

@login_required
def generate_invoice_pdf(request, order_id):
    """ Generates a professional PDF invoice for a specific order """
    order = get_object_or_404(Order, id=order_id) 
    logo_path = os.path.join(settings.BASE_DIR, 'inventory', 'static', 'inventory', 'images', 'brand_logo.png') 
    logo_base64 = ""
    if os.path.exists(logo_path):
        with open(logo_path, "rb") as image_file:
            encoded_string = base64.b64encode(image_file.read()).decode('utf-8')
            logo_base64 = f"data:image/png;base64,{encoded_string}"
    
    context = {
        'order': order,
        'logo_base64': logo_base64,
    }


    html_string = render_to_string('inventory/invoice_pdf.html', context)
    response = HttpResponse(content_type='application/pdf')
    response['Content-Disposition'] = f'attachment; filename="invoice_{order.id}.pdf"'
    
    HTML(string=html_string, base_url=request.build_absolute_uri()).write_pdf(response)
    
    return response

def login_view(request):
    """ Custom login view handling authentication and redirection """
    if request.method == 'POST':
        form = AuthenticationForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            return redirect('admin_dashboard') 
    else:
        form = AuthenticationForm()
    return render(request, 'inventory/login.html', {'form': form})

def logout_view(request):
    """ User logout view """
    logout(request)
    return redirect('login')

@login_required
def product_search_api(request):
    """ Live search API endpoint for dashboard search bar """
    try:
        query = request.GET.get('q', '')
        if len(query) < 2:
            return JsonResponse({'results': []})
        
        products = Product.objects.filter(
            Q(name__icontains=query) | Q(sku__icontains=query)
        )[:10]
        
        results = []
        for p in products:
            stock = WarehouseStock.objects.filter(product=p).first()
            stock_qty = stock.quantity if stock else 0
            
            results.append({
                'id': p.id,
                'name': p.name,
                'sku': p.sku,
                'quantity': stock.quantity if stock else 0,
                'location': stock.location if stock else " N/A", 
                'status': 'Healthy' if stock_qty > p.min_stock_level else ' Low Stock'
            })
        
        return JsonResponse({'results': results})
    except Exception as e:
        return JsonResponse({'error': 'Server error during search'}, status=500)