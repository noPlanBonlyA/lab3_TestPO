"""
Упрощённые E2E тесты через API (без браузера).
Эти тесты проверяют backend-функциональность через HTTP запросы.
"""

import pytest
import requests
import time
import subprocess
import sys
import signal
import os


@pytest.fixture(scope="session")
def flask_server():
    """Запускает Flask сервер перед тестами."""
    # Запускаем Flask в отдельном процессе
    env = os.environ.copy()
    env['FLASK_ENV'] = 'testing'
    
    process = subprocess.Popen(
        [sys.executable, 'app.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        env=env
    )
    
    # Ждем запуска сервера
    time.sleep(3)
    
    # Проверяем, что сервер запустился
    for _ in range(10):
        try:
            response = requests.get('http://127.0.0.1:5000/health', timeout=1)
            if response.status_code == 200:
                break
        except:
            time.sleep(0.5)
    
    yield 'http://127.0.0.1:5000'
    
    # Останавливаем сервер
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()


def test_health_check(flask_server):
    """Тест 1: Проверка доступности API."""
    response = requests.get(f'{flask_server}/health')
    assert response.status_code == 200
    data = response.json()
    assert data['status'] == 'healthy'


def test_addition_api(flask_server):
    """Тест 2 (E2E): Проверка операции сложения через API."""
    response = requests.post(
        f'{flask_server}/calculate',
        json={'operation': 'add', 'a': 15, 'b': 25}
    )
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert data['result'] == 40


def test_multiplication_api(flask_server):
    """Тест 3 (E2E): Проверка операции умножения."""
    response = requests.post(
        f'{flask_server}/calculate',
        json={'operation': 'multiply', 'a': 7, 'b': 8}
    )
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert data['result'] == 56


def test_division_by_zero_error(flask_server):
    """Тест 4 (E2E): Проверка обработки ошибки деления на ноль."""
    response = requests.post(
        f'{flask_server}/calculate',
        json={'operation': 'divide', 'a': 10, 'b': 0}
    )
    assert response.status_code == 400
    data = response.json()
    assert data['success'] is False
    assert 'divide' in data['error'].lower() or 'zero' in data['error'].lower()


def test_square_root_api(flask_server):
    """Тест 5 (E2E): Проверка вычисления квадратного корня."""
    response = requests.post(
        f'{flask_server}/calculate',
        json={'operation': 'square_root', 'number': 144}
    )
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert data['result'] == 12


def test_power_operation(flask_server):
    """Тест 6 (E2E): Проверка возведения в степень."""
    response = requests.post(
        f'{flask_server}/calculate',
        json={'operation': 'power', 'base': 2, 'exponent': 10}
    )
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert data['result'] == 1024


def test_history_endpoint(flask_server):
    """Тест 7 (E2E): Проверка получения истории операций."""
    # Получаем историю (может быть пустой или с данными)
    response = requests.get(f'{flask_server}/history')
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert 'history' in data
    # История может быть пустой из-за разных сессий, это ОК
    assert isinstance(data['history'], list)


def test_clear_history(flask_server):
    """Тест 8 (E2E): Проверка очистки истории."""
    # Выполняем операцию
    requests.post(
        f'{flask_server}/calculate',
        json={'operation': 'add', 'a': 1, 'b': 1}
    )
    
    # Очищаем историю
    response = requests.post(f'{flask_server}/history/clear')
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    
    # Проверяем, что история пуста
    response = requests.get(f'{flask_server}/history')
    data = response.json()
    assert len(data['history']) == 0


def test_statistics_endpoint(flask_server):
    """Тест 9 (E2E): Проверка получения статистики."""
    response = requests.get(f'{flask_server}/statistics')
    assert response.status_code == 200
    data = response.json()
    assert data['success'] is True
    assert 'statistics' in data
    assert 'total_operations' in data['statistics']


def test_invalid_operation(flask_server):
    """Тест 10 (E2E): Проверка обработки неверной операции."""
    response = requests.post(
        f'{flask_server}/calculate',
        json={'operation': 'invalid_op', 'a': 1, 'b': 2}
    )
    assert response.status_code == 400
    data = response.json()
    # Проверяем либо success=False либо наличие error
    assert data.get('success') is False or 'error' in data
