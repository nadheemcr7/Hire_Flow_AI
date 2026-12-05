from django.contrib import admin
from django.urls import path
from accounts import views

urlpatterns = [path("admin/", admin.site.urls)]
for route, view in [
    ("health", views.health), ("session", views.session), ("register", views.register),
    ("login", views.sign_in), ("logout", views.sign_out), ("workspace/<str:role>", views.workspace),
]:
    urlpatterns.append(path(f"api/v1/{route}/", view))

from rest_framework.routers import SimpleRouter
from django.urls import include
from recruitment import views as hiring

from recruitment.matching_api import Runs, Results

router = SimpleRouter()
router.register("matching-runs", Runs, basename="matching-run")
router.register("matching-results", Results, basename="matching-result")
for name, resource in [("profile", hiring.Profiles), ("entries", hiring.Entries),
                       ("organizations", hiring.Organizations), ("jobs", hiring.Jobs),
                       ("versions", hiring.Versions), ("applications", hiring.Applications)]:
    router.register(name, resource, basename=name)
urlpatterns.append(path("api/v1/", include(router.urls)))
urlpatterns.append(path("api/v1/summary/", hiring.summary))

from research import views as research_views

urlpatterns += [
    path("research/",research_views.history,name="research-history"),
    path("research/<slug:run_id>/",research_views.detail,name="research-run"),
    path("research/<slug:run_id>/export/<str:kind>/",research_views.export,name="research-export"),
]
