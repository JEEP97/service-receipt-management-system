
from django.contrib import admin
from .models import Receipt, ReceiptItem, Payment


class ReceiptItemInline(admin.TabularInline):
    model = ReceiptItem
    extra = 1
    can_delete = False


class PaymentInline(admin.TabularInline):
    model = Payment
    extra = 1
    can_delete = False


@admin.register(Receipt)
class ReceiptAdmin(admin.ModelAdmin):
    
    list_display = (
        'receipt_number',
        'customer',
        'currency',
        'total_amount',
        'amount_paid',
        'balance',
        'payment_status',
        'status',
        'issued_by',
        'voided_by',
        'voided_at',
        'date_created',
        'void_reason',
    )


    search_fields = (
        'receipt_number',
        'customer__first_name',
        'customer__last_name',
    )

    list_filter = (
    'currency',
    'status',
    'date_created',
    'issued_by',
    'voided_by',
    'voided_at',
    )

    inlines = [ReceiptItemInline, PaymentInline]

    @admin.display(description='Total Amount')
    def total_amount(self, obj):
        return f"{obj.currency} {obj.total_amount:,.2f}"

    @admin.display(description='Amount Paid')
    def amount_paid(self, obj):
        return f"{obj.currency} {obj.amount_paid:,.2f}"

    @admin.display(description='Balance')
    def balance(self, obj):
        return f"{obj.currency} {obj.balance:,.2f}"

    @admin.display(description='Payment Status')
    def payment_status(self, obj):
        return obj.payment_status
    
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ReceiptItem)
class ReceiptItemAdmin(admin.ModelAdmin):
    list_display = (
        'receipt',
        'service',
        'description',
        'quantity',
        'unit_price',
    )


@admin.register(Payment)
class PaymentAdmin(admin.ModelAdmin):
    list_display = (
        'receipt',
        'amount',
        'payment_method',
        'date_paid',
        'received_by',
    )
    
    def has_delete_permission(self, request, obj=None):
        return False
