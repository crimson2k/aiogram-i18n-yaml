"""Ленивая загрузка переводов для использования в фильтрах."""

from typing import Any, Dict, Optional

from .context import get_i18n


class LazyProxy:
    """
    Прокси-объект для ленивой загрузки переводов.

    Используется в фильтрах, где перевод должен вычисляться
    во время выполнения, а не при определении фильтра.
    """

    def __init__(self, key: str, data: Optional[Dict[str, Any]] = None):
        """
        Инициализация LazyProxy.

        Args:
            key: Ключ перевода
            data: Данные для подстановки переменных
        """
        self.key = key
        self.data = data

    def __str__(self) -> str:
        """Получить перевод при приведении к строке."""
        i18n = get_i18n()
        if i18n is None:
            return self.key
        return i18n.t(self.key, self.data)

    def __eq__(self, other: Any) -> bool:
        """
        Сравнение с другой строкой.

        Используется в фильтрах типа F.text == hears("button.profile")
        """
        if isinstance(other, str):
            return str(self) == other
        elif isinstance(other, LazyProxy):
            return self.key == other.key and self.data == other.data
        return False

    def __hash__(self) -> int:
        """Хеш для использования в множествах и словарях."""
        return hash((self.key, tuple(sorted(self.data.items())) if self.data else None))

    def __repr__(self) -> str:
        """Строковое представление для отладки."""
        return f"LazyProxy(key='{self.key}', data={self.data})"


def hears(key: str, data: Optional[Dict[str, Any]] = None) -> LazyProxy:
    """
    Создать LazyProxy для использования в фильтрах.

    Args:
        key: Ключ перевода
        data: Данные для подстановки переменных

    Returns:
        LazyProxy объект

    Example:
        >>> @router.message(F.text == hears("button.profile"))
        >>> async def profile_handler(message: Message):
        >>>     await message.answer("Profile page")
    """
    return LazyProxy(key, data)
