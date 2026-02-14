from django.contrib.auth.models import User
from rest_framework import serializers

from advertisements.models import Advertisement, AdvertisementStatusChoices, Favorite


class UserSerializer(serializers.ModelSerializer):
    """Serializer для пользователя."""

    class Meta:
        model = User
        fields = ('id', 'username', 'first_name', 'last_name',)


class AdvertisementSerializer(serializers.ModelSerializer):
    """Serializer для объявления."""

    creator = UserSerializer(read_only=True)
    is_favorited = serializers.SerializerMethodField()

    class Meta:
        model = Advertisement
        fields = ('id', 'title', 'description', 'creator',
                  'status', 'created_at', 'is_favorited')

    def get_is_favorited(self, obj):
        """Проверяет, добавил ли текущий пользователь это объявление в избранное."""
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            return obj.favorited_by.filter(user=request.user).exists()
        return False

    def create(self, validated_data):
        """Метод для создания"""

        # Проверка на количество открытых объявлений (только если статус OPEN)
        if validated_data.get('status') == AdvertisementStatusChoices.OPEN:
            print("Проверка OPEN")
            user = self.context["request"].user
            open_ads_count = Advertisement.objects.filter(
                creator=user,
                status=AdvertisementStatusChoices.OPEN
            ).count()
            print(f"open_ads_count = {open_ads_count}")

            if open_ads_count >= 10:
                print("ОШИБКА! >=10")
                raise serializers.ValidationError(
                    "Нельзя создать больше 10 открытых объявлений"
                )

        # Простановка значения поля создатель по-умолчанию.
        validated_data["creator"] = self.context["request"].user
        return super().create(validated_data)

    def update(self, instance, validated_data):
        """Обновление объявления с проверкой лимита OPEN при смене статуса."""

        # Если статус меняется на OPEN
        if (validated_data.get('status') == AdvertisementStatusChoices.OPEN and
                instance.status != AdvertisementStatusChoices.OPEN):

            user = instance.creator
            open_ads_count = Advertisement.objects.filter(
                creator=user,
                status=AdvertisementStatusChoices.OPEN
            ).count()

            # Учитываем, что само объявление ещё не OPEN (instance ещё старый статус)
            if open_ads_count >= 10:
                raise serializers.ValidationError(
                    "Нельзя открыть объявление: уже 10 открытых"
                )

        return super().update(instance, validated_data)


class FavoriteSerializer(serializers.ModelSerializer):
    """Serializer для избранного."""

    advertisement_details = AdvertisementSerializer(
        source='advertisement',
        read_only=True
    )

    class Meta:
        model = Favorite
        fields = ['id', 'advertisement', 'advertisement_details', 'created_at']
        read_only_fields = ['user', 'created_at', 'advertisement_details']