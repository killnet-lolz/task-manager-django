from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    path("register/", views.register, name="register"),

    path("login/", auth_views.LoginView.as_view(template_name="auth/login.html"), name="login"),
    path("logout/", auth_views.LogoutView.as_view(), name="logout"),

    path("", views.task_list, name="task_list"),
    path("create/", views.task_create, name="task_create"),
    path("<int:pk>/edit/", views.task_edit, name="task_edit"),
    path("<int:pk>/toggle/", views.task_toggle_status, name="task_toggle"),
    path("<int:pk>/delete/", views.task_delete, name="task_delete"),

    path("about/", views.about, name="about"),
]
