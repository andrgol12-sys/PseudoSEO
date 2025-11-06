import os
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, HttpUrl
from dotenv import load_dotenv
import httpx
from bs4 import BeautifulSoup
import json
import asyncio
from openai import AsyncOpenAI
from typing import AsyncGenerator

# Загрузка переменных окружения
load_dotenv()

app = FastAPI(title="SEO-ядро генератор")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Инициализация OpenAI клиента
client = AsyncOpenAI(
    api_key=os.getenv("OPENAI_API_KEY"),
    base_url=os.getenv("OPENAI_API_BASE", "https://api.openai.com/v1")
)
MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


class AnalyzeRequest(BaseModel):
    url: HttpUrl


async def fetch_page_content(url: str) -> str:
    """Получение HTML содержимого страницы"""
    try:
        async with httpx.AsyncClient(timeout=30.0, follow_redirects=True) as client:
            response = await client.get(url)
            response.raise_for_status()
            
            # Парсинг HTML
            soup = BeautifulSoup(response.text, 'lxml')
            
            # Удаление скриптов и стилей
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Получение текста
            text = soup.get_text(separator='\n', strip=True)
            
            # Ограничение размера (макс 15000 символов для контекста)
            if len(text) > 15000:
                text = text[:15000] + "..."
            
            # Получение мета-информации
            title = soup.find('title')
            title_text = title.string if title else "Без заголовка"
            
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            meta_description = meta_desc['content'] if meta_desc and 'content' in meta_desc.attrs else ""
            
            h1_tags = [h1.get_text(strip=True) for h1 in soup.find_all('h1')]
            
            result = f"""
МЕТАДАННЫЕ СТРАНИЦЫ:
Заголовок: {title_text}
Мета-описание: {meta_description}
H1 заголовки: {', '.join(h1_tags) if h1_tags else 'Отсутствуют'}

СОДЕРЖИМОЕ СТРАНИЦЫ:
{text}
"""
            return result
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Ошибка при получении страницы: {str(e)}")


async def get_analysis_plan(url: str) -> list:
    """Получение плана анализа от ChatGPT"""
    system_prompt = """Ты - эксперт по SEO-анализу. Составь детальный план анализа сайта для создания SEO-ядра.
    
План должен содержать 5-6 шагов. Каждый шаг - это отдельный промпт для анализа разных аспектов сайта.

Верни результат ТОЛЬКО в формате JSON массива, где каждый элемент имеет структуру:
{
    "step": номер шага,
    "title": "Краткое название шага",
    "prompt": "Детальный промпт для анализа этого аспекта"
}

Шаги должны покрывать:
1. Анализ тематики и ниши сайта
2. Определение целевой аудитории
3. Анализ текущих ключевых слов на странице
4. Конкурентный анализ и поиск семантических кластеров
5. Формирование списка целевых ключевых слов
6. Анализ коммерческих и информационных запросов

Промпты должны быть конкретными и содержать указание, что нужно анализировать предоставленный контент страницы."""

    user_prompt = f"Создай план SEO-анализа для сайта: {url}"
    
    try:
        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.7
        )
        
        content = response.choices[0].message.content
        
        # Извлечение JSON из ответа
        if "```json" in content:
            content = content.split("```json")[1].split("```")[0].strip()
        elif "```" in content:
            content = content.split("```")[1].split("```")[0].strip()
        
        plan = json.loads(content)
        return plan
    except json.JSONDecodeError as e:
        raise HTTPException(status_code=500, detail=f"Ошибка парсинга плана: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка при создании плана: {str(e)}")


async def execute_step(step_info: dict, page_content: str) -> str:
    """Выполнение одного шага анализа"""
    try:
        prompt = f"""{step_info['prompt']}

КОНТЕНТ СТРАНИЦЫ ДЛЯ АНАЛИЗА:
{page_content}

Проанализируй предоставленный контент и дай конкретные результаты анализа."""

        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Ты - эксперт по SEO. Проводи детальный анализ и давай конкретные результаты."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        return f"Ошибка при выполнении шага: {str(e)}"


