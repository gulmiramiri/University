from django.db import models


class Complaint(models.Model):
    class Status(models.TextChoices):
        PENDING = "Pending", "Pending"
        IN_PROGRESS = "In Progress", "In Progress"
        RESOLVED = "Resolved", "Resolved"

    name = models.CharField(max_length=200)
    phone = models.CharField(max_length=40)
    subject = models.CharField(max_length=200)
    description = models.TextField()
    assigned_to = models.CharField("Assigned to", max_length=200, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.PENDING
    )
    resolution_notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        db_table = "complaints"
        ordering = ["-id"]
        constraints = [
            models.CheckConstraint(
                condition=models.Q(status__in=["Pending", "In Progress", "Resolved"]),
                name="complaints_valid_status",
            ),
        ]
