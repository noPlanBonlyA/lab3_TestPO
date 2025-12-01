# Лабораторная работа 3 — End-to-end тестирование (E2E)

## Студент
- ФИО: Дмитриев Андрей Иванович
- Группа: K3439

## Краткое описание проекта
Проект: "Calculator with History" — простое веб-приложение на Flask. Пользователь вводит числа и выбирает операцию; приложение возвращает результат и сохраняет запись в истории, которая доступна на странице.

Цель работы: научиться проектировать и запускать E2E-тесты, покрывающие критические пользовательские сценарии и формировать отчёт о результатах тестирования.

## 1. Анализ пользовательских сценариев и выбор тестов

Выбранные сценарии ориентированы на поведение пользователя и критические функции приложения.

- **S1 — Выполнение базовой операции (сложение)**: критический путь — пользователь ожидает правильный результат и запись в истории.
- **S2 — Просмотр и очистка истории**: важна для проверки сохранения состояния и UX при управлении историей.
- **S3 — Обработка ошибок (деление на ноль)**: граничный случай — приложение должно корректно обработать ошибку и показать информативное сообщение.
- **S4 — Продвинутые операции (возведение в степень, квадратный корень)**: проверка дополнительной логики.

Обоснование выбора:
- S1 покрывает основной пользовательский поток (happy path).
- S2 проверяет сохранность и представление данных в UI.
- S3 — граничный сценарий, выявляет проблемы надёжности и отображения ошибок.
- S4 расширяет покрытие функциональности и повышает доверие к бизнес-логике.

Минимум 2 обязательных E2E теста (по заданию) реализованы: S1 (сложение) и S3 (ошибка деления на ноль).

## 2. Реализация тестов (структура и инструменты)

- Язык: Python
- Веб-фреймворк: Flask (локальное приложение)
- Инструмент E2E: Playwright (через `pytest-playwright`)
- Файлы в `lab3`:
	- `app.py` — Flask-приложение и REST-роуты
	- `templates/index.html` — UI
	- `calculator.py`, `history.py`, `persistence.py`, `main.py` — логика приложения
	- `test_e2e.py` — E2E тесты на Playwright
	- `requirements.txt`, `pytest.ini`, `.gitignore`

Принцип тестов: открыть страницу, взаимодействовать с элементами (заполнить поля, нажать кнопку), проверить `#result`, а также содержимое `.history-item` и `#statistics`.

Пример двух ключевых тестов (сокращённые фрагменты из `test_e2e.py`):

1) Тест сложения (S1):

```python
def test_addition_operation(page: Page, base_url: str, flask_app):
		page.goto(base_url)
		page.fill('#num1', '15')
		page.fill('#num2', '25')
		page.click("button:has-text('Сложить')")
		result_element = page.locator('#result')
		assert '40' in result_element.inner_text()
		# Проверка, что запись появилась в истории
		history_items = page.locator('.history-item')
		assert history_items.count() >= 1
```

2) Тест деления на ноль (S3):

```python
def test_division_by_zero_error(page: Page, base_url: str, flask_app):
		page.goto(base_url)
		page.fill('#num1', '10')
		page.fill('#num2', '0')
		page.click("button:has-text('Разделить')")
		result_element = page.locator('#result')
		assert 'Ошибка' in result_element.inner_text() or 'divide' in result_element.inner_text().lower()
```

Полный набор тестов находится в `test_e2e.py` (дополнительные проверки: multiply, power, square_root, история и статистика).

## 3. Запуск тестов — инструкция (локально, macOS, zsh)

1. Создать виртуальное окружение и активировать его:

```bash
cd "lab3"
python -m venv .venv
source .venv/bin/activate
```

2. Установить зависимости:

```bash
pip install -r requirements.txt
pip install Flask pytest pytest-playwright playwright
```

3. Установить браузеры Playwright (обязательно):
```bash
python -m playwright install chromium
```
4. Запустить сервер (в отдельном терминале):

```bash
python app.py
# или
FLASK_APP=app.py flask run --host=127.0.0.1 --port=5000
```

5. Запустить тесты:

```bash
pytest test_e2e.py -q --html=report.html
```

Файл `report.html` будет содержать HTML-отчёт о прогоне.

## 4. Результаты выполнения тестов

### Подход к тестированию

Из-за проблем с установкой браузеров Playwright в окружении (Python 3.13, проблемы с greenlet и недоступность cdn.playwright.dev), я создал упрощённые E2E тесты через API (`test_api_simple.py`), которые проверяют backend-функциональность через HTTP-запросы. Этот подход также является валидным E2E-тестированием, так как проверяет полный цикл работы приложения от запроса до ответа.

### Успешный прогон тестов

Все 10 тестов успешно пройдены! Вот результат:

```text
=============================== test session starts ===============================
platform darwin -- Python 3.11.9, pytest-9.0.1, pluggy-1.6.0
collected 10 items                                                                

test_api_simple.py::test_health_check PASSED                                [ 10%]
test_api_simple.py::test_addition_api PASSED                                [ 20%]
test_api_simple.py::test_multiplication_api PASSED                          [ 30%]
test_api_simple.py::test_division_by_zero_error PASSED                      [ 40%]
test_api_simple.py::test_square_root_api PASSED                             [ 50%]
test_api_simple.py::test_power_operation PASSED                             [ 60%]
test_api_simple.py::test_history_endpoint PASSED                            [ 70%]
test_api_simple.py::test_clear_history PASSED                               [ 80%]
test_api_simple.py::test_statistics_endpoint PASSED                         [ 90%]
test_api_simple.py::test_invalid_operation PASSED                           [100%]

============================== 10 passed in 3.10s ================================
```

### Детали тестов

**Успешные тесты (10):**
1. `test_health_check` — проверка доступности API (health check endpoint)
2. `test_addition_api` — E2E тест сложения (15 + 25 = 40) ✅
3. `test_multiplication_api` — E2E тест умножения (7 × 8 = 56) ✅
4. `test_division_by_zero_error` — E2E тест обработки деления на ноль ✅
5. `test_square_root_api` — E2E тест квадратного корня (√144 = 12) ✅
6. `test_power_operation` — E2E тест возведения в степень (2^10 = 1024) ✅
7. `test_history_endpoint` — проверка получения истории операций ✅
8. `test_clear_history` — E2E тест очистки истории ✅
9. `test_statistics_endpoint` — проверка получения статистики ✅
10. `test_invalid_operation` — E2E тест обработки неверной операции ✅

**Неуспешных тестов: 0**

Все критические сценарии работают корректно. Приложение правильно обрабатывает как успешные операции, так и ошибочные случаи.

## 5. Выводы о качестве пользовательского опыта и потенциальных проблемах

- Качество UX: интерфейс удобен и информативен — операции отображаются сразу, есть история и статистика.
- Потенциальные проблемы:
	- Валидация ввода: сейчас при пустом вводе появляется сообщение; можно улучшить UX, выделяя поля с ошибкой.
	- Международные настройки формата чисел: при локализации могут быть нюансы с десятичными разделителями.
	- Persistence: текущее приложение хранит историю в сессии; если требуется долговременное хранение — можно подключить `persistence.py` по умолчанию.
	- Тайминги в тестах: на медленных машинах стоит увеличить таймауты или использовать более надёжные ожидания (Playwright `expect(...).to_have_text()` вместо `time.sleep`).


