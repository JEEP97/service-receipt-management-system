
from django.db import models
from django.core.exceptions import ValidationError

class Service(models.Model):

    name = models.CharField(max_length=150)

    description = models.TextField(blank=True, null=True)

    price = models.DecimalField(
        max_digits=12,
        decimal_places=2
    )

    currency = models.CharField(
        max_length=3,
        default='GHS'
    )

    is_active = models.BooleanField(default=True)

    date_created = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name

    def clean(self):
        if self.pk:
            original = Service.objects.get(pk=self.pk)

        if self.currency != original.currency:
            if self.receiptitem_set.exists():
                raise ValidationError({
                    'currency': (
                        'You cannot change the currency of a service '
                        'that has already been used in a receipt.'
                    )
                })


def save(self, *args, **kwargs):
    self.full_clean()
    super().save(*args, **kwargs)

