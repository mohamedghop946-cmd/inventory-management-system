
from django.contrib import admin
from .models import Product, Category, StockMovement, Sale


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)
    search_fields = ('name',)


@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = (
        'name',
        'category',
        'sku',
        'quantity',
        'purchase_price',
        'selling_price',
    )
    search_fields = ('name', 'sku')
    list_filter = ('category',)


@admin.register(StockMovement)
class StockMovementAdmin(admin.ModelAdmin):
    list_display = (
        'product',
        'movement_type',
        'quantity',
        'quantity_before',
        'quantity_after',
        'reason',
        'created_at',
    )
    search_fields = ('product__name', 'product__sku', 'reason')
    list_filter = ('movement_type', 'created_at')
    readonly_fields = (
        'quantity_before',
        'quantity_after',
        'created_at',
    )


@admin.register(Sale)
class SaleAdmin(admin.ModelAdmin):
    list_display = (
        'product',
        'quantity',
        'selling_price',
        'total_amount',
        'total_profit',
        'created_at',
    )
    search_fields = ('product__name', 'product__sku')
    list_filter = ('created_at',)
    readonly_fields = (
        'purchase_price',
        'total_amount',
        'total_profit',
        'created_at',
    )
