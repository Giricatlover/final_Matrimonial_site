from django.contrib import admin
from .models import SubscriptionPlan, UserSubscription, PaymentLog

from django.utils.html import format_html

@admin.register(SubscriptionPlan)
class SubscriptionPlanAdmin(admin.ModelAdmin):
    list_display = ("name", "price_inr", "duration_days")
    search_fields = ("name",)
    ordering = ("price_inr",)


@admin.register(UserSubscription)
class UserSubscriptionAdmin(admin.ModelAdmin):
    list_display = ("user", "plan", "start_at", "end_at", "is_active")
    list_filter = ("is_active", "plan")
    search_fields = ("user__username", "plan__name")
    autocomplete_fields = ("user", "plan")
    date_hierarchy = "start_at"
    readonly_fields = ("end_at",)

    def colored_status(self, obj):
        color = "green" if obj.is_active else "red"
        return format_html('<b style="color:{};">{}</b>', color, "Active" if obj.is_active else "Expired")
    colored_status.admin_order_field = "is_active"
    colored_status.short_description = "Status"


@admin.register(PaymentLog)
class PaymentLogAdmin(admin.ModelAdmin):
    list_display = ("user", "provider", "amount", "status", "created_at")
    list_filter = ("provider", "status", "created_at")
    search_fields = ("user__username", "provider")
    autocomplete_fields = ("user",)
    date_hierarchy = "created_at"
    ordering = ("-created_at",)

