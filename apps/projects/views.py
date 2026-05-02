from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Count
from .models import Project, ProjectMember
from .forms import ProjectForm, AddMemberForm
from apps.tasks.models import Task
from apps.tasks.models import Task


def can_manage_project(user, project):
    """Check if user can manage (edit/delete) a project."""
    if user.is_admin or project.owner == user:
        return True
    membership = ProjectMember.objects.filter(project=project, user=user, role='admin').first()
    return membership is not None


def get_user_projects(user):
    """Get all projects a user has access to."""
    if user.is_admin:
        return Project.objects.all()
    return Project.objects.filter(Q(owner=user) | Q(members=user)).distinct()


@login_required
def dashboard_view(request):
    user = request.user
    projects = get_user_projects(user)

    # Task stats
    user_tasks = Task.objects.filter(assignee=user)
    today = timezone.now().date()

    stats = {
        'total_projects': projects.count(),
        'active_projects': projects.filter(status='active').count(),
        'total_tasks': user_tasks.count(),
        'completed_tasks': user_tasks.filter(status='done').count(),
        'overdue_tasks': user_tasks.filter(due_date__lt=today).exclude(status='done').count(),
        'in_progress_tasks': user_tasks.filter(status='in_progress').count(),
    }

    recent_projects = projects.order_by('-updated_at')[:5]
    my_tasks = user_tasks.exclude(status='done').order_by('due_date')[:8]
    overdue_tasks = user_tasks.filter(due_date__lt=today).exclude(status='done').order_by('due_date')[:5]

    context = {
        'stats': stats,
        'recent_projects': recent_projects,
        'my_tasks': my_tasks,
        'overdue_tasks': overdue_tasks,
        'today': today,
    }
    return render(request, 'dashboard/dashboard.html', context)


@login_required
def project_list_view(request):
    projects = get_user_projects(request.user)

    # Filters
    status_filter = request.GET.get('status', '')
    priority_filter = request.GET.get('priority', '')
    search_query = request.GET.get('q', '')

    if status_filter:
        projects = projects.filter(status=status_filter)
    if priority_filter:
        projects = projects.filter(priority=priority_filter)
    if search_query:
        projects = projects.filter(Q(name__icontains=search_query) | Q(description__icontains=search_query))

    context = {
        'projects': projects.order_by('-created_at'),
        'status_choices': Project.STATUS_CHOICES,
        'priority_choices': Project.PRIORITY_CHOICES,
        'current_status': status_filter,
        'current_priority': priority_filter,
        'search_query': search_query,
    }
    return render(request, 'projects/project_list.html', context)


@login_required
def project_create_view(request):
    if request.method == 'POST':
        form = ProjectForm(request.POST)
        if form.is_valid():
            project = form.save(commit=False)
            project.owner = request.user
            project.save()
            # Add owner as admin member
            ProjectMember.objects.create(project=project, user=request.user, role='admin')
            messages.success(request, f'Project "{project.name}" created successfully!')
            return redirect('project_detail', pk=project.pk)
    else:
        form = ProjectForm()
    return render(request, 'projects/project_form.html', {'form': form, 'title': 'New Project'})


@login_required
def project_detail_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    # Check access
    user_projects = get_user_projects(request.user)
    if project not in user_projects:
        messages.error(request, 'You do not have access to this project.')
        return redirect('project_list')

    tasks = project.tasks.all().order_by('status', 'due_date')
    members = ProjectMember.objects.filter(project=project).select_related('user')
    add_member_form = AddMemberForm()

    # Task stats
    total = tasks.count()
    done = tasks.filter(status='done').count()
    in_progress = tasks.filter(status='in_progress').count()
    todo = tasks.filter(status='todo').count()
    today = timezone.now().date()
    overdue = tasks.filter(due_date__lt=today).exclude(status='done').count()

    context = {
        'project': project,
        'tasks': tasks,
        'status_choices': Task.STATUS_CHOICES,
        'members': members,
        'add_member_form': add_member_form,
        'can_manage': can_manage_project(request.user, project),
        'stats': {'total': total, 'done': done, 'in_progress': in_progress, 'todo': todo, 'overdue': overdue},
        'today': today,
    }
    return render(request, 'projects/project_detail.html', context)


@login_required
def project_edit_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        messages.error(request, 'You do not have permission to edit this project.')
        return redirect('project_detail', pk=pk)

    if request.method == 'POST':
        form = ProjectForm(request.POST, instance=project)
        if form.is_valid():
            form.save()
            messages.success(request, 'Project updated successfully!')
            return redirect('project_detail', pk=pk)
    else:
        form = ProjectForm(instance=project)
    return render(request, 'projects/project_form.html', {'form': form, 'project': project, 'title': 'Edit Project'})


@login_required
def project_delete_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        messages.error(request, 'You do not have permission to delete this project.')
        return redirect('project_detail', pk=pk)

    if request.method == 'POST':
        name = project.name
        project.delete()
        messages.success(request, f'Project "{name}" deleted.')
        return redirect('project_list')
    return render(request, 'projects/project_confirm_delete.html', {'project': project})


@login_required
def add_member_view(request, pk):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        messages.error(request, 'Permission denied.')
        return redirect('project_detail', pk=pk)

    if request.method == 'POST':
        form = AddMemberForm(request.POST)
        if form.is_valid():
            user = form.cleaned_data['email']
            role = form.cleaned_data['role']
            membership, created = ProjectMember.objects.get_or_create(
                project=project, user=user,
                defaults={'role': role}
            )
            if created:
                messages.success(request, f'{user.display_name} added to project.')
            else:
                membership.role = role
                membership.save()
                messages.info(request, f'{user.display_name} role updated.')
    return redirect('project_detail', pk=pk)


@login_required
def remove_member_view(request, pk, user_id):
    project = get_object_or_404(Project, pk=pk)
    if not can_manage_project(request.user, project):
        messages.error(request, 'Permission denied.')
        return redirect('project_detail', pk=pk)

    if request.method == 'POST':
        ProjectMember.objects.filter(project=project, user_id=user_id).delete()
        messages.success(request, 'Member removed from project.')
    return redirect('project_detail', pk=pk)
