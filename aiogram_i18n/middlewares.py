"""Мидлвари для интеграции i18n с aiogram."""

from typing import Any, Awaitable, Callable, Dict

from aiogram import BaseMiddleware
from aiogram.types import TelegramObject

from .context import set_current_locale, set_i18n
from .core import I18n


class ConstI18NMiddleware(BaseMiddleware):
    """
    Мидлварь для использования фиксированной локали для всех пользователей.

    Используется когда нужна поддержка только одного языка.
    Переводы загружаются автоматически при первой обработке события.
    """

    def __init__(self, i18n: I18n, locale: str):
        """
        Инициализация ConstI18NMiddleware.

        Args:
            i18n: Экземпляр I18n
            locale: Фиксированная локаль для всех пользователей
        """
        super().__init__()
        self.i18n = i18n
        self.locale = locale
        self._loaded = False

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        """
        Обработка события.

        Args:
            handler: Следующий обработчик
            event: Telegram событие
            data: Данные для передачи в обработчик

        Returns:
            Результат выполнения обработчика
        """
        # Автоматически загружаем переводы при первом обращении
        if not self._loaded:
            await self.i18n._load()
            self._loaded = True

        # Устанавливаем i18n и локаль в контекст
        set_i18n(self.i18n)
        set_current_locale(self.locale)

        # Добавляем функцию t в данные для хендлера
        data["i18n"] = self.i18n
        data["t"] = lambda key, variables=None: self.i18n.t(
            key, variables, self.locale
        )

        # Вызываем следующий обработчик
        return await handler(event, data)


class I18NMiddleware(BaseMiddleware):
    """
    Мидлварь для динамического определения локали через callback функцию.

    Позволяет определять локаль индивидуально для каждого пользователя
    на основе данных из события (например, user.language_code или из БД).
    Переводы загружаются автоматически при первой обработке события.
    """

    def __init__(
        self,
        i18n: I18n,
        locale_callback: Callable[[TelegramObject], Awaitable[str]],
    ):
        """
        Инициализация I18NMiddleware.

        Args:
            i18n: Экземпляр I18n
            locale_callback: Async функция для определения локали из события.
                            Получает TelegramObject и возвращает код локали.

        Example:
            >>> async def get_locale(event):
            >>>     if hasattr(event, 'from_user') and event.from_user:
            >>>         return event.from_user.language_code or "ru"
            >>>     return "ru"
            >>>
            >>> middleware = I18NMiddleware(i18n, get_locale)
        """
        super().__init__()
        self.i18n = i18n
        self.locale_callback = locale_callback
        self._loaded = False

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        """
        Обработка события.

        Args:
            handler: Следующий обработчик
            event: Telegram событие
            data: Данные для передачи в обработчик

        Returns:
            Результат выполнения обработчика
        """
        # Автоматически загружаем переводы при первом обращении
        if not self._loaded:
            await self.i18n._load()
            self._loaded = True

        # Устанавливаем i18n в контекст
        set_i18n(self.i18n)

        # Получаем локаль через callback
        locale = await self.locale_callback(event)

        # Если локаль не найдена, используем дефолтную
        if locale not in self.i18n.available_locales:
            locale = self.i18n.default_locale

        # Устанавливаем локаль в контекст
        set_current_locale(locale)

        # Добавляем функцию t в данные для хендлера
        data["i18n"] = self.i18n
        data["t"] = lambda key, variables=None: self.i18n.t(key, variables, locale)

        # Вызываем следующий обработчик
        return await handler(event, data)
