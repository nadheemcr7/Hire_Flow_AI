from django.contrib import admin
from django.urls import path
from accounts import views

urlpatterns = [path("admin/", admin.site.urls)]
for route, view in [
    ("health", views.health), ("session", views.session), ("register", views.register),
    ("login", views.sign_in), ("logout", views.sign_out), ("workspace/<str:role>", views.workspace),
]:
    urlpatterns.append(path(f"api/v1/{route}/", view))
