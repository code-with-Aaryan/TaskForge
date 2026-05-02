# TaskForge – Team Task Manager

TaskForge is a simple and practical team task management web application built with Django. It helps teams organize projects, assign tasks, track progress, and manage members from one place.

The main goal of this project was to build a real-world full-stack application with authentication, role-based access, REST APIs, and a clean user interface.

:contentReference[oaicite:0]{index=0}

---

# Features

## User Authentication
- User signup and login system  
- Secure logout  
- Role-based access (Admin / Member)  
- User profile support  

## Project Management
- Create, edit, and delete projects  
- Set project status and priority  
- Start date and due date support  
- Progress tracking using tasks completed  
- Search and filter projects  

# Team Management
- Add team members to projects  
- Remove members when needed  
- Different project roles:
  - Admin
  - Member
  - Viewer

# Task Management
- Create tasks inside projects  
- Assign tasks to members  
- Set priority and due dates  
- Update task status:
  - To Do
  - In Progress
  - In Review
  - Done

# Dashboard
- Total projects  
- Total tasks  
- Completed tasks  
- Overdue tasks  
- Recent activity  

# Comments
- Users can comment on tasks  
- Timestamp and author details included  

# REST API
TaskForge also includes REST APIs for frontend or mobile integration using JWT authentication.

:contentReference[oaicite:1]{index=1}

-----------------------------------------

## Tech Stack

| Layer | Technology |
|------|------------|
| Backend | Python, Django |
| API | Django REST Framework |
| Authentication | JWT |
| Database | SQLite / PostgreSQL |
| Frontend | HTML, CSS, JavaScript |
| Deployment | Railway |

---

#Installation

# 1. Clone Repository

```bash
git clone https://github.com/yourusername/taskforge.git
cd taskforge