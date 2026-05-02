from django import template
from apps.tasks.models import Task

register = template.Library()

@register.simple_tag
def task_status_choices():
    return Task.STATUS_CHOICES
