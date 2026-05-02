from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta
import random

from apps.accounts.models import User
from apps.projects.models import Project, ProjectMember
from apps.tasks.models import Task, Comment


class Command(BaseCommand):
    help = 'Seed database with demo data'

    def handle(self, *args, **kwargs):
        self.stdout.write('🌱 Seeding demo data...')

        # Create users
        admin = User.objects.create_user(
            username='admin', email='admin@taskforge.dev',
            password='admin123', first_name='Alex', last_name='Admin',
            role='admin', is_staff=True, is_superuser=True
        )
        member1 = User.objects.create_user(
            username='sarah', email='sarah@taskforge.dev',
            password='demo1234', first_name='Sarah', last_name='Chen', role='member'
        )
        member2 = User.objects.create_user(
            username='james', email='james@taskforge.dev',
            password='demo1234', first_name='James', last_name='Park', role='member'
        )
        member3 = User.objects.create_user(
            username='priya', email='priya@taskforge.dev',
            password='demo1234', first_name='Priya', last_name='Singh', role='member'
        )
        self.stdout.write('  ✓ Created 4 users')

        today = timezone.now().date()

        # Project 1: Active web app project
        p1 = Project.objects.create(
            name='E-Commerce Platform Redesign',
            description='Full redesign of the customer-facing storefront with modern UX patterns and improved mobile experience.',
            status='active', priority='high', owner=admin,
            start_date=today - timedelta(days=30),
            due_date=today + timedelta(days=45)
        )
        ProjectMember.objects.create(project=p1, user=admin, role='admin')
        ProjectMember.objects.create(project=p1, user=member1, role='member')
        ProjectMember.objects.create(project=p1, user=member2, role='member')

        # Project 2: Planning phase
        p2 = Project.objects.create(
            name='Mobile App v2.0',
            description='Next major version of the iOS and Android apps with new features and performance improvements.',
            status='planning', priority='critical', owner=member1,
            start_date=today + timedelta(days=7),
            due_date=today + timedelta(days=90)
        )
        ProjectMember.objects.create(project=p2, user=member1, role='admin')
        ProjectMember.objects.create(project=p2, user=admin, role='member')
        ProjectMember.objects.create(project=p2, user=member3, role='member')

        # Project 3: Completed
        p3 = Project.objects.create(
            name='API Integration Sprint',
            description='Integrate third-party payment gateway and shipping APIs.',
            status='completed', priority='high', owner=admin,
            start_date=today - timedelta(days=60),
            due_date=today - timedelta(days=10)
        )
        ProjectMember.objects.create(project=p3, user=admin, role='admin')
        ProjectMember.objects.create(project=p3, user=member2, role='member')
        ProjectMember.objects.create(project=p3, user=member3, role='member')

        # Project 4: On hold
        p4 = Project.objects.create(
            name='Internal Dashboard Revamp',
            description='Modernize the admin dashboard with real-time analytics and improved reporting tools.',
            status='on_hold', priority='medium', owner=member2,
            due_date=today + timedelta(days=120)
        )
        ProjectMember.objects.create(project=p4, user=member2, role='admin')
        ProjectMember.objects.create(project=p4, user=member1, role='viewer')

        self.stdout.write('  ✓ Created 4 projects')

        # Tasks for Project 1
        tasks_p1 = [
            ('UX Audit & Competitor Analysis', 'done', 'high', member1, today - timedelta(days=20)),
            ('Wireframes for Homepage', 'done', 'high', member1, today - timedelta(days=15)),
            ('Design System Setup', 'in_progress', 'high', member2, today + timedelta(days=5)),
            ('Product Listing Page', 'in_progress', 'medium', member1, today + timedelta(days=10)),
            ('Shopping Cart Redesign', 'todo', 'high', member2, today + timedelta(days=15)),
            ('Checkout Flow', 'todo', 'critical', member1, today + timedelta(days=25)),
            ('Mobile Responsive Testing', 'todo', 'medium', member2, today + timedelta(days=35)),
            ('Performance Optimization', 'todo', 'medium', None, today + timedelta(days=40)),
            ('Write E2E Tests', 'review', 'high', member2, today - timedelta(days=3)),  # overdue
            ('Update API Docs', 'todo', 'low', member1, today - timedelta(days=5)),  # overdue
        ]
        for title, status, priority, assignee, due in tasks_p1:
            Task.objects.create(
                title=title, project=p1, status=status, priority=priority,
                assignee=assignee, created_by=admin, due_date=due
            )

        # Tasks for Project 2
        tasks_p2 = [
            ('Define Feature Scope', 'done', 'high', member3, today - timedelta(days=5)),
            ('Technical Architecture Review', 'in_progress', 'critical', member1, today + timedelta(days=7)),
            ('UI/UX Mockups', 'todo', 'high', member3, today + timedelta(days=20)),
            ('Backend API Design', 'todo', 'high', admin, today + timedelta(days=15)),
            ('Set Up CI/CD Pipeline', 'todo', 'medium', admin, today + timedelta(days=30)),
        ]
        for title, status, priority, assignee, due in tasks_p2:
            Task.objects.create(
                title=title, project=p2, status=status, priority=priority,
                assignee=assignee, created_by=member1, due_date=due
            )

        # Tasks for Project 3 (all done)
        tasks_p3 = [
            ('Stripe Payment Integration', 'done', 'critical', member2, today - timedelta(days=30)),
            ('FedEx Shipping API', 'done', 'high', member3, today - timedelta(days=25)),
            ('Webhook Handlers', 'done', 'high', member2, today - timedelta(days=20)),
            ('Error Handling & Logging', 'done', 'medium', member3, today - timedelta(days=15)),
            ('Load Testing', 'done', 'high', admin, today - timedelta(days=12)),
        ]
        for title, status, priority, assignee, due in tasks_p3:
            Task.objects.create(
                title=title, project=p3, status=status, priority=priority,
                assignee=assignee, created_by=admin, due_date=due
            )

        # Tasks for Project 4
        tasks_p4 = [
            ('Analytics Requirements Gathering', 'done', 'medium', member2, today - timedelta(days=10)),
            ('Dashboard Layout Design', 'todo', 'medium', member1, today + timedelta(days=60)),
            ('Real-time Data Pipeline', 'todo', 'high', None, today + timedelta(days=90)),
        ]
        for title, status, priority, assignee, due in tasks_p4:
            Task.objects.create(
                title=title, project=p4, status=status, priority=priority,
                assignee=assignee, created_by=member2, due_date=due
            )

        self.stdout.write('  ✓ Created tasks')

        # Add some comments
        t = Task.objects.filter(project=p1).first()
        if t:
            Comment.objects.create(task=t, author=admin, content='Great work on this! Looks very clean and professional.')
            Comment.objects.create(task=t, author=member1, content='Thanks! I incorporated feedback from the last user testing session.')
            Comment.objects.create(task=t, author=member2, content='Should we also look at competitors in the EU market?')

        self.stdout.write('')
        self.stdout.write(self.style.SUCCESS('✅ Demo data seeded successfully!'))
        self.stdout.write('')
        self.stdout.write('📋 Login credentials:')
        self.stdout.write('  Admin:   admin@taskforge.dev  / admin123')
        self.stdout.write('  Member:  sarah@taskforge.dev  / demo1234')
        self.stdout.write('  Member:  james@taskforge.dev  / demo1234')
        self.stdout.write('  Member:  priya@taskforge.dev  / demo1234')
