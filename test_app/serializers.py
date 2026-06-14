from rest_framework import serializers
from test_app.models import Task, SubTask
from django.utils import timezone

# Временная заглушка-запасной вариант для Category, пока не применились миграции.
# Если модель Category уже написана в models.py, Django её импортирует.
try:
    from test_app.models import Category
except ImportError:
    Category = None


# === СТАРАЯ ДЗ 12: Базовый сериализатор для Задач ===
class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'deadline']


# === НОВАЯ ДЗ 13: Базовый сериализатор для подзадач ===
class SubTaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = SubTask
        fields = ['id', 'task', 'title', 'description', 'status', 'deadline']


# === ЗАДАНИЕ 1: Переопределение полей сериализатора ===
class SubTaskCreateSerializer(serializers.ModelSerializer):
    created_at = serializers.DateTimeField(read_only=True, required=False)

    class Meta:
        model = SubTask
        fields = ['id', 'task', 'title', 'description', 'status', 'deadline', 'created_at']


# === ЗАДАНИЕ 2: Переопределение методов create и update ===
class CategoryCreateSerializer(serializers.Serializer):
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(max_length=100)

    def create(self, validated_data):
        if Category:
            name = validated_data.get('name')
            if Category.objects.filter(name__iexact=name).exists():
                raise serializers.ValidationError({"name": "Категория с таким названием уже существует."})
            return Category.objects.create(**validated_data)
        return validated_data

    def update(self, instance, validated_data):
        if Category:
            name = validated_data.get('name')
            if name and Category.objects.filter(name__iexact=name).exclude(id=instance.id).exists():
                raise serializers.ValidationError({"name": "Категория с таким названием уже существует."})
            instance.name = name
            instance.save()
            return instance
        return instance


# === ЗАДАНИЕ 3: Использование вложенных сериализаторов ===
class TaskDetailSerializer(serializers.ModelSerializer):
    subtasks = SubTaskSerializer(many=True, read_only=True)

    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'deadline', 'subtasks']


# === ЗАДАНИЕ 4: Валидация данных в сериализаторах ===
class TaskCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ['id', 'title', 'description', 'status', 'deadline']

    def validate_deadline(self, value):
        if value < timezone.now().date():
            raise serializers.ValidationError("Дедлайн не может быть в прошлом времени!")
        return value