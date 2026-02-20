from django.urls import path, include
from . import views


urlpatterns = [
    # הכתובת הזו תקרא לפונקציה get_product_price שיצרנו ב-views
    path('api/product-price/<int:product_id>/', views.get_product_price, name='get_product_price'),
    path('dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('order/<int:order_id>/pdf/', views.generate_invoice_pdf, name='order_pdf'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('api/search/', views.product_search_api, name='product_search_api'),
]