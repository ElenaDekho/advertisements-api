from rest_framework import viewsets, permissions
from rest_framework.response import Response
from rest_framework.decorators import action
from django.shortcuts import get_object_or_404

from advertisements.models import Favorite, Advertisement
from advertisements.serializers import FavoriteSerializer, AdvertisementSerializer


class FavoriteViewSet(viewsets.ModelViewSet):
    """ViewSet для избранных объявлений."""
    serializer_class = FavoriteSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        """Возвращает только избранные объявления текущего пользователя."""
        return Favorite.objects.filter(user=self.request.user)

    def perform_create(self, serializer):
        advertisement = serializer.validated_data['advertisement']

        # Проверка: нельзя добавить своё объявление
        if advertisement.creator == self.request.user:
            raise permissions.exceptions.PermissionDenied(
                "Нельзя добавить своё объявление в избранное"
            )

        serializer.save(user=self.request.user)

    @action(detail=False, methods=['get'])
    def my_favorites(self, request):
        """Детальная информация по избранным объявлениям."""
        favorites = self.get_queryset()
        advertisements = Advertisement.objects.filter(
            id__in=favorites.values_list('advertisement_id', flat=True)
        )
        serializer = AdvertisementSerializer(
            advertisements,
            many=True,
            context={'request': request}
        )
        return Response(serializer.data)