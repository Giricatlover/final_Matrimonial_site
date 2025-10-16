from django.contrib import admin
from .models import Message


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ("sender", "receiver", "short_text", "created_at")
    search_fields = ("sender__username", "receiver__username", "text")
    autocomplete_fields = ("sender", "receiver")
    date_hierarchy = "created_at"
    ordering = ("-created_at",)

    def short_text(self, obj):
        return (obj.text[:40] + "…") if len(obj.text) > 40 else obj.text
    short_text.short_description = "Message"