async def generate_final_seo_core(url: str, steps_results: list) -> str:
    """Финальная генерация SEO-ядра на основе всех промежуточных результатов"""
    try:
        combined_results = "\n\n".join([
            f"ШАГ {i+1}: {result['title']}\n{result['result']}"
            for i, result in enumerate(steps_results)
        ])
        
        final_prompt = f"""На основе всех проведенных анализов создай финальное SEO-ядро для сайта {url}.

РЕЗУЛЬТАТЫ АНАЛИЗА:
{combined_results}

Сформируй структурированное SEO-ядро, которое должно включать:

1. **ОСНОВНЫЕ КЛАСТЕРЫ ЗАПРОСОВ** (3-5 тематических групп)
2. **ВЫСОКОЧАСТОТНЫЕ ЗАПРОСЫ** (5-10 запросов с высокой частотностью)
3. **СРЕДНЕЧАСТОТНЫЕ ЗАПРОСЫ** (10-15 запросов)
4. **НИЗКОЧАСТОТНЫЕ/ДЛИННОХВОСТЫЕ ЗАПРОСЫ** (10-20 запросов)
5. **КОММЕРЧЕСКИЕ ЗАПРОСЫ** (запросы с намерением покупки)
6. **ИНФОРМАЦИОННЫЕ ЗАПРОСЫ** (запросы для контент-маркетинга)

Для каждого кластера укажи:
- Название кластера
- Основные ключевые слова (с примерной частотностью, если можешь оценить)
- Рекомендации по использованию

Оформи результат в удобном структурированном виде с использованием markdown."""

        response = await client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": "Ты - эксперт по SEO. Создай профессиональное SEO-ядро на основе проведенного анализа."},
                {"role": "user", "content": final_prompt}
            ],
            temperature=0.7
        )
        
        return response.choices[0].message.content
    except Exception as e:
        return f"Ошибка при генерации финального SEO-ядра: {str(e)}"


async def stream_analysis(url: str) -> AsyncGenerator[str, None]:
    """Стриминг процесса анализа"""
    try:
        # Шаг 1: Получение контента страницы
        yield f"data: {json.dumps({'type': 'log', 'message': 'Получение содержимого страницы...'}, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0.1)
        
        page_content = await fetch_page_content(str(url))
        yield f"data: {json.dumps({'type': 'log', 'message': '✓ Страница успешно загружена и обработана'}, ensure_ascii=False)}\n\n"
        
        # Шаг 2: Получение плана анализа
        yield f"data: {json.dumps({'type': 'log', 'message': 'Создание плана SEO-анализа...'}, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0.1)
        
        plan = await get_analysis_plan(str(url))
        yield f"data: {json.dumps({'type': 'log', 'message': f'✓ План создан: {len(plan)} шагов анализа'}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'type': 'plan', 'data': plan}, ensure_ascii=False)}\n\n"
        
        # Шаг 3: Выполнение каждого шага плана
        steps_results = []
        for i, step in enumerate(plan):
            step_num = step.get('step', i + 1)
            step_title = step.get('title', f'Шаг {step_num}')
            
            yield f"data: {json.dumps({'type': 'log', 'message': f'Выполнение шага {step_num}: {step_title}...'}, ensure_ascii=False)}\n\n"
            await asyncio.sleep(0.1)
            
            result = await execute_step(step, page_content)
            steps_results.append({
                'step': step_num,
                'title': step_title,
                'result': result
            })
            
            yield f"data: {json.dumps({'type': 'step_result', 'step': step_num, 'title': step_title, 'result': result}, ensure_ascii=False)}\n\n"
            yield f"data: {json.dumps({'type': 'log', 'message': f'✓ Шаг {step_num} завершен'}, ensure_ascii=False)}\n\n"
        
        # Шаг 4: Финальная генерация SEO-ядра
        yield f"data: {json.dumps({'type': 'log', 'message': 'Генерация финального SEO-ядра...'}, ensure_ascii=False)}\n\n"
        await asyncio.sleep(0.1)
        
        final_result = await generate_final_seo_core(str(url), steps_results)
        yield f"data: {json.dumps({'type': 'final_result', 'result': final_result}, ensure_ascii=False)}\n\n"
        yield f"data: {json.dumps({'type': 'log', 'message': '✓ Анализ завершен!'}, ensure_ascii=False)}\n\n"
        
        yield "data: {\"type\": \"done\"}\n\n"
        
    except Exception as e:
        yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"


@app.get("/")
async def root():
    """Главная страница"""
    return {"message": "SEO-ядро генератор API"}


@app.post("/analyze")
async def analyze(request: AnalyzeRequest):
    """Эндпоинт для анализа сайта и генерации SEO-ядра (со стримингом)"""
    return StreamingResponse(
        stream_analysis(request.url),
        media_type="text/event-stream"
    )


@app.get("/health")
async def health():
    """Проверка здоровья сервиса"""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

