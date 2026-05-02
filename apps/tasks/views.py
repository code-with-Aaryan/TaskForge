from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q
from .models import Task, Comment
from .forms import TaskForm, CommentForm
from apps.projects.models import Project
from apps.projects.views import get_user_projects, can_manage_project


def can_edit_task(user, task):
    """Check if user can edit a task."""
    if user.is_admin or task.created_by == user or task.assignee == user:
        return True
    return can_manage_project(user, task.project)


@login_required
def task_list_view(request):
    """My Tasks view - all tasks assigned to user."""
    user = request.user
    tasks = Task.objects.filter(assignee=user).select_related('project', 'created_by')
    today = timezone.now().date()

    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    search_q = request.GET.get('q', '')

    if status_filter:
        tasks = tasks.filter(status=status_filter)
    if priority_filter:
        tasks = tasks.filter(priority=priority_filter)
    if search_q:
        tasks = tasks.filter(Q(title__icontains=search_q) | Q(description__icontains=search_q))

    context = {
        'tasks': tasks.order_by('due_date', '-priority'),
        'status_choices': Task.STATUS_CHOICES,
        'priority_choices': Task.PRIORITY_CHOICES,
        'current_status': status_filter,
        'current_priority': priority_filter,
        'search_query': search_q,
        'today': today,
    }
    return render(request, 'tasks/task_list.html', context)


@login_required
def task_create_view(request, project_pk):
    project = get_object_or_404(Project, pk=project_pk)
    user_projects = get_user_projects(request.user)
    if project not in user_projects:
        messages.error(request, 'Access denied.')
        return redirect('project_list')

    if request.method == 'POST':
        form = TaskForm(project, request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.project = project
            task.created_by = request.user
            task.save()
            messages.success(request, f'Task "{task.title}" created!')
            return redirect('project_detail', pk=project_pk)
    else:
        form = TaskForm(project)

    return render(request, 'tasks/task_form.html', {
        'form': form, 'project': project, 'title': 'New Task'
    })


@login_required
def task_detail_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    user_projects = get_user_projects(request.user)
    if task.project not in user_projects:
        messages.error(request, 'Access denied.')
        return redirect('task_list')

    comments = task.comments.select_related('author').all()
    comment_form = CommentForm()

    if request.method == 'POST':
        comment_form = CommentForm(request.POST)
        if comment_form.is_valid():
            comment = comment_form.save(commit=False)
            comment.task = task
            comment.author = request.user
            comment.save()
            messages.success(request, 'Comment added.')
            return redirect('task_detail', pk=pk)

    context = {
        'task': task,
        'comments': comments,
        'comment_form': comment_form,
        'can_edit': can_edit_task(request.user, task),
        'today': timezone.now().date(),
    }
    return render(request, 'tasks/task_detail.html', context)


@login_required
def task_edit_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not can_edit_task(request.user, task):
        messages.error(request, 'Permission denied.')
        return redirect('task_detail', pk=pk)

    if request.method == 'POST':
        form = TaskForm(task.project, request.POST, instance=task)
        if form.is_valid():
            form.save()
            messages.success(request, 'Task updated!')
            return redirect('task_detail', pk=pk)
    else:
        form = TaskForm(task.project, instance=task)

    return render(request, 'tasks/task_form.html', {
        'form': form, 'task': task, 'project': task.project, 'title': 'Edit Task'
    })


@login_required
def task_delete_view(request, pk):
    task = get_object_or_404(Task, pk=pk)
    if not can_edit_task(request.user, task):
        messages.error(request, 'Permission denied.')
        return redirect('task_detail', pk=pk)

    project_pk = task.project.pk
    if request.method == 'POST':
        task.delete()
        messages.success(request, 'Task deleted.')
        return redirect('project_detail', pk=project_pk)
    return render(request, 'tasks/task_confirm_delete.html', {'task': task})


@login_required
def task_status_update_view(request, pk):
    """Quick status update via AJAX or form POST."""
    task = get_object_or_404(Task, pk=pk)
    if not can_edit_task(request.user, task):
        messages.error(request, 'Permission denied.')
        return redirect('task_detail', pk=pk)

    if request.method == 'POST':
        new_status = request.POST.get('status')
        if new_status in dict(Task.STATUS_CHOICES):
            task.status = new_status
            task.save()
            messages.success(request, f'Task status updated to {task.get_status_display()}.')

    next_url = request.POST.get('next', request.META.get('HTTP_REFERER', '/'))
    return redirect(next_url)
