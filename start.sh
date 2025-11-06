#!/bin/bash

echo "🚀 Запуск SEO-ядро генератора..."
echo ""

# Проверка наличия .env файла
if [ ! -f .env ]; then
    echo "⚠️  Файл .env не найден!"
    echo "📝 Создайте файл .env на основе EnvExample.txt"
    echo ""
    echo "Пример содержимого .env:"
    cat EnvExample.txt
    echo ""
    exit 1
fi

# Проверка наличия Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен!"
    echo "Установите Docker: https://docs.docker.com/get-docker/"
    exit 1
fi

# Проверка наличия Docker Compose
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose не установлен!"
    echo "Установите Docker Compose: https://docs.docker.com/compose/install/"
    exit 1
fi

echo "✅ Все зависимости установлены"
echo ""

# Остановка существующих контейнеров
echo "🛑 Остановка существующих контейнеров..."
docker-compose down

echo ""
echo "🏗️  Сборка и запуск контейнеров..."
docker-compose up --build -d

echo ""
echo "⏳ Ожидание запуска сервисов..."
sleep 5

# Проверка статуса контейнеров
echo ""
echo "📊 Статус контейнеров:"
docker-compose ps

echo ""
echo "✅ Приложение запущено!"
echo ""
echo "🌐 Откройте в браузере: http://localhost"
echo "🔧 Backend API: http://localhost:8000"
echo "📋 Health check: http://localhost:8000/health"
echo ""
echo "📝 Команды для управления:"
echo "  - Просмотр логов: docker-compose logs -f"
echo "  - Остановка: docker-compose down"
echo "  - Перезапуск: docker-compose restart"
echo ""

