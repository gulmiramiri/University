from django.db.models import Count, Q
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from .forms import ComplaintForm
from .models import Complaint


def render_dashboard(request, form, editing=None):
    # Count all saved records before applying the search to the table.
    counts = Complaint.objects.aggregate(
        total=Count("id"),
        pending=Count("id", filter=Q(status=Complaint.Status.PENDING)),
        in_progress=Count("id", filter=Q(status=Complaint.Status.IN_PROGRESS)),
        resolved=Count("id", filter=Q(status=Complaint.Status.RESOLVED)),
    )
    search = request.GET.get("q", "").strip()
    complaints = Complaint.objects.all()
    if search:
        complaints = complaints.filter(
            Q(name__icontains=search) | Q(phone__icontains=search)
            | Q(subject__icontains=search) | Q(status__icontains=search)
        )
    return render(request, "complaints/dashboard.html", {
        "form": form,
        "editing": editing,
        "counts": counts,
        "complaints": complaints,
        "search": search,
    })


@require_http_methods(["GET", "POST"])
def dashboard(request):
    form = ComplaintForm(request.POST if request.method == "POST" else None)
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("dashboard")
    return render_dashboard(request, form)


@require_http_methods(["GET", "POST"])
def edit_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, pk=complaint_id)
    form = ComplaintForm(
        request.POST if request.method == "POST" else None, instance=complaint
    )
    if request.method == "POST" and form.is_valid():
        form.save()
        return redirect("dashboard")
    return render_dashboard(request, form, editing=complaint)


@require_http_methods(["GET", "POST"])
def delete_complaint(request, complaint_id):
    complaint = get_object_or_404(Complaint, pk=complaint_id)
    # Only the confirmation form sends a POST and removes the record.
    if request.method == "POST":
        complaint.delete()
        return redirect("dashboard")
    return render(request, "complaints/delete.html", {"complaint": complaint})
