from django.contrib import admin
from django.urls import path
from test_app.views import (
    TaskListCreateView,
    TaskDetailView,
    SubTaskListCreateView,
    SubTaskDetailView,
    task_statistics_api,
    greetings
)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('greetings/', greetings, name='greetings'),

    # Эндпоинты для главных задач (Generic Views)
    path('api/tasks/', TaskListCreateView.as_view(), name='task-list-create'),
    path('api/tasks/<int:pk>/', TaskDetailView.as_view(), name='task-detail'),
    path('api/tasks/stats/', task_statistics_api, name='task-stats'),

    # Эндпоинты для подзадач (Generic Views)
    path('api/subtasks/', SubTaskListCreateView.as_view(), name='subtask-list-create'),
    path('api/subtasks/<int:pk>/', SubTaskDetailView.as_view(), name='subtask-detail'),
]