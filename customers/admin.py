
from django.contrib import admin
from .models import Customer


@admin.register(Customer)
class CustomerAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'first_name',
        'last_name',
        'phone_number',
        'email',
        'date_created',
    )

    search_fields = (
        'first_name',
        'last_name',
        'phone_number',
        'email',
    )

    list_filter = ('date_created',)

    ordering = ('-date_created',)
