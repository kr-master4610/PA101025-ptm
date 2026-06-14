from rest_framework.generics import ListCreateAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from rest_framework.filters import SearchFilter, OrderingFilter
from django_filters.rest_framework import DjangoFilterBackend
from django.utils import timezone
from django.db.models import Count
from django.http import HttpResponse

from test_app.models import Task, SubTask
from test_app.serializers import TaskSerializer, SubTaskSerializer, SubTaskCreateSerializer
from rest_framework.pagination import PageNumberPagination


#  пагинация по 5 элементов на страницу (из ДЗ 14)
class SubTaskPagination(PageNumberPagination):
    page_size = 5



# ЗАДАНИЕ 1: Generic Views для Главных Задач (Tasks) (попытка 12)


class TaskListCreateView(ListCreateAPIView):
    """Эндпоинт для создания и получения списка главных задач"""
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    # бэкенды для фильтрации, поиска и сортировки
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

    filterset_fields = ['status', 'deadline']  # Фильтрация по статусу и дедлайну
    search_fields = ['title', 'description']  # Поиск по названию и описанию

    # сортировка по 'deadline' или 'id'
    ordering_fields = ['deadline', 'id']
    ordering = ['id']


class TaskDetailView(RetrieveUpdateDestroyAPIView):
    """Эндпоинт для получения, изменения (PUT/PATCH) и удаления (DELETE) конкретной задачи"""
    queryset = Task.objects.all()
    serializer_class = TaskSerializer



# ЗАДАНИЕ 2: Generic Views для Подзадач (SubTasks)


class SubTaskListCreateView(ListCreateAPIView):
    """Эндпоинт для создания и получения списка подзадач"""
    queryset = SubTask.objects.all()
    pagination_class = SubTaskPagination  # Ограничение по 5 объектов на страницу

    # Бэкенды фильтрации, поиска и сортировки
    filter_backends = [DjangoFilterBackend, SearchFilter, OrderingFilter]

    filterset_fields = ['status', 'deadline']  # Фильтрация по статусу и дедлайну
    search_fields = ['title', 'description']  # Поиск по названию и описанию
    ordering_fields = ['created_at']  # У подзадач поле created_at есть!
    ordering = ['-created_at']  # Сортировка по умолчанию (от новых к старым)

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return SubTaskCreateSerializer
        return SubTaskSerializer


class SubTaskDetailView(RetrieveUpdateDestroyAPIView):
    """Эндпоинт для получения, изменения и удаления конкретной подзадачи"""
    queryset = SubTask.objects.all()
    serializer_class = SubTaskSerializer


# Эндпоинты статистики и приветствия

@api_view(['GET'])
def task_statistics_api(request):
    total_tasks = Task.objects.count()
    status_counts = Task.objects.values('status').annotate(count=Count('id'))
    stats_by_status = {item['status']: item['count'] for item in status_counts}
    overdue_tasks = Task.objects.filter(deadline__lt=timezone.now().date()).exclude(status__iexact='done').count()
    return Response({'total_tasks': total_tasks, 'stats_by_status': stats_by_status, 'overdue_tasks': overdue_tasks})


def greetings(request):
    return HttpResponse("Hello! Server is working properly.")