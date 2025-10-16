from django.contrib import admin
from django.utils.html import format_html
from .models import Profile, Photo

from django import forms

from multiupload.fields import MultiFileField

class PhotoForm(forms.ModelForm):
    images = MultiFileField(min_num=1, max_num=10, max_file_size=1024*1024*5)  # up to 10 images, 5MB each

    class Meta:
        model = Photo
        fields = "__all__"



# --- Inline photos ---
class PhotoInline(admin.TabularInline):
    model = Photo                # <-- THIS is required
    form = PhotoForm
    extra = 0
    readonly_fields = ("preview",)
    
    
    def preview(self, obj):
        if getattr(obj, "image", None):
            return format_html('<img src="{}" style="height:80px; border-radius:4px;" />', obj.image.url)
        return "—"
    preview.short_description = "Preview"

# --- Bulk action ---
@admin.action(description="Mark selected profiles as approved")
def approve_profiles(modeladmin, request, queryset):
    queryset.update(is_approved=True)

# --- Profile admin (replace your old one with this) ---
@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    list_display = (
        "user", "age", "gender", "marital_status", "religion", "caste",
        "city", "state", "country", "education", "occupation",
        "income", "is_approved", "created_at"
    )
    list_filter = ("gender", "marital_status", "religion", "caste", "city", "state", "country", "is_approved")
    search_fields = ("user__username", "user__email", "city", "state", "country", "occupation", "education")
    ordering = ("-created_at",)
    inlines = [PhotoInline]
    actions = [approve_profiles]   # keep your custom action
    readonly_fields = ("created_at", "updated_at")

    fieldsets = (
        ("👤 Personal Info", {
            "fields": ("user", "age", "gender", "marital_status", "religion", "caste", "mother_tongue")
        }),
        ("📍 Location", {
            "fields": ("city", "state", "country")
        }),
        ("🎓 Education & Work", {
            "fields": ("education", "occupation", "income", "lifestyle")
        }),
        ("📏 Physical", {
            "fields": ("height",)
        }),
        ("✅ Status", {
            "fields": ("is_approved", "created_at", "updated_at")
        }),
    )

    def get_actions(self, request):
        actions = super().get_actions(request)
        if "delete_selected" not in actions:
            from django.contrib.admin.actions import delete_selected
            actions["delete_selected"] = (
                delete_selected,
                "delete_selected",
                "Delete selected profiles"
            )
        return actions


# --- Photo admin ---
@admin.register(Photo)
class PhotoAdmin(admin.ModelAdmin):
    list_display = ("profile", "privacy", "created_at", "thumbnail")
    list_filter = ("privacy", "created_at")
    search_fields = ("profile__user__username",)

    def thumbnail(self, obj):
        if getattr(obj, "image", None):
            return format_html('<img src="{}" style="height:60px;" />', obj.image.url)
        return "—"
    thumbnail.short_description = "Image"

# ✅ Double guarantee Profile is registered
if not admin.site.is_registered(Profile):
    admin.site.register(Profile, ProfileAdmin)