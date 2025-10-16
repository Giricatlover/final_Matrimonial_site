from django.contrib import admin
from .models import Like, Shortlist, ConnectionRequest


@admin.register(Like)
class LikeAdmin(admin.ModelAdmin):
    list_display = ("user", "target_profile", "created_at")
    search_fields = ("user__username", "target_profile__user__username")
    autocomplete_fields = ("user", "target_profile")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)


@admin.register(Shortlist)
class ShortlistAdmin(admin.ModelAdmin):
    list_display = ("user", "target_profile", "created_at")
    search_fields = ("user__username", "target_profile__user__username")
    autocomplete_fields = ("user", "target_profile")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)



@admin.register(ConnectionRequest)
class ConnectionRequestAdmin(admin.ModelAdmin):
    list_display = ("sender", "receiver", "status", "created_at")
    list_filter = ("status", "created_at")
    search_fields = ("sender__username", "receiver__username")

    actions = ["mark_as_accepted", "mark_as_declined"]

    @admin.action(description="✅ Mark selected requests as Accepted")
    def mark_as_accepted(self, request, queryset):
        queryset.update(status="accepted")

    @admin.action(description="❌ Mark selected requests as Declined")
    def mark_as_declined(self, request, queryset):
        queryset.update(status="declined")
