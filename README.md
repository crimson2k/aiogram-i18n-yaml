# I18n модуль для Aiogram 3.x

Модуль для интернационализации и локализации Telegram ботов на Aiogram 3.x с поддержкой YAML файлов.

## Возможности

- ✅ Поддержка YAML (.yaml / .yml) файлов
- ✅ Гибкая структура: `ru.yaml` или `ru/file.yaml`
- ✅ Вложенные ключи через точку: `user.start.welcome`
- ✅ Подстановка переменных: `{{ variable }}`
- ✅ Имя файла как часть ключа: `user.yaml` → `user.start.welcome`
- ✅ Две мидлвари: `ConstI18NMiddleware` и `I18NMiddleware`
- ✅ Ленивая загрузка для фильтров: `hears("button.profile")`
- ✅ Fallback на язык по умолчанию
- ✅ Async/await поддержка
- ✅ **Автоматическая загрузка переводов** - не нужно вызывать `await i18n.load()`

## Установка

Модуль уже включен в проект. Убедитесь, что в зависимостях есть `pyyaml`.

## Быстрый старт

### 1. Создайте структуру локализации

```
locales/
├── ru.yaml           # Или ru/messages.yaml
└── en.yaml           # Или en/messages.yaml
```

### 2. Пример файла локализации (ru.yaml)

```yaml
# ru.yaml
start:
  welcome: "Привет, {{ name }}!"
  description: "Это бот для управления группами"

button:
  profile: "👤 Профиль"
  settings: "⚙️ Настройки"
  help: "❓ Помощь"

error:
  not_found: "Не найдено"
  permission_denied: "Доступ запрещен"
```

### 3. Инициализация в боте

```python
from pathlib import Path
from packages.i18n import I18n, I18NMiddleware

# Создаем экземпляр I18n
i18n = I18n(
    locales_dir=Path(__file__).parent / "locales",
    default_locale="ru"
)

# Определяем функцию для получения локали пользователя
async def get_user_locale(event):
    """Определяем локаль пользователя"""
    if hasattr(event, 'from_user') and event.from_user:
        # Можно брать из Telegram
        return event.from_user.language_code or "ru"
        # Или из базы данных
        # user = await user_repo.get_user(event.from_user.id)
        # return user.locale or "ru"
    return "ru"

# Регистрируем мидлварь - переводы загрузятся автоматически!
dp.update.middleware(I18NMiddleware(i18n, get_user_locale))
```

> **Примечание:** Переводы загружаются автоматически при первой обработке события. Не нужно вызывать `await i18n.load()` вручную!

## Использование

### В хендлерах

```python
from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

router = Router()

@router.message(Command("start"))
async def start_handler(message: Message, t):
    # Функция t автоматически инжектится мидлварью
    text = t("start.welcome", {"name": message.from_user.full_name})
    await message.answer(text)

@router.message(Command("help"))
async def help_handler(message: Message, t):
    await message.answer(t("start.description"))
```

### В фильтрах (ленивая загрузка)

```python
from aiogram import F
from packages.i18n import hears

@router.message(F.text == hears("button.profile"))
async def profile_handler(message: Message, t):
    await message.answer("Ваш профиль")

@router.message(F.text == hears("button.settings"))
async def settings_handler(message: Message, t):
    await message.answer("Настройки")
```

### Прямое использование через экземпляр i18n

```python
# В любом месте, где есть доступ к i18n
text = i18n.t("error.not_found", locale="ru")

# Установить текущую локаль
i18n.set_locale("en")

# Получить текущую локаль
current = i18n.current_locale()

# Получить список доступных локалей
locales = i18n.available_locales
```

## Структура файлов локализации

### Вариант 1: Один файл на язык

```
locales/
├── ru.yaml
├── en.yaml
└── uz.yaml
```

```yaml
# ru.yaml
start:
  welcome: "Привет!"
button:
  profile: "Профиль"
```

Ключи: `start.welcome`, `button.profile`

### Вариант 2: Несколько файлов по функциям

```
locales/
├── ru/
│   ├── user.yaml
│   ├── admin.yaml
│   └── errors.yaml
└── en/
    ├── user.yaml
    ├── admin.yaml
    └── errors.yaml
```

```yaml
# ru/user.yaml
start:
  welcome: "Привет!"
```

Ключи: `user.start.welcome`

### Вложенность

```yaml
menu:
  main:
    title: "Главное меню"
    buttons:
      profile: "Профиль"
      settings: "Настройки"
```

Ключи:
- `menu.main.title`
- `menu.main.buttons.profile`
- `menu.main.buttons.settings`

## Подстановка переменных

```yaml
welcome: "Привет, {{ name }}! У вас {{ count }} новых сообщений"
```

```python
text = t("welcome", {"name": "Иван", "count": 5})
# Результат: "Привет, Иван! У вас 5 новых сообщений"
```

## Мидлвари

### ConstI18NMiddleware

Используется для фиксированного языка (один язык для всех пользователей):

```python
from packages.i18n import ConstI18NMiddleware

dp.update.middleware(ConstI18NMiddleware(i18n, locale="ru"))
```

### I18NMiddleware

Динамическое определение языка через callback функцию:

```python
from packages.i18n import I18NMiddleware

async def get_locale(event):
    # Из Telegram
    if hasattr(event, 'from_user') and event.from_user:
        return event.from_user.language_code or "ru"
    return "ru"

dp.update.middleware(I18NMiddleware(i18n, get_locale))
```

### Получение локали из базы данных

```python
async def get_locale_from_db(event):
    if hasattr(event, 'from_user') and event.from_user:
        # Предполагается, что user_repo доступен через event.bot
        user = await get_user_from_db(event.from_user.id)
        return user.locale if user else "ru"
    return "ru"

dp.update.middleware(I18NMiddleware(i18n, get_locale_from_db))
```

## Обработка ошибок

### Перевод не найден

Если перевод не найден:
- Без переменных → возвращается ключ
- С переменными → выбрасывается `TranslationNotFound`

```python
# Перевода нет
t("nonexistent.key")  # Вернет "nonexistent.key"

# Перевода нет, но есть переменные
t("nonexistent.key", {"var": "value"})  # Выбросит TranslationNotFound
```

### Отсутствие переменной

```yaml
message: "Привет, {{ name }}!"
```

```python
t("message")  # Выбросит MissingVariableError
t("message", {"name": "Иван"})  # OK
```

### Локаль не найдена

```python
i18n.t("key", locale="unknown")  # Использует default_locale
i18n.set_locale("unknown")  # Выбросит LocaleNotFound
```

## Продвинутое использование

### Контекстные переменные

```python
from packages.i18n import get_i18n, get_current_locale

# Получить текущий экземпляр i18n
i18n = get_i18n()

# Получить текущую локаль
locale = get_current_locale()
```

### Список доступных локалей

```python
locales = i18n.available_locales  # ["ru", "en", "uz"]
```

## Пример полной интеграции

```python
# src/bot/bot.py
from pathlib import Path
from aiogram import Bot, Dispatcher
from packages.i18n import I18n, I18NMiddleware

# Инициализация I18n
BASE_DIR = Path(__file__).parent.parent
i18n = I18n(
    locales_dir=BASE_DIR / "locales",
    default_locale="ru"
)

async def setup_bot():
    bot = Bot(token="YOUR_TOKEN")
    dp = Dispatcher()

    # Регистрируем мидлварь (переводы загрузятся автоматически)
    async def get_locale(event):
        if hasattr(event, 'from_user') and event.from_user:
            return event.from_user.language_code or "ru"
        return "ru"

    dp.update.middleware(I18NMiddleware(i18n, get_locale))

    # Регистрируем роутеры
    from bot.features import features_router
    dp.include_router(features_router)

    return bot, dp

# src/bot/features/menu/handlers.py
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from packages.i18n import hears

router = Router()

def get_main_keyboard(t) -> ReplyKeyboardMarkup:
    """Создать главную клавиатуру"""
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text=t("button.profile"))],
            [KeyboardButton(text=t("button.settings"))],
            [KeyboardButton(text=t("button.help"))],
        ],
        resize_keyboard=True
    )

@router.message(Command("start"))
async def start_handler(message: Message, t):
    text = t("start.welcome", {"name": message.from_user.full_name})
    await message.answer(text, reply_markup=get_main_keyboard(t))

@router.message(F.text == hears("button.profile"))
async def profile_handler(message: Message, t):
    await message.answer("👤 Ваш профиль")

@router.message(F.text == hears("button.settings"))
async def settings_handler(message: Message, t):
    await message.answer("⚙️ Настройки")
```

## API Reference

### I18n

```python
class I18n:
    def __init__(self, locales_dir: Path, default_locale: str = "ru")
    def t(key: str, data: dict = None, locale: str = None) -> str
    def set_locale(locale: str) -> None
    def current_locale() -> str
    @property
    def available_locales() -> list[str]
```

> **Примечание:** Метод `_load()` является приватным и вызывается автоматически middleware.

### Middlewares

```python
class ConstI18NMiddleware(BaseMiddleware):
    def __init__(self, i18n: I18n, locale: str)

class I18NMiddleware(BaseMiddleware):
    def __init__(self, i18n: I18n, locale_callback: Callable[[TelegramObject], Awaitable[str]])
```

### Lazy Loading

```python
def hears(key: str, data: dict = None) -> LazyProxy
class LazyProxy: ...
```

### Исключения

```python
class I18nError(Exception)
class TranslationNotFound(I18nError)
class MissingVariableError(I18nError)
class LocaleNotFound(I18nError)
class I18nNotInitialized(I18nError)
```

## Лицензия

Этот модуль является частью manage-bot проекта.
