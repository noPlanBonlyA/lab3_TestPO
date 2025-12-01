"""
E2E тесты для веб-приложения Calculator with History.
Используется Playwright для автоматизации браузера.
"""

import pytest
from playwright.sync_api import Page, expect
import time
import subprocess
import sys
import os


@pytest.fixture(scope="session")
def flask_app():
    """Запускает Flask приложение перед тестами и останавливает после."""
    # Запускаем Flask приложение в отдельном процессе
    env = os.environ.copy()
    env['FLASK_ENV'] = 'testing'
    
    process = subprocess.Popen(
        [sys.executable, 'app.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env
    )
    
    # Ждем, пока приложение запустится
    time.sleep(2)
    
    yield
    
    # Останавливаем приложение после тестов
    process.terminate()
    process.wait()


@pytest.fixture
def base_url():
    """URL тестируемого приложения."""
    return "http://127.0.0.1:5000"


class TestCalculatorBasicOperations:
    """Тесты базовых математических операций калькулятора."""
    
    def test_addition_operation(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 1: Проверка выполнения операции сложения.
        
        Сценарий:
        1. Пользователь открывает веб-калькулятор
        2. Вводит два числа: 15 и 25
        3. Нажимает кнопку "Сложить"
        4. Видит правильный результат: 40
        5. Результат отображается в истории операций
        """
        # Шаг 1: Открываем главную страницу
        page.goto(base_url)
        
        # Проверяем, что страница загрузилась
        expect(page.locator("h1")).to_contain_text("Калькулятор")
        
        # Шаг 2: Вводим числа
        page.fill("#num1", "15")
        page.fill("#num2", "25")
        
        # Шаг 3: Нажимаем кнопку сложения
        page.click("button:has-text('Сложить')")
        
        # Шаг 4: Проверяем результат
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("40", timeout=5000)
        expect(result_element).to_have_class("success")
        
        # Шаг 5: Проверяем, что операция появилась в истории
        time.sleep(1)  # Даем время на обновление истории
        history_items = page.locator(".history-item")
        expect(history_items.first).to_be_visible()
        expect(history_items.first).to_contain_text("add")
        expect(history_items.first).to_contain_text("40")
    
    def test_division_operation(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 2: Проверка операции деления.
        
        Сценарий:
        1. Пользователь открывает калькулятор
        2. Вводит числа: 100 и 4
        3. Нажимает кнопку "Разделить"
        4. Видит результат: 25
        """
        page.goto(base_url)
        
        # Вводим числа для деления
        page.fill("#num1", "100")
        page.fill("#num2", "4")
        
        # Выполняем деление
        page.click("button:has-text('Разделить')")
        
        # Проверяем результат
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("25", timeout=5000)
        expect(result_element).to_have_class("success")
    
    def test_multiplication_operation(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 3: Проверка операции умножения.
        
        Сценарий:
        1. Пользователь вводит числа 7 и 8
        2. Нажимает кнопку "Умножить"
        3. Получает результат 56
        """
        page.goto(base_url)
        
        page.fill("#num1", "7")
        page.fill("#num2", "8")
        page.click("button:has-text('Умножить')")
        
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("56", timeout=5000)


class TestCalculatorAdvancedOperations:
    """Тесты продвинутых математических операций."""
    
    def test_power_operation(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 4: Проверка возведения в степень.
        
        Сценарий:
        1. Пользователь вводит основание 2 и показатель 10
        2. Нажимает кнопку возведения в степень
        3. Получает результат 1024
        """
        page.goto(base_url)
        
        page.fill("#base", "2")
        page.fill("#exponent", "10")
        page.click("button:has-text('x^y')")
        
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("1024", timeout=5000)
    
    def test_square_root_operation(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 5: Проверка извлечения квадратного корня.
        
        Сценарий:
        1. Пользователь вводит число 144
        2. Нажимает кнопку извлечения квадратного корня
        3. Получает результат 12
        """
        page.goto(base_url)
        
        page.fill("#sqrt-num", "144")
        page.click("button:has-text('√')")
        
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("12", timeout=5000)


class TestCalculatorErrorHandling:
    """Тесты обработки ошибок и граничных случаев."""
    
    def test_division_by_zero_error(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 6: Проверка обработки деления на ноль.
        
        Сценарий:
        1. Пользователь пытается разделить число на 0
        2. Система показывает сообщение об ошибке
        3. Операция не выполняется
        """
        page.goto(base_url)
        
        page.fill("#num1", "10")
        page.fill("#num2", "0")
        page.click("button:has-text('Разделить')")
        
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("Ошибка", timeout=5000)
        expect(result_element).to_have_class("error")
        expect(result_element).to_contain_text("divide by zero")
    
    def test_square_root_of_negative_number(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 7: Проверка обработки квадратного корня из отрицательного числа.
        
        Сценарий:
        1. Пользователь пытается извлечь корень из -25
        2. Система показывает сообщение об ошибке
        """
        page.goto(base_url)
        
        page.fill("#sqrt-num", "-25")
        page.click("button:has-text('√')")
        
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("Ошибка", timeout=5000)
        expect(result_element).to_have_class("error")
    
    def test_empty_input_validation(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 8: Проверка валидации пустых полей ввода.
        
        Сценарий:
        1. Пользователь не вводит числа
        2. Нажимает кнопку операции
        3. Видит сообщение об ошибке
        """
        page.goto(base_url)
        
        # Не вводим числа, сразу нажимаем кнопку
        page.click("button:has-text('Сложить')")
        
        result_element = page.locator("#result")
        expect(result_element).to_contain_text("Введите оба числа", timeout=5000)
        expect(result_element).to_have_class("error")


class TestCalculatorHistory:
    """Тесты функциональности истории операций."""
    
    def test_history_accumulation(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 9: Проверка накопления истории операций.
        
        Сценарий:
        1. Пользователь выполняет несколько операций подряд
        2. Все операции отображаются в истории
        3. История показывает операции в обратном порядке (новые сверху)
        """
        page.goto(base_url)
        
        # Выполняем несколько операций
        operations = [
            ("#num1", "5", "#num2", "3", "Сложить"),
            ("#num1", "10", "#num2", "2", "Умножить"),
            ("#num1", "20", "#num2", "4", "Вычесть"),
        ]
        
        for field1, val1, field2, val2, button_text in operations:
            page.fill(field1, val1)
            page.fill(field2, val2)
            page.click(f"button:has-text('{button_text}')")
            time.sleep(0.5)  # Небольшая задержка между операциями
        
        # Проверяем, что в истории есть минимум 3 элемента
        time.sleep(1)
        history_items = page.locator(".history-item")
        expect(history_items).to_have_count(3, timeout=5000)
    
    def test_clear_history_functionality(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 10: Проверка очистки истории операций.
        
        Сценарий:
        1. Пользователь выполняет несколько операций
        2. Нажимает кнопку "Очистить историю"
        3. Подтверждает действие
        4. История очищается полностью
        """
        page.goto(base_url)
        
        # Выполняем операцию
        page.fill("#num1", "10")
        page.fill("#num2", "5")
        page.click("button:has-text('Сложить')")
        time.sleep(1)
        
        # Проверяем, что история не пуста
        history_items = page.locator(".history-item")
        expect(history_items.first).to_be_visible()
        
        # Очищаем историю (обрабатываем диалог подтверждения)
        page.on("dialog", lambda dialog: dialog.accept())
        page.click("button:has-text('Очистить')")
        
        time.sleep(1)
        
        # Проверяем, что история пуста
        empty_message = page.locator("text=История пуста")
        expect(empty_message).to_be_visible(timeout=5000)


class TestCalculatorStatistics:
    """Тесты функциональности статистики."""
    
    def test_statistics_update(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 11: Проверка обновления статистики.
        
        Сценарий:
        1. Пользователь выполняет операции
        2. Статистика обновляется автоматически
        3. Отображается правильное количество операций
        """
        page.goto(base_url)
        
        # Выполняем несколько операций
        page.fill("#num1", "5")
        page.fill("#num2", "3")
        page.click("button:has-text('Сложить')")
        time.sleep(0.5)
        
        page.fill("#num1", "10")
        page.fill("#num2", "2")
        page.click("button:has-text('Умножить')")
        time.sleep(1)
        
        # Проверяем статистику
        stats_section = page.locator("#statistics")
        expect(stats_section).to_contain_text("Всего операций")
        expect(stats_section).to_contain_text("2")


class TestCalculatorUserExperience:
    """Тесты пользовательского опыта."""
    
    def test_complete_user_workflow(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 12: Полный пользовательский сценарий.
        
        Сценарий (критический путь пользователя):
        1. Пользователь открывает калькулятор
        2. Выполняет несколько разных операций
        3. Просматривает историю
        4. Проверяет статистику
        5. Пробует ошибочную операцию
        6. Очищает историю
        
        Этот тест проверяет весь жизненный цикл работы с приложением.
        """
        page.goto(base_url)
        
        # Шаг 1: Проверяем, что интерфейс загрузился
        expect(page.locator("h1")).to_be_visible()
        
        # Шаг 2: Выполняем математические операции
        # Сложение
        page.fill("#num1", "100")
        page.fill("#num2", "50")
        page.click("button:has-text('Сложить')")
        time.sleep(0.5)
        
        # Возведение в степень
        page.fill("#base", "3")
        page.fill("#exponent", "3")
        page.click("button:has-text('x^y')")
        time.sleep(0.5)
        
        # Квадратный корень
        page.fill("#sqrt-num", "81")
        page.click("button:has-text('√')")
        time.sleep(1)
        
        # Шаг 3: Проверяем историю
        history_items = page.locator(".history-item")
        expect(history_items).to_have_count(3, timeout=5000)
        
        # Шаг 4: Проверяем статистику
        stats_section = page.locator("#statistics")
        expect(stats_section).to_contain_text("3")  # 3 операции
        
        # Шаг 5: Пробуем ошибочную операцию (деление на 0)
        page.fill("#num1", "50")
        page.fill("#num2", "0")
        page.click("button:has-text('Разделить')")
        time.sleep(0.5)
        
        result_element = page.locator("#result")
        expect(result_element).to_have_class("error")
        
        # Шаг 6: Обновляем историю
        page.click("button:has-text('Обновить')")
        time.sleep(0.5)
        
        # История должна содержать только успешные операции (3)
        expect(history_items).to_have_count(3, timeout=5000)
        
        # Шаг 7: Очищаем историю
        page.on("dialog", lambda dialog: dialog.accept())
        page.click("button:has-text('Очистить')")
        time.sleep(1)
        
        # Проверяем, что история пуста
        empty_message = page.locator("text=История пуста")
        expect(empty_message).to_be_visible()
    
    def test_interface_responsiveness(self, page: Page, base_url: str, flask_app):
        """
        E2E Тест 13: Проверка отзывчивости интерфейса.
        
        Сценарий:
        1. Проверяем, что все основные элементы интерфейса видимы
        2. Проверяем доступность всех кнопок
        """
        page.goto(base_url)
        
        # Проверяем видимость ключевых элементов
        expect(page.locator("h1")).to_be_visible()
        expect(page.locator("#num1")).to_be_visible()
        expect(page.locator("#num2")).to_be_visible()
        expect(page.locator("button:has-text('Сложить')")).to_be_visible()
        expect(page.locator("button:has-text('Вычесть')")).to_be_visible()
        expect(page.locator("button:has-text('Умножить')")).to_be_visible()
        expect(page.locator("button:has-text('Разделить')")).to_be_visible()
        expect(page.locator("#result")).to_be_visible()
        expect(page.locator("#history")).to_be_visible()
        expect(page.locator("#statistics")).to_be_visible()
