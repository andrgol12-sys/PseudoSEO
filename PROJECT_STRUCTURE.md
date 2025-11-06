# 📂 Структура проекта PseudoSEO

```
PseudoSEO/
│
├── 📁 backend/                    # Бэкенд приложение
│   ├── main.py                    # FastAPI приложение с логикой
│   └── Dockerfile                 # Docker образ для бэкенда
│
├── 📁 frontend/                   # Фронтенд приложение
│   ├── index.html                 # Главная страница
│   ├── style.css                  # Стили интерфейса
│   ├── script.js                  # JavaScript логика
│   ├── nginx.conf                 # Конфигурация Nginx
│   └── Dockerfile                 # Docker образ для фронтенда
│
├── 📄 docker-compose.yml          # Оркестрация контейнеров
├── 📄 requirements.txt            # Python зависимости
├── 📄 EnvExample.txt              # Пример переменных окружения
│
├── 📄 .env                        # Переменные окружения (создать вручную)
├── 📄 .gitignore                  # Игнорируемые файлы для Git
├── 📄 .dockerignore               # Игнорируемые файлы для Docker
├── 📄 .cursorignore               # Игнорируемые файлы для Cursor
│
├── 🚀 start.sh                    # Скрипт запуска (Linux/Mac)
├── 🚀 start.bat                   # Скрипт запуска (Windows)
├── 🛑 stop.sh                     # Скрипт остановки (Linux/Mac)
├── 🛑 stop.bat                    # Скрипт остановки (Windows)
│
├── 📖 README.md                   # Основная документация
├── 📖 QUICKSTART.md               # Быстрый старт
└── 📖 PROJECT_STRUCTURE.md        # Этот файл
```

## 🔍 Описание компонентов

### Backend (`backend/`)

**main.py** - Основной файл FastAPI приложения
- `fetch_page_content()` - Получение HTML страницы
- `get_analysis_plan()` - Создание плана анализа
- `execute_step()` - Выполнение шага анализа
- `generate_final_seo_core()` - Генерация финального результата
- `stream_analysis()` - Стриминг процесса

**Эндпоинты:**
- `GET /` - Информация об API
- `POST /analyze` - Анализ сайта
- `GET /health` - Проверка здоровья

### Frontend (`frontend/`)

**index.html** - HTML структура
- Форма ввода URL
- Лог выполнения
- Отображение результатов

**style.css** - Современный UI
- Градиентный дизайн
- Анимации
- Адаптивная верстка

**script.js** - Клиентская логика
- Server-Sent Events
- Markdown рендеринг
- Управление состоянием

**nginx.conf** - Веб-сервер
- Статические файлы
- Проксирование API
- SSE поддержка

### Docker

**docker-compose.yml** - Два сервиса:
1. `backend` - FastAPI (порт 8000)
2. `frontend` - Nginx (порт 80)

**Dockerfiles**:
- `backend/Dockerfile` - Python 3.11 + зависимости
- `frontend/Dockerfile` - Nginx Alpine + статика

### Скрипты

**start.sh / start.bat**:
- Проверка зависимостей
- Сборка контейнеров
- Запуск приложения

**stop.sh / stop.bat**:
- Остановка контейнеров
- Очистка ресурсов

## 🌐 Порты

| Сервис   | Внутренний | Внешний |
|----------|-----------|---------|
| Backend  | 8000      | 8000    |
| Frontend | 80        | 80      |

## 📦 Зависимости

### Python (requirements.txt)
- fastapi - Веб-фреймворк
- uvicorn - ASGI сервер
- openai - OpenAI API клиент
- httpx - HTTP клиент
- beautifulsoup4 - HTML парсер
- python-dotenv - Переменные окружения

### Frontend
- marked.js - Markdown рендеринг (CDN)

## 🔐 Безопасность

- `.env` файл в `.gitignore`
- API ключ не хардкодится
- CORS настроен
- Валидация входных данных

## 🚀 Деплой

Для продакшена:
1. Измените CORS настройки
2. Добавьте SSL/TLS
3. Настройте rate limiting
4. Используйте секреты Docker
5. Добавьте мониторинг

## 📊 Производительность

- Асинхронная обработка
- Стриминг результатов
- Кэширование статики
- Оптимизированные образы

## 🔄 Workflow

```
Пользователь → Frontend → Nginx → Backend → OpenAI API
                    ↑                  ↓
                    └──── SSE Stream ──┘
```

## 📈 Масштабирование

Для масштабирования:
- Добавьте load balancer
- Используйте Redis для кэша
- Настройте репликацию backend
- Добавьте CDN для статики

