from decimal import Decimal
from django.db import models
from django.conf import settings
from django.db.models import Sum
from customers.models import Customer
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db import transaction


class Receipt(models.Model):
    receipt_number = models.CharField(
        max_length=30,
        unique=True,
        blank=True,
        editable=False
    )

    customer = models.ForeignKey(
        Customer,
        on_delete=models.PROTECT,
        related_name='receipts'
    )

    currency = models.CharField(
        max_length=3,
        default='GHS'
    )

    issued_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='issued_receipts'
    )

    date_created = models.DateTimeField(auto_now_add=True)
    notes = models.TextField(blank=True, null=True)

    STATUS_CHOICES = [
        ('ISSUED', 'Issued'),
        ('VOID', 'Voided'),
    ]

    status = models.CharField(
        max_length=10,
        choices=STATUS_CHOICES,
        default='ISSUED'
    )

    voided_at = models.DateTimeField(
        null=True,
        blank=True
    )

    voided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name='voided_receipts'
    )

    void_reason = models.TextField(
        blank=True
    )

    
    def clean(self):
        if not self.pk:
            return

        original = Receipt.objects.get(pk=self.pk)

        # Prevent modification of voided receipts.
        if original.status == 'VOID':
            raise ValidationError(
                'You cannot modify a voided receipt.'
                )

        # Check whether the customer or currency has changed.
        customer_changed = (
            self.customer_id != original.customer_id
            )

        currency_changed = (
            self.currency != original.currency
            )

        # Prevent changing these details after a payment.
        if (
            customer_changed or currency_changed
            ) and self.payments.exists():
            raise ValidationError(
                'You cannot change the customer or currency '
                'of a receipt after a payment has been recorded.'
                )

    
    def save(self, *args, **kwargs):
        if not self.receipt_number:
            year = timezone.localdate().year
            prefix = f"SR-{year}-"
            existing_numbers = Receipt.objects.filter(
                receipt_number__startswith=prefix
            ).values_list('receipt_number', flat=True)

            last_number = max(
                (
                    int(number.rsplit('-', 1)[1])
                    for number in existing_numbers
                ),
                default=0
            )

            next_number = last_number + 1
            self.receipt_number = f"{prefix}{next_number:04d}"

        self.full_clean()
        super().save(*args, **kwargs)


    
    def void(self, user, reason):
        if self.status == 'VOID':
            raise ValidationError(
                'This receipt has already been voided.'
                )
            
        if self.payments.exists():
            raise ValidationError(
                'You cannot void a receipt with recorded payments. '
                'A refund or payment reversal must be processed first.'
                )
                
        if not reason or not reason.strip():
            raise ValidationError(
                'A reason is required to void a receipt.'
                )
                    
        self.status = 'VOID'
        self.voided_at = timezone.now()
        self.voided_by = user
        self.void_reason = reason.strip()
            
        self.save()



    @property
    def total_amount(self):
        return sum(
            (item.subtotal for item in self.items.all()),
            Decimal('0.00')
        )

    @property
    def amount_paid(self):
        result = self.payments.aggregate(
            total=Sum('amount')
        )
        return result['total'] or Decimal('0.00')

    @property
    def balance(self):
        return self.total_amount - self.amount_paid

    @property
    def payment_status(self):
        if self.amount_paid == Decimal('0.00'):
            return 'UNPAID'
        elif self.amount_paid < self.total_amount:
            return 'PARTIALLY PAID'
        return 'PAID'

    def __str__(self):
        return self.receipt_number


class ReceiptItem(models.Model):
    receipt = models.ForeignKey(
        Receipt,
        on_delete=models.CASCADE,
        related_name='items'
    )

    service = models.ForeignKey(
        'services.Service',
        on_delete=models.PROTECT
    )

    description = models.CharField(max_length=255, blank=True)
    quantity = models.PositiveIntegerField(default=1)
    unit_price = models.DecimalField(
    max_digits=12,
    decimal_places=2,
    blank=True,
    null=True
)

    def clean(self):
        # Prevent adding or modifying items on voided receipts.
        if self.receipt_id and self.receipt.status == 'VOID':
            raise ValidationError(
                'You cannot add or modify items on a voided receipt.'
            )

        # Ensure receipt and service currencies match.
        if self.receipt_id and self.service_id:
            if self.receipt.currency != self.service.currency:
                raise ValidationError({
                    'service': (
                        f'This receipt uses {self.receipt.currency}, '
                        f'but the selected service uses '
                        f'{self.service.currency}. '
                        'Please select a service with the matching currency.'
                        )
                    })

        # Prevent adding items after a payment has been recorded.
        if self.receipt_id and not self.pk:
            if self.receipt.payments.exists():
                raise ValidationError(
                    'You cannot add receipt items after a payment '
                    'has been recorded.'
                    )

        # Prevent modifying existing items after payment.
        if self.pk:
            original = ReceiptItem.objects.get(pk=self.pk)

            item_changed = (
                self.receipt_id != original.receipt_id
                or self.service_id != original.service_id
                or self.description != original.description
                or self.quantity != original.quantity
                or self.unit_price != original.unit_price
            )

        if item_changed:
            if (
                original.receipt.payments.exists()
                or self.receipt.payments.exists()
            ):
                raise ValidationError(
                    'You cannot change receipt items after a payment '
                    'has been recorded.'
                )


    @property
    def subtotal(self):
        return self.quantity * self.unit_price
    
    def save(self, *args, **kwargs):
        if self.pk is None and self.service_id:
            self.description = (
                self.service.description or self.service.name
            )
            self.unit_price = self.service.price
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.service.name} - {self.receipt.receipt_number}"



class Payment(models.Model):
    PAYMENT_METHODS = [
        ('CASH', 'Cash'),
        ('MOMO', 'Mobile Money'),
        ('BANK', 'Bank Transfer'),
    ]

    receipt = models.ForeignKey(
        Receipt,
        on_delete=models.PROTECT,
        related_name='payments'
    )

    amount = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    payment_method = models.CharField(
        max_length=10,
        choices=PAYMENT_METHODS
    )

    transaction_reference = models.CharField(
        max_length=100,
        blank=True,
        null=True
    )

    date_paid = models.DateTimeField(auto_now_add=True)

    received_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name='recorded_payments'
    )

    def clean(self):
        if self.receipt_id and self.receipt.status == 'VOID':
            raise ValidationError(
                'You cannot record payments against a voided receipt.'
                )
        
        if self.amount is None or self.amount <= 0:
            raise ValidationError({
                'amount': 'Payment amount must be greater than zero.'
            })

        if self.receipt_id:
            existing_payments = Payment.objects.filter(
                receipt=self.receipt
            )

            if self.pk:
                existing_payments = existing_payments.exclude(
                    pk=self.pk
                )

            total_paid = sum(
                (payment.amount for payment in existing_payments),
                Decimal('0.00')
            )

            if total_paid + self.amount > self.receipt.total_amount:
                raise ValidationError({
                    'amount': (
                        'This payment exceeds the outstanding balance. '
                        f'Outstanding balance: '
                        f'{self.receipt.total_amount - total_paid:.2f}'
                    )
                })
    def save(self, *args, **kwargs):
        self.full_clean()
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.receipt.receipt_number} - {self.amount}"
