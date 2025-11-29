# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an i18n (internationalization) module for Aiogram 3.x Telegram bot framework. It provides YAML-based localization with middleware integration.

**Dependencies:** `aiogram>=3.0`, `pyyaml`

## Architecture

The module consists of 5 key components:

1. **core.py (`I18n`)** - Main class that loads YAML files, flattens nested keys with dot notation, and handles variable substitution using `{{ variable }}` syntax
2. **middlewares.py** - Two middleware classes:
   - `ConstI18NMiddleware` - Fixed locale for all users
   - `I18NMiddleware` - Dynamic locale via async callback function
3. **lazy.py (`LazyProxy`, `hears`)** - Lazy evaluation for use in aiogram filters (e.g., `F.text == hears("button.profile")`)
4. **context.py** - ContextVar-based storage for current i18n instance and locale
5. **exceptions.py** - Custom exceptions: `TranslationNotFound`, `MissingVariableError`, `LocaleNotFound`, `I18nNotInitialized`

## Key Implementation Details

- Translations auto-load on first middleware call (no manual `await i18n.load()` needed)
- `_load()` is a private async method called automatically by middleware; public API doesn't require explicit loading
- YAML file structure supports both flat (`ru.yaml`) and nested (`ru/messages.yaml`) layouts
- Nested file names become key prefixes (e.g., `ru/user.yaml` → keys prefixed with `user.`)
- Variable substitution uses regex pattern `{{ variable }}` with whitespace tolerance
- Missing translation without variables returns the key; with variables raises `TranslationNotFound`
- Locale fallback to `default_locale` when requested locale not found
- Context uses Python's `contextvars` for async-safe locale/i18n instance storage

## Translation Function Pattern

Middleware injects `t` function and `i18n` instance into handler data:
```python
@router.message(Command("start"))
async def start(message: Message, t):
    await message.answer(t("welcome.text", {"name": message.from_user.full_name}))
```

## LazyProxy for Filters

`hears()` returns a `LazyProxy` that implements `__eq__` for comparison with incoming text. The translation is resolved at comparison time using context variables:
```python
@router.message(F.text == hears("button.profile"))
async def profile_handler(message: Message, t):
    ...
```
