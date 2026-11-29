from django.urls import path

from complaints import views

urlpatterns = [
    path("", views.dashboard, name="dashboard"),
    path("complaints/<int:complaint_id>/edit/", views.edit_complaint, name="edit"),
    path("complaints/<int:complaint_id>/delete/", views.delete_complaint, name="delete"),
]
