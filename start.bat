@echo off
chcp 65001 >nul
echo 🚀 Запуск SEO-ядро генератора...
echo.

REM Проверка наличия .env файла
if not exist .env (
    echo ⚠️  Файл .env не найден!
    echo 📝 Создайте файл .env на основе EnvExample.txt
    echo.
    echo Пример содержимого .env:
    type EnvExample.txt
    echo.
    pause
    exit /b 1
)

REM Проверка наличия Docker
docker --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker не установлен!
    echo Установите Docker: https://docs.docker.com/get-docker/
    pause
    exit /b 1
)

REM Проверка наличия Docker Compose
docker-compose --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Docker Compose не установлен!
    echo Установите Docker Compose: https://docs.docker.com/compose/install/
    pause
    exit /b 1
)

echo ✅ Все зависимости установлены
echo.

REM Остановка существующих контейнеров
echo 🛑 Остановка существующих контейнеров...
docker-compose down

echo.
echo 🏗️  Сборка и запуск контейнеров...
docker-compose up --build -d

echo.
echo ⏳ Ожидание запуска сервисов...
timeout /t 5 /nobreak >nul

REM Проверка статуса контейнеров
echo.
echo 📊 Статус контейнеров:
docker-compose ps

echo.
echo ✅ Приложение запущено!
echo.
echo 🌐 Откройте в браузере: http://localhost
echo 🔧 Backend API: http://localhost:8000
echo 📋 Health check: http://localhost:8000/health
echo.
echo 📝 Команды для управления:
echo   - Просмотр логов: docker-compose logs -f
echo   - Остановка: docker-compose down
echo   - Перезапуск: docker-compose restart
echo.
pause

