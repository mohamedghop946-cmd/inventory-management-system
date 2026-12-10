
from django.urls import path
from . import views

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('products/', views.all_products, name='all_products'),
    path('add/', views.add_product, name='add_product'),
    path('edit/<int:product_id>/', views.edit_product, name='edit_product'),
    path('delete/<int:product_id>/', views.delete_product, name='delete_product'),
    path('search-suggestions/', views.search_suggestions, name='search_suggestions'),
    path('stock-movement/', views.stock_movement, name='stock_movement'),
    path('sale/', views.create_sale, name='create_sale'),
    path('sales-report/', views.sales_report, name='sales_report'),
    path('export-products/', views.export_products_excel, name='export_products_excel'),
]
