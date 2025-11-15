from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("about/", views.about, name="about"),
    path("login/", views.login_view, name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),
    path("command/create/", views.command_create, name="command_create"),
    path("category/create/", views.create_category, name="create_category"),
    path("category/<int:pk>/delete/", views.delete_category, name="delete_category"),
    path("command/<slug:slug>/", views.command_detail, name="command_detail"),
    path("command/<slug:slug>/edit/", views.command_edit, name="command_edit"),
    path("command/<slug:slug>/delete/", views.command_delete, name="command_delete"),
]
