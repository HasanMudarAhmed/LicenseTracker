from django.db import models
from datetime import date, timedelta

class License(models.Model):
    name = models.CharField(max_length=150)
    start_date = models.DateField()
    end_date = models.DateField()
    details = models.TextField(blank=True)
    seats_total = models.PositiveIntegerField(default=1)
    # optional in forms; DB can store NULL but we default to 0 in the form
    seats_used = models.PositiveIntegerField(default=0, blank=True, null=True)

    def __str__(self):
        return self.name

    @property
    def seats_available(self):
        return max((self.seats_total or 0) - (self.seats_used or 0), 0)

    @property
    def days_to_expiry(self):
        return (self.end_date - date.today()).days

    @property
    def status(self):
        today = date.today()
        if self.end_date < today:
            return "expired"
        if self.end_date <= today + timedelta(days=30):
            return "expiring"
        return "active"
