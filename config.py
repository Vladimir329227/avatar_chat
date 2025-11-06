#!/usr/bin/env python3
"""
Конфигурация для бота-консультанта Project V
"""

import os

# API ключи для AI-сервисов
# ВАЖНО: Не добавляйте реальные ключи в репозиторий!
# Используйте переменные окружения или файл .env (добавлен в .gitignore)
GPT_API_KEY = os.environ.get("GPT_API_KEY", "your-openai-api-key-here")
GIGACHAT_CREDENTIALS = os.environ.get("GIGACHAT_CREDENTIALS", "your-gigachat-credentials-here")

# Настройки бота
BOT_CONFIG = {
    "name": "Project V Консультант",
    "version": "2.0",
    "language": "ru",
    "max_tokens": 500,
    "temperature": 0.7,
    "request_limit": 3,  # Лимит запросов в минуту
    "cache_size": 100,  # Размер кэша
    "debug": True
}

# Настройки поиска
SEARCH_CONFIG = {
    "fuzzy_threshold": 0.6,  # Порог для нечеткого поиска
    "max_results": 10,       # Максимальное количество результатов
    "min_relevance": 0.3      # Минимальная релевантность
}

# Настройки рекомендаций
RECOMMENDATION_CONFIG = {
    "max_products": 5,        # Максимальное количество рекомендаций
    "price_weight": 0.3,     # Вес цены в ранжировании
    "relevance_weight": 0.7  # Вес релевантности в ранжировании
}
