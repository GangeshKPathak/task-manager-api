from django.contrib.auth.models import User
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.viewsets import ModelViewSet
from rest_framework.generics import CreateAPIView
from django_filters.rest_framework import DjangoFilterBackend
from rest_framework.filters import SearchFilter, OrderingFilter
from rest_framework.response import Response
from django.core.cache import cache

from .models import Task
from .serializers import TaskSerializer
from .pagination import TaskPagination
from .user_serializers import UserRegistrationSerializer
from .cache import (
    get_task_cache_key,
    invalidate_task_cache,
)
from .tasks import send_welcome_email



class TaskViewSet(ModelViewSet):
    pagination_class = TaskPagination
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    filter_backends = [
        DjangoFilterBackend,
        SearchFilter,
        OrderingFilter,
    ]

    filterset_fields = ["completed"]
    search_fields = ["title", "description"]
    ordering_fields = ["title", "completed"]

    def get_queryset(self):
        return Task.objects.filter(
            user=self.request.user
        )

    def list(self, request, *args, **kwargs):
        cache_key = get_task_cache_key(
            request.user.id
        )

        cached_data = cache.get(cache_key)

        if cached_data:
            print(f"CACHE HIT -> {cache_key}")
            return Response(cached_data)

        print(f"CACHE MISS -> {cache_key}")

        response = super().list(
            request,
            *args,
            **kwargs
        )

        cache.set(
            cache_key,
            response.data,
            timeout=300
        )

        return response

    def perform_create(self, serializer):
        serializer.save(
            user=self.request.user
        )

        invalidate_task_cache(
            self.request.user.id
        )

    def perform_update(self, serializer):
        serializer.save()

        invalidate_task_cache(
            self.request.user.id
        )

    def perform_destroy(self, instance):
        instance.delete()

        invalidate_task_cache(
            self.request.user.id
        )

class RegisterView(CreateAPIView):
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer

    def perform_create(self, serializer):
        user = serializer.save()

        send_welcome_email.delay(
            user.username
        )