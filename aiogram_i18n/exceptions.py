"""Исключения для модуля i18n."""


class I18nError(Exception):
    """Базовое исключение для модуля i18n."""
    pass


class TranslationNotFound(I18nError):
    """Исключение при отсутствии перевода для указанного ключа."""

    def __init__(self, key: str, locale: str):
        self.key = key
        self.locale = locale
        super().__init__(f"Translation not found for key '{key}' in locale '{locale}'")


class MissingVariableError(I18nError):
    """Исключение при отсутствии обязательной переменной в переводе."""

    def __init__(self, key: str, variable: str):
        self.key = key
        self.variable = variable
        super().__init__(
            f"Missing variable '{{{{ {variable} }}}}' in translation for key '{key}'"
        )


class LocaleNotFound(I18nError):
    """Исключение при отсутствии указанной локали."""

    def __init__(self, locale: str):
        self.locale = locale
        super().__init__(f"Locale '{locale}' not found")


class I18nNotInitialized(I18nError):
    """Исключение при попытке использования i18n без инициализации."""

    def __init__(self):
        super().__init__("I18n not initialized. Call await i18n.load() first")
