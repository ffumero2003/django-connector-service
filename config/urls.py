from django.contrib import admin
from django.urls import path, include   # add `include`

urlpatterns = [
    path("admin/", admin.site.urls),
    # Anything starting with "api/" is handed to the proxy app's router.
    # `include` = "mount this blueprint here." So the full path becomes
    # /api/ + github/<username>/  =  /api/github/<username>/
    path("api/", include("proxy.urls")),
]