
from django.contrib import admin
from .models import Service


@admin.register(Service)
class ServiceAdmin(admin.ModelAdmin):

    list_display = (
        'id',
        'name',
        'price',
        'currency',
        'is_active',
        'date_created',
    )

    search_fields = (
        'name',
        'description',
    )

    list_filter = (
        'currency',
        'is_active',
        'date_created',
    )

    ordering = ('name',)
