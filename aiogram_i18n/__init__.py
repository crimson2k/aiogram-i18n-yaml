"""
YAML-based i18n module for Aiogram 3.x.

Provides internationalization and localization for Telegram bots
built with aiogram 3.x framework.

Features:
    - YAML localization files support
    - Flexible file structure (ru.yaml or ru/file.yaml)
    - Dot-notation nested keys (user.start.welcome)
    - Variable substitution {{ variable }}
    - Two middlewares: ConstI18NMiddleware and I18NMiddleware
    - Lazy loading for filters via hears()
    - Auto-loading translations in middleware

Example:
    >>> from aiogram_i18n import I18n, I18NMiddleware, hears
    >>> from aiogram import Router, F
    >>> from aiogram.types import Message
    >>>
    >>> # Initialize
    >>> i18n = I18n(locales_dir=Path("locales"), default_locale="en")
    >>>
    >>> # Register middleware (translations load automatically)
    >>> async def get_locale(event):
    >>>     return event.from_user.language_code or "en"
    >>>
    >>> dp.update.middleware(I18NMiddleware(i18n, get_locale))
    >>>
    >>> # Use in handlers
    >>> @router.message(Command("start"))
    >>> async def start(message: Message, t):
    >>>     await message.answer(t("welcome", {"name": message.from_user.full_name}))
    >>>
    >>> # Use in filters
    >>> @router.message(F.text == hears("button.profile"))
    >>> async def profile(message: Message):
    >>>     await message.answer("Profile page")
"""

from .context import get_current_locale, get_i18n, set_current_locale, set_i18n
from .core import I18n
from .exceptions import (
    I18nError,
    I18nNotInitialized,
    LocaleNotFound,
    MissingVariableError,
    TranslationNotFound,
)
from .lazy import LazyProxy, hears
from .middlewares import ConstI18NMiddleware, I18NMiddleware

__version__ = "1.0.0"

__all__ = [
    # Core
    "I18n",
    # Middlewares
    "I18NMiddleware",
    "ConstI18NMiddleware",
    # Lazy loading
    "hears",
    "LazyProxy",
    # Context
    "get_i18n",
    "set_i18n",
    "get_current_locale",
    "set_current_locale",
    # Exceptions
    "I18nError",
    "TranslationNotFound",
    "MissingVariableError",
    "LocaleNotFound",
    "I18nNotInitialized",
]
