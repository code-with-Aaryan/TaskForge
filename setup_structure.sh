#!/bin/bash
mkdir -p taskmanager/{settings,templates/{registration,dashboard,projects,tasks,partials},static/{css,js,img}}
mkdir -p apps/{accounts,projects,tasks,api}
touch apps/__init__.py apps/accounts/__init__.py apps/projects/__init__.py apps/tasks/__init__.py apps/api/__init__.py
