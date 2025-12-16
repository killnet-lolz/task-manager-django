from datetime import date

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.core.paginator import Paginator
from django.http import HttpResponseNotAllowed
from django.shortcuts import get_object_or_404, redirect, render

from .forms import TaskForm
from .models import Task


def register(request):
    if request.user.is_authenticated:
        return redirect("task_list")

    if request.method == "POST":
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Аккаунт создан. Добро пожаловать!")
            return redirect("task_list")
        messages.error(request, "Проверьте форму регистрации.")
    else:
        form = UserCreationForm()

    return render(request, "auth/register.html", {"form": form})


@login_required
def task_list(request):
    today = date.today()

    # Базовый queryset (все задачи пользователя)
    base_qs = Task.objects.filter(owner=request.user)

    # Статистика (по всем задачам пользователя, не по фильтру)
    stats_total = base_qs.count()
    stats_done = base_qs.filter(status=Task.Status.DONE).count()
    stats_todo = base_qs.filter(status=Task.Status.TODO).count()
    stats_overdue = base_qs.filter(status=Task.Status.TODO, due_date__lt=today).count()

    # Фильтры
    qs = base_qs
    status = request.GET.get("status", "").strip()
    if status in (Task.Status.TODO, Task.Status.DONE):
        qs = qs.filter(status=status)

    q = request.GET.get("q", "").strip()
    if q:
        qs = qs.filter(title__icontains=q) | qs.filter(description__icontains=q)

    # Пагинация
    paginator = Paginator(qs, 10)  # 10 задач на страницу
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    # Для удобных ссылок пагинации (сохраняем фильтры/поиск, убираем только page)
    params = request.GET.copy()
    params.pop("page", None)
    qs_no_page = params.urlencode()

    return render(
        request,
        "tasks/task_list.html",
        {
            "today": today,
            "status": status,
            "q": q,
            "page_obj": page_obj,
            "qs_no_page": qs_no_page,
            "stats": {
                "total": stats_total,
                "done": stats_done,
                "todo": stats_todo,
                "overdue": stats_overdue,
            },
        },
    )


@login_required
def task_create(request):
    if request.method == "POST":
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.owner = request.user
            task.save()
            messages.success(request, "Задача создана.")
            return redirect("task_list")
        messages.error(request, "Задача не создана — проверьте поля ниже.")
    else:
        form = TaskForm()

    return render(request, "tasks/task_form.html", {"form": form, "title": "Создать задачу"})


@login_required
def task_edit(request, pk: int):
    task = get_object_or_404(Task, pk=pk, owner=request.user)

    if request.method == "POST":
        form = TaskForm(request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, "Задача обновлена.")
            return redirect("task_list")
        messages.error(request, "Не удалось сохранить — проверьте поля ниже.")
    else:
        form = TaskForm(instance=task)

    return render(request, "tasks/task_form.html", {"form": form, "title": "Редактировать задачу"})


@login_required
def task_toggle_status(request, pk: int):
    if request.method != "POST":
        return HttpResponseNotAllowed(["POST"])

    task = get_object_or_404(Task, pk=pk, owner=request.user)
    task.status = Task.Status.DONE if task.status == Task.Status.TODO else Task.Status.TODO
    task.save(update_fields=["status"])
    return redirect("task_list")


@login_required
def task_delete(request, pk: int):
    task = get_object_or_404(Task, pk=pk, owner=request.user)

    if request.method == "POST":
        task.delete()
        messages.success(request, "Задача удалена.")
        return redirect("task_list")

    return render(request, "tasks/task_confirm_delete.html", {"task": task})


@login_required
def about(request):
    return render(request, "pages/about.html")
