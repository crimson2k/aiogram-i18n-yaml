"""Контекст для хранения текущего экземпляра i18n и локали."""

from contextvars import ContextVar
from typing import Optional, TYPE_CHECKING

if TYPE_CHECKING:
    from .core import I18n

# ContextVar для хранения текущего экземпляра I18n
_i18n_instance: ContextVar[Optional["I18n"]] = ContextVar("i18n_instance", default=None)

# ContextVar для хранения текущей локали
_current_locale: ContextVar[Optional[str]] = ContextVar("current_locale", default=None)


def get_i18n() -> Optional["I18n"]:
    """Получить текущий экземпляр I18n из контекста."""
    return _i18n_instance.get()


def set_i18n(i18n: "I18n") -> None:
    """Установить экземпляр I18n в контекст."""
    _i18n_instance.set(i18n)


def get_current_locale() -> Optional[str]:
    """Получить текущую локаль из контекста."""
    return _current_locale.get()


def set_current_locale(locale: str) -> None:
    """Установить текущую локаль в контекст."""
    _current_locale.set(locale)


def reset_locale() -> None:
    """Сбросить текущую локаль."""
    _current_locale.set(None)
