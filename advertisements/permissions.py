from rest_framework import permissions


class IsOwnerOrReadOnly(permissions.BasePermission):
    """Разрешает редактирование и удаление только автору объявления."""

    def has_object_permission(self, request, view, obj):
        # GET, HEAD, OPTIONS — доступны всем
        if request.method in permissions.SAFE_METHODS:
            return True

        # Админ может всё
        if request.user and request.user.is_staff:
            return True

        # Обычный пользователь — только свои
        return obj.creator == request.user


class IsAuthorOrReadOnlyForDraft(permissions.BasePermission):
    """Черновики видит только автор, остальным — 404."""

    def has_object_permission(self, request, view, obj):
        # Если статус DRAFT — только автор
        if obj.status == "DRAFT":
            return request.user == obj.creator
        # Остальные статусы — доступны всем (GET, HEAD, OPTIONS)
        return True