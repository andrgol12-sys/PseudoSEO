const API_URL = '/api';

// Элементы DOM
const urlInput = document.getElementById('urlInput');
const analyzeBtn = document.getElementById('analyzeBtn');
const btnText = document.querySelector('.btn-text');
const btnLoader = document.querySelector('.btn-loader');
const resultsSection = document.getElementById('resultsSection');
const logContainer = document.getElementById('logContainer');
const planSection = document.getElementById('planSection');
const planContainer = document.getElementById('planContainer');
const stepsSection = document.getElementById('stepsSection');
const stepsContainer = document.getElementById('stepsContainer');
const finalSection = document.getElementById('finalSection');
const finalResult = document.getElementById('finalResult');
const copyBtn = document.getElementById('copyBtn');

// Валидация URL
function isValidUrl(string) {
    try {
        const url = new URL(string);
        return url.protocol === 'http:' || url.protocol === 'https:';
    } catch (_) {
        return false;
    }
}

// Добавление записи в лог
function addLogEntry(message) {
    const entry = document.createElement('div');
    entry.className = 'log-entry';
    entry.textContent = `${new Date().toLocaleTimeString()} - ${message}`;
    logContainer.appendChild(entry);
    logContainer.scrollTop = logContainer.scrollHeight;
}

// Отображение плана анализа
function displayPlan(plan) {
    planContainer.innerHTML = '';
    plan.forEach(step => {
        const planItem = document.createElement('div');
        planItem.className = 'plan-item';
        planItem.innerHTML = `
            <div class="plan-item-title">Шаг ${step.step}: ${step.title}</div>
            <div class="plan-item-prompt">${step.prompt.substring(0, 150)}...</div>
        `;
        planContainer.appendChild(planItem);
    });
    planSection.style.display = 'block';
}

// Отображение результата шага
function displayStepResult(step, title, result) {
    const stepItem = document.createElement('div');
    stepItem.className = 'step-item';
    stepItem.innerHTML = `
        <h3>Шаг ${step}: ${title}</h3>
        <div class="step-item-content">${result}</div>
    `;
    stepsContainer.appendChild(stepItem);
    stepsSection.style.display = 'block';
}

// Отображение финального результата
function displayFinalResult(result) {
    // Используем marked.js для рендеринга markdown
    finalResult.innerHTML = marked.parse(result);
    finalSection.style.display = 'block';
    finalSection.scrollIntoView({ behavior: 'smooth' });
}

// Сброс интерфейса
function resetUI() {
    logContainer.innerHTML = '';
    planContainer.innerHTML = '';
    stepsContainer.innerHTML = '';
    finalResult.innerHTML = '';
    planSection.style.display = 'none';
    stepsSection.style.display = 'none';
    finalSection.style.display = 'none';
}

// Основная функция анализа
async function analyzeWebsite() {
    const url = urlInput.value.trim();

    if (!url) {
        alert('Пожалуйста, введите URL сайта');
        return;
    }

    if (!isValidUrl(url)) {
        alert('Пожалуйста, введите корректный URL (начинающийся с http:// или https://)');
        return;
    }

    // Сброс предыдущих результатов
    resetUI();

    // Показываем секцию результатов
    resultsSection.style.display = 'block';

    // Блокируем кнопку
    analyzeBtn.disabled = true;
    btnText.style.display = 'none';
    btnLoader.style.display = 'inline';

    addLogEntry('Начало анализа...');

    try {
        // Создаем EventSource для получения стрима
        const response = await fetch(`${API_URL}/analyze`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ url: url })
        });

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const reader = response.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const { done, value } = await reader.read();
            
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop(); // Сохраняем неполную строку

            for (const line of lines) {
                if (line.startsWith('data: ')) {
                    const data = line.slice(6);
                    
                    if (data.trim() === '') continue;

                    try {
                        const event = JSON.parse(data);

                        switch (event.type) {
                            case 'log':
                                addLogEntry(event.message);
                                break;

                            case 'plan':
                                displayPlan(event.data);
                                break;

                            case 'step_result':
                                displayStepResult(event.step, event.title, event.result);
                                break;

                            case 'final_result':
                                displayFinalResult(event.result);
                                addLogEntry('✅ Анализ успешно завершен!');
                                break;

                            case 'error':
                                addLogEntry(`❌ Ошибка: ${event.message}`);
                                alert(`Ошибка: ${event.message}`);
                                break;

                            case 'done':
                                // Завершение
                                break;
                        }
                    } catch (e) {
                        console.error('Error parsing event:', e, data);
                    }
                }
            }
        }

    } catch (error) {
        console.error('Error:', error);
        addLogEntry(`❌ Ошибка при выполнении анализа: ${error.message}`);
        alert(`Ошибка: ${error.message}`);
    } finally {
        // Разблокируем кнопку
        analyzeBtn.disabled = false;
        btnText.style.display = 'inline';
        btnLoader.style.display = 'none';
    }
}

// Копирование результата в буфер обмена
function copyToClipboard() {
    const text = finalResult.innerText;
    navigator.clipboard.writeText(text).then(() => {
        const originalText = copyBtn.textContent;
        copyBtn.textContent = '✅ Скопировано!';
        copyBtn.classList.add('copied');
        
        setTimeout(() => {
            copyBtn.textContent = originalText;
            copyBtn.classList.remove('copied');
        }, 2000);
    }).catch(err => {
        alert('Ошибка при копировании: ' + err);
    });
}

// Обработчики событий
analyzeBtn.addEventListener('click', analyzeWebsite);

urlInput.addEventListener('keypress', (e) => {
    if (e.key === 'Enter') {
        analyzeWebsite();
    }
});

copyBtn.addEventListener('click', copyToClipboard);

// Автофокус на поле ввода
urlInput.focus();

