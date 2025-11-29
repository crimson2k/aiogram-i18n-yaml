"""Основной класс I18n для работы с локализацией."""

import re
from pathlib import Path
from typing import Any, Dict, Optional

import yaml

from .context import get_current_locale, set_current_locale, set_i18n
from .exceptions import (
    I18nNotInitialized,
    LocaleNotFound,
    MissingVariableError,
    TranslationNotFound,
)


class I18n:
    """Класс для управления интернационализацией и локализацией."""

    # Паттерн для поиска переменных в формате {{ variable }}
    _VARIABLE_PATTERN = re.compile(r"\{\{\s*(\w+)\s*\}\}")

    def __init__(self, locales_dir: Path | str, default_locale: str = "ru"):
        """
        Инициализация I18n.

        Args:
            locales_dir: Путь к директории с файлами локализации
            default_locale: Локаль по умолчанию (например, "ru", "en")
        """
        self.locales_dir = Path(locales_dir)
        self.default_locale = default_locale
        self._translations: Dict[str, Dict[str, str]] = {}
        self._loaded = False

    async def _load(self) -> None:
        """Загрузить все переводы из файлов YAML (приватный метод, используется middleware)."""
        if not self.locales_dir.exists():
            raise FileNotFoundError(f"Locales directory not found: {self.locales_dir}")

        self._translations = {}

        # Поддержка структур:
        # 1. ru.yaml / ru.yml (файл с локалью в корне)
        # 2. ru/file.yaml, ru/file.yml (директория с локалью)
        for locale_file in self.locales_dir.rglob("*.yaml"):
            await self._load_file(locale_file)

        for locale_file in self.locales_dir.rglob("*.yml"):
            await self._load_file(locale_file)

        self._loaded = True
        set_i18n(self)

    async def _load_file(self, file_path: Path) -> None:
        """
        Загрузить один YAML файл и добавить переводы.

        Args:
            file_path: Путь к YAML файлу
        """
        # Определяем локаль из структуры файла
        relative_path = file_path.relative_to(self.locales_dir)
        parts = relative_path.parts

        # Если файл в корне: ru.yaml -> locale = "ru"
        if len(parts) == 1:
            locale = file_path.stem
        # Если файл в директории: ru/messages.yaml -> locale = "ru"
        else:
            locale = parts[0]

        # Загружаем содержимое YAML
        with open(file_path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)

        if data is None:
            return

        # Инициализируем словарь для локали если его нет
        if locale not in self._translations:
            self._translations[locale] = {}

        # Определяем префикс для ключей на основе имени файла
        # Если файл не ru.yaml/en.yaml, а что-то вроде messages.yaml,
        # то имя файла становится частью ключа
        if len(parts) > 1 and file_path.stem != locale:
            prefix = file_path.stem
        else:
            prefix = None

        # Рекурсивно обрабатываем вложенные словари
        self._flatten_dict(data, self._translations[locale], prefix)

    def _flatten_dict(
        self,
        data: Dict[str, Any],
        target: Dict[str, str],
        prefix: Optional[str] = None,
    ) -> None:
        """
        Преобразовать вложенный словарь в плоский с ключами через точку.

        Args:
            data: Исходный вложенный словарь
            target: Целевой плоский словарь
            prefix: Префикс для ключей
        """
        for key, value in data.items():
            # Формируем полный ключ
            if prefix:
                full_key = f"{prefix}.{key}"
            else:
                full_key = key

            # Если значение - словарь, рекурсивно обрабатываем
            if isinstance(value, dict):
                self._flatten_dict(value, target, full_key)
            # Иначе сохраняем как строку
            else:
                target[full_key] = str(value)

    def t(
        self,
        key: str,
        data: Optional[Dict[str, Any]] = None,
        locale: Optional[str] = None,
    ) -> str:
        """
        Получить перевод по ключу.

        Args:
            key: Ключ перевода (например, "user.start.welcome")
            data: Словарь с переменными для подстановки
            locale: Локаль (если не указана, используется текущая из контекста)

        Returns:
            Переведенная строка с подставленными переменными

        Raises:
            I18nNotInitialized: Если переводы не загружены
            TranslationNotFound: Если перевод не найден и нет переменных
            MissingVariableError: Если отсутствует обязательная переменная
        """
        if not self._loaded:
            raise I18nNotInitialized()

        # Определяем локаль
        if locale is None:
            locale = get_current_locale() or self.default_locale

        # Ищем перевод
        translation = self._get_translation(key, locale)

        if translation is None:
            # Если перевод не найден, возвращаем ключ
            # Но если есть переменные, выбрасываем ошибку
            if data:
                raise TranslationNotFound(key, locale)
            return key

        # Подставляем переменные
        if data:
            translation = self._substitute_variables(translation, data, key)

        return translation

    def _get_translation(self, key: str, locale: str) -> Optional[str]:
        """
        Получить перевод из словаря переводов.

        Args:
            key: Ключ перевода
            locale: Локаль

        Returns:
            Строка перевода или None если не найдена
        """
        # Проверяем наличие локали
        if locale not in self._translations:
            # Пробуем дефолтную локаль
            if self.default_locale in self._translations:
                locale = self.default_locale
            else:
                return None

        # Получаем перевод
        return self._translations[locale].get(key)

    def _substitute_variables(self, text: str, data: Dict[str, Any], key: str) -> str:
        """
        Подставить переменные в текст.

        Args:
            text: Текст с переменными в формате {{ variable }}
            data: Словарь с данными для подстановки
            key: Ключ перевода (для сообщений об ошибках)

        Returns:
            Текст с подставленными переменными

        Raises:
            MissingVariableError: Если переменная отсутствует в data
        """

        def replace_variable(match: re.Match) -> str:
            var_name = match.group(1)
            if var_name not in data:
                raise MissingVariableError(key, var_name)
            return str(data[var_name])

        return self._VARIABLE_PATTERN.sub(replace_variable, text)

    def set_locale(self, locale: str) -> None:
        """
        Установить текущую локаль в контекст.

        Args:
            locale: Код локали

        Raises:
            LocaleNotFound: Если локаль не загружена
        """
        if locale not in self._translations:
            raise LocaleNotFound(locale)
        set_current_locale(locale)

    def current_locale(self) -> str:
        """
        Получить текущую локаль.

        Returns:
            Текущая локаль или локаль по умолчанию
        """
        return get_current_locale() or self.default_locale

    @property
    def available_locales(self) -> list[str]:
        """
        Получить список доступных локалей.

        Returns:
            Список кодов локалей
        """
        return list(self._translations.keys())
