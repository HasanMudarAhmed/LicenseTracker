from django.shortcuts import render, redirect, get_object_or_404  # + get_object_or_404
from django.urls import reverse                                  # + reverse
from django.db.models import Q
from django.http import HttpResponse
import csv

from .forms import LicenseForm
from .models import License


def license_update(request, pk):
    lic = get_object_or_404(License, pk=pk)
    if request.method == "POST":
        form = LicenseForm(request.POST, instance=lic)
        if form.is_valid():
            form.save()

        # build redirect URL safely
        next_params = request.POST.get("next", "")
        base_url = reverse("license_list")
        if next_params.startswith("?"):
            return redirect(f"{base_url}{next_params}")
        elif next_params:
            return redirect(f"{base_url}?{next_params}")
        else:
            return redirect(base_url)

    return redirect("license_list")


def license_create(request):
    if request.method == "POST":
        form = LicenseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("license_list")
    else:
        form = LicenseForm()
    return render(request, "licenses/add.html", {"form": form})


def license_list(request):
    # --- read query params ---
    q = (request.GET.get("q") or "").strip()
    status = (request.GET.get("status") or "").lower()     # active|expiring|expired|"" (all)
    sort = (request.GET.get("sort") or "end_date").lower() # name|start_date|end_date|seats|status
    export = (request.GET.get("export") or "").lower()     # "csv" to download

    # --- base queryset ---
    qs = License.objects.all()

    # search (DB-side)
    if q:
        qs = qs.filter(Q(name__icontains=q) | Q(details__icontains=q))

    # we need Python objects for status/property-based filters/sorts
    licenses = list(qs)

    # status filter (Python-side because .status is a @property)
    if status in {"active", "expiring", "expired"}:
        licenses = [lic for lic in licenses if lic.status == status]

    # sorting
    if sort == "name":
        licenses.sort(key=lambda l: (l.name or "").lower())
    elif sort == "start_date":
        licenses.sort(key=lambda l: l.start_date)
    elif sort == "end_date":
        licenses.sort(key=lambda l: l.end_date)
    elif sort == "seats":
        licenses.sort(key=lambda l: l.seats_total, reverse=True)
    elif sort == "status":
        order = {"active": 1, "expiring": 2, "expired": 3}
        licenses.sort(key=lambda l: (order.get(l.status, 99), l.end_date))
    else:
        # default fallback
        licenses.sort(key=lambda l: l.end_date)

    # stats (overall, not just filtered)
    all_qs = License.objects.all()
    stats = {
        "total": all_qs.count(),
        "active": sum(1 for l in all_qs if l.status == "active"),
        "expiring": sum(1 for l in all_qs if l.status == "expiring"),
        "expired": sum(1 for l in all_qs if l.status == "expired"),
    }

    # export CSV of the *current view*
    if export == "csv":
        resp = HttpResponse(content_type="text/csv")
        resp["Content-Disposition"] = 'attachment; filename="licenses.csv"'
        w = csv.writer(resp)
        w.writerow(["Name", "Start date", "End date", "Seats", "Status", "Days to expiry"])
        for lic in licenses:
            w.writerow([lic.name, lic.start_date, lic.end_date, lic.seats_total, lic.status, lic.days_to_expiry])
        return resp

    ctx = {
        "licenses": licenses,
        "stats": stats,
        "current": {"q": q, "status": status, "sort": sort},
    }
    return render(request, "licenses/list.html", ctx)
