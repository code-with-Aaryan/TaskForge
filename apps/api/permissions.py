from rest_framework.permissions import BasePermission, SAFE_METHODS
from apps.projects.models import ProjectMember


class IsAdminUser(BasePermission):
    """Allow access only to admin users."""
    def has_permission(self, request, view):
        return request.user.is_authenticated and request.user.is_admin


class IsProjectMember(BasePermission):
    """Allow access to project members."""
    def has_object_permission(self, request, view, obj):
        from apps.projects.models import Project
        if isinstance(obj, Project):
            project = obj
        else:
            project = obj.project

        if request.user.is_admin or project.owner == request.user:
            return True
        return ProjectMember.objects.filter(project=project, user=request.user).exists()


class IsProjectAdmin(BasePermission):
    """Allow write access only to project admins/owners."""
    def has_object_permission(self, request, view, obj):
        if request.method in SAFE_METHODS:
            return IsProjectMember().has_object_permission(request, view, obj)

        from apps.projects.models import Project
        if isinstance(obj, Project):
            project = obj
        else:
            project = obj.project

        if request.user.is_admin or project.owner == request.user:
            return True
        return ProjectMember.objects.filter(project=project, user=request.user, role='admin').exists()
