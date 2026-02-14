from django.db import models
from rest_framework.permissions import IsAuthenticated
from rest_framework.viewsets import ModelViewSet
from django_filters import rest_framework as filters

from advertisements.models import Advertisement, Favorite
from advertisements.serializers import AdvertisementSerializer
from advertisements.permissions import IsOwnerOrReadOnly


class AdvertisementFilter(filters.FilterSet):
    """Фильтр для объявлений по дате, статусу и избранному."""

    created_at = filters.DateFromToRangeFilter()
    is_favorited = filters.BooleanFilter(method='filter_is_favorited')

    class Meta:
        model = Advertisement
        fields = ['status', 'created_at', 'is_favorited']

    def filter_is_favorited(self, queryset, name, value):
        """Фильтрует объявления по наличию в избранном у текущего пользователя."""
        request = self.request
        if request and request.user.is_authenticated:
            favorited_ids = Favorite.objects.filter(user=request.user).values_list('advertisement_id', flat=True)
            if value:
                return queryset.filter(id__in=favorited_ids)
            else:
                return queryset.exclude(id__in=favorited_ids)
        return queryset


class AdvertisementViewSet(ModelViewSet):
    """ViewSet для объявлений."""

    queryset = Advertisement.objects.all()  # ← ВОЗВРАЩАЕМ ЯВНЫЙ QUERYSET
    serializer_class = AdvertisementSerializer
    filter_backends = [filters.DjangoFilterBackend]
    filterset_class = AdvertisementFilter

    def get_queryset(self):
        """Фильтруем черновики: видит только автор."""
        queryset = super().get_queryset()  # ← используем super()

        # Если пользователь не авторизован — показываем всё, кроме DRAFT
        if not self.request.user.is_authenticated:
            return queryset.exclude(status="DRAFT")

        # Авторизованный пользователь видит:
        # - свои объявления (любой статус)
        # - чужие объявления, кроме DRAFT
        return queryset.filter(
            models.Q(creator=self.request.user) |
            ~models.Q(status="DRAFT")
        ).distinct()

    def get_permissions(self):
        """Получение прав для действий."""
        if self.action in ["create", "update", "partial_update", "destroy"]:
            return [IsAuthenticated(), IsOwnerOrReadOnly()]
        return []