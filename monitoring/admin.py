from django.contrib import admin

from .models import Device, DeviceMessage, Port, StatusChange


class PortInline(admin.TabularInline):
    model = Port
    extra = 1
    fields = ["number", "label", "is_open", "last_checked_at"]
    readonly_fields = ["is_open", "last_checked_at"]


@admin.register(Device)
class DeviceAdmin(admin.ModelAdmin):
    list_display = ["name", "kind", "ip_address", "personality", "status", "last_checked_at"]
    list_filter = ["kind", "status", "personality"]
    search_fields = ["name", "ip_address"]
    readonly_fields = [
        "status",
        "consecutive_failures",
        "last_checked_at",
        "last_seen_at",
        "last_latency_ms",
    ]
    inlines = [PortInline]


@admin.register(StatusChange)
class StatusChangeAdmin(admin.ModelAdmin):
    list_display = ["changed_at", "device", "old_status", "new_status"]
    list_filter = ["new_status", "device"]
    list_select_related = ["device"]
    date_hierarchy = "changed_at"

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(DeviceMessage)
class DeviceMessageAdmin(admin.ModelAdmin):
    list_display = ["created_at", "device", "text"]
    list_filter = ["device"]
    list_select_related = ["device"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False
