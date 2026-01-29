from django.contrib import admin
from .models import Category, Item, Transaction, Purchase, StockCount

@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name',)

@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('name', 'sku', 'category', 'current_stock', 'unit')
    search_fields = ('name', 'sku')
    list_filter = ('category',)

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('item', 'type', 'quantity', 'date', 'reference')
    list_filter = ('type', 'date')

@admin.register(Purchase)
class PurchaseAdmin(admin.ModelAdmin):
    list_display = ('item', 'type', 'supplier_customer', 'total_amount', 'date')

@admin.register(StockCount)
class StockCountAdmin(admin.ModelAdmin):
    list_display = ('item', 'physical_quantity', 'system_quantity', 'difference', 'date', 'status')
