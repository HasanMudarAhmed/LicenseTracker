from django.contrib import admin
from .models import License

@admin.register(License)
class LicenseAdmin(admin.ModelAdmin):
    list_display = ("name", "start_date", "end_date","seats_used" ,"seats_total", "details")  # add details here
    search_fields = ("name", "details")   # optional: allow searching details
    list_filter = ("start_date", "end_date")  # optional