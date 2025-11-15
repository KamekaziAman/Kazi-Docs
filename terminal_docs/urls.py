"""
URL configuration for terminal_docs project.
"""
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('', include('docs.urls')),
]

