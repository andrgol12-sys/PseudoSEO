# 🚀 Быстрый старт

## Шаг 1: Настройка переменных окружения

Создайте файл `.env` в корне проекта:

```bash
OPENAI_API_KEY=sk-your-api-key-here
OPENAI_MODEL=gpt-4o-mini
```

## Шаг 2: Запуск приложения

### Windows:
```bash
start.bat
```

### Linux/Mac:
```bash
chmod +x start.sh
./start.sh
```

### Или вручную:
```bash
docker-compose up --build -d
```

## Шаг 3: Откройте браузер

Перейдите на: **http://localhost**

## 🎯 Использование

1. Введите URL сайта (например: `https://example.com`)
2. Нажмите "Анализировать"
3. Дождитесь завершения анализа
4. Получите готовое SEO-ядро!

## 🛑 Остановка приложения

### Windows:
```bash
stop.bat
```

### Linux/Mac:
```bash
./stop.sh
```

### Или вручную:
```bash
docker-compose down
```

## 📝 Просмотр логов

```bash
docker-compose logs -f
```

## ❓ Проблемы?

Проверьте здоровье сервиса:
```bash
curl http://localhost:8000/health
```

Должен вернуть: `{"status":"healthy"}`

