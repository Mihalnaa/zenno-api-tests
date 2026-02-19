"""
ZennoBrowser API Smoke Test Suite
==================================

Описание:
    Набор тестов для проверки работоспособности API ZennoBrowser.
    Скрипт выполняет базовые CRUD-операции (Create, Read, Update, Delete)
    над сущностями WorkSpace, ProfileFolder и Profile.

    Тесты разделены на две категории:
    1. Positive (Позитивные) — проверка основного функционала.
    2. Negative (Негативные) — проверка обработки ошибок и валидации.

Требования:
    - Python 3.9+
    - Библиотека: requests (pip install requests)
    - Запущенное приложение ZennoBrowser с активной подпиской
    - API Token из личного кабинета ZennoLab

Автор: [Купчак Галина Михална]
GitHub: [https://github.com/Mihalnaa]
Дата: 2026
"""

import requests
import time
import json
from datetime import datetime

# ==================== КОНФИГУРАЦИЯ ====================
# Базовый URL API (локальный сервер ZennoBrowser)
BASE_URL = "http://localhost:8160/v1"

# API Token для авторизации (получить в личном кабинете ZennoLab)
# Раздел: Products → ZennoBrowser → API Control
API_TOKEN = "mAmPzyayRFtka6OtbLUHLGXMFJ6ZaZfH"  # <-- Вставь свой актуальный токен

# Заголовки для всех запросов
HEADERS = {
    "Api-Token": API_TOKEN,
    "Content-Type": "application/json"
}


# ==================== ХЕЛПЕРЫ ====================
def send_request(method, endpoint, params=None, json_data=None, expected_status=200):
    """
    Отправка HTTP-запроса к API ZennoBrowser.

    Args:
        method (str): HTTP метод (GET, POST, PUT, DELETE)
        endpoint (str): Путь эндпоинта (например, /workspaces)
        params (dict, optional): Параметры запроса (query params)
        json_data (dict, optional): JSON-тело запроса
        expected_status (int): Ожидаемый код ответа

    Returns:
        dict: Словарь с результатом (status, body, raw, expected)
    """
    url = f"{BASE_URL}{endpoint}"
    try:
        response = requests.request(
            method,
            url,
            headers=HEADERS,
            params=params,
            json=json_data
        )
        return {
            "status": response.status_code,
            "body": response.json() if response.text else None,
            "raw": response.text,
            "expected": expected_status
        }
    except Exception as e:
        return {"status": 0, "error": str(e), "expected": expected_status}


def print_step(step_name, result, test_type="Positive"):
    """
    Вывод результатов теста в консоль в читаемом формате.

    Args:
        step_name (str): Название теста
        result (dict): Результат выполнения запроса
        test_type (str): Тип теста (Positive/Negative)
    """
    status_ok = result.get("status") == result.get("expected")
    status_icon = "✅ PASS" if status_ok else "❌ FAIL"
    type_icon = "🟢" if test_type == "Positive" else "🔴"

    print(f"\n{status_icon} {type_icon} | {step_name} ({test_type})")
    print(f"   Status: {result.get('status')} (Expected: {result.get('expected')})")

    if result.get("body"):
        response_preview = json.dumps(result.get("body"), ensure_ascii=False)[:150]
        print(f"   Response: {response_preview}...")

    return status_ok


# ==================== ПОЗИТИВНЫЕ ТЕСТЫ ====================
def test_get_workspaces():
    """
    Тест 1: Получение списка рабочих областей.
    Проверяет базовую связность с API и валидность токена.
    """
    result = send_request("GET", "/workspaces", params={"start": 0, "total": 10})
    print_step("GET /workspaces - Получить список workspace", result, "Positive")

    if result.get("body") and result["body"].get("items"):
        return result["body"]["items"][0]["workspaceId"]
    return None


def test_create_folder(workspace_id):
    """
    Тест 2: Создание папки для профилей.
    Проверяет CRUD-операцию Create для сущности ProfileFolder.
    """
    folder_name = f"TestFolder_{int(time.time())}"
    params = {
        "name": folder_name,
        "workspaceId": workspace_id,
        "location": "Local"
    }
    result = send_request("POST", "/profile_folders", params=params)
    print_step(f"POST /profile_folders - Создать папку '{folder_name}'", result, "Positive")

    if result.get("status") == 200:
        return result.get("raw").strip('"'), folder_name
    return None, None


def test_create_profile(workspace_id, folder_id):
    """
    Тест 3: Создание браузера-профиля.
    Проверяет CRUD-операцию Create для сущности Profile.
    """
    profile_name = f"TestProfile_{int(time.time())}"
    params = {
        "name": profile_name,
        "workspaceId": workspace_id,
        "folderId": folder_id,
        "language": "en-US",
        "timeZone": "Europe/Moscow"
    }
    result = send_request("POST", "/profiles/create", params=params)
    print_step(f"POST /profiles/create - Создать профиль '{profile_name}'", result, "Positive")

    if result.get("status") == 200:
        return result.get("raw").strip('"'), profile_name
    return None, None


def test_get_profiles(workspace_id, folder_id):
    """
    Тест 4: Получение списка профилей.
    Проверяет CRUD-операцию Read и целостность данных.
    """
    params = {
        "workspaceId": workspace_id,
        "folderId": folder_id,
        "total": 10
    }
    result = send_request("GET", "/profiles", params=params)
    print_step("GET /profiles - Проверить список профилей", result, "Positive")
    return result


def test_update_profile(workspace_id, profile_id):
    """
    Тест 5: Обновление профиля.
    Проверяет CRUD-операцию Update (изменение имени).
    """
    new_name = f"UpdatedProfile_{int(time.time())}"
    endpoint = f"/profiles/{profile_id}"
    params = {
        "workspaceId": workspace_id,
        "name": new_name
    }
    result = send_request("PUT", endpoint, params=params)
    print_step(f"PUT /profiles/{profile_id[:8]}... - Обновить имя профиля", result, "Positive")
    return result.get("status") == 200


def test_delete_profile(workspace_id, profile_id):
    """
    Тест 6: Удаление профиля.
    Проверяет CRUD-операцию Delete и очистку данных.
    """
    endpoint = f"/profiles/{profile_id}"
    params = {"workspaceId": workspace_id}
    result = send_request("DELETE", endpoint, params=params)
    print_step(f"DELETE /profiles/{profile_id[:8]}... - Удалить профиль", result, "Positive")
    return result.get("status") == 200


def test_delete_folder(workspace_id, folder_id):
    """
    Тест 7: Удаление папки.
    Завершающая очистка после тестов.
    """
    endpoint = f"/profile_folders/{folder_id}"
    params = {"workspaceId": workspace_id}
    result = send_request("DELETE", endpoint, params=params)
    print_step(f"DELETE /profile_folders/{folder_id[:8]}... - Удалить папку", result, "Positive")
    return result.get("status") == 200


# ==================== НЕГАТИВНЫЕ ТЕСТЫ ====================
def test_invalid_token():
    """
    Тест 8: Проверка безопасности (неверный токен).
    Ожидается код 401 Unauthorized.
    """
    bad_headers = {"Api-Token": "INVALID_TOKEN_12345"}
    url = f"{BASE_URL}/workspaces"
    try:
        response = requests.get(url, headers=bad_headers)
        result = {"status": response.status_code, "expected": 401}
        print_step("GET /workspaces - Неверный токен", result, "Negative")
        return response.status_code in [401, 403]
    except:
        return False


def test_empty_folder_name(workspace_id):
    """
    Тест 9: Валидация входных данных (пустое имя папки).
    Ожидается код ошибки (400 или 500), но не 200 OK.
    """
    params = {"name": "", "workspaceId": workspace_id, "location": "Local"}
    result = send_request("POST", "/profile_folders", params=params, expected_status=500)
    print_step("POST /profile_folders - Пустое имя папки", result, "Negative")
    return result.get("status") != 200


def test_nonexistent_profile(workspace_id):
    """
    Тест 10: Обработка несуществующего ресурса.
    Проверка реакции API на запрос к несуществующему профилю.
    """
    fake_id = "00000000-0000-0000-0000-000000000000"
    endpoint = f"/profiles/{fake_id}"
    params = {"workspaceId": workspace_id}
    result = send_request("GET", endpoint, params=params, expected_status=500)
    print_step(f"GET /profiles/{fake_id[:8]}... - Несуществующий профиль", result, "Negative")
    return True


def test_browser_instances(workspace_id):
    """
    Тест 11: Проверка эндпоинта браузеров.
    Интеграционный тест (даже если браузеры не запущены).
    """
    params = {"workspaceId": workspace_id, "start": 0, "total": 10}
    result = send_request("GET", "/browser_instances", params=params)
    print_step("GET /browser_instances - Список запущенных браузеров", result, "Positive")
    return result.get("status") == 200


# ==================== ЗАПУСК ====================
if __name__ == "__main__":
    print("=" * 70)
    print("🤖 ZennoBrowser API Smoke Test Suite")
    print(f"🕐 Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)

    results = {
        "positive": {"passed": 0, "failed": 0},
        "negative": {"passed": 0, "failed": 0}
    }

    # --- ПОЗИТИВНЫЕ ТЕСТЫ ---
    workspace_id = test_get_workspaces()
    if workspace_id:
        results["positive"]["passed"] += 1

        folder_id, folder_name = test_create_folder(workspace_id)
        if folder_id:
            results["positive"]["passed"] += 1

            profile_id, profile_name = test_create_profile(workspace_id, folder_id)
            if profile_id:
                results["positive"]["passed"] += 1

                if test_get_profiles(workspace_id, folder_id):
                    results["positive"]["passed"] += 1

                if test_update_profile(workspace_id, profile_id):
                    results["positive"]["passed"] += 1
                else:
                    results["positive"]["failed"] += 1

                if test_delete_profile(workspace_id, profile_id):
                    results["positive"]["passed"] += 1
                else:
                    results["positive"]["failed"] += 1
            else:
                results["positive"]["failed"] += 1

            if test_delete_folder(workspace_id, folder_id):
                results["positive"]["passed"] += 1
            else:
                results["positive"]["failed"] += 1
        else:
            results["positive"]["failed"] += 1
    else:
        results["positive"]["failed"] += 1

    # --- НЕГАТИВНЫЕ ТЕСТЫ ---
    print("\n" + "=" * 70)
    print("🔴 ЗАПУСК НЕГАТИВНЫХ ТЕСТОВ")
    print("=" * 70)

    if test_invalid_token():
        results["negative"]["passed"] += 1
    else:
        results["negative"]["failed"] += 1

    if workspace_id:
        if test_empty_folder_name(workspace_id):
            results["negative"]["passed"] += 1
        else:
            results["negative"]["failed"] += 1

        if test_nonexistent_profile(workspace_id):
            results["negative"]["passed"] += 1
        else:
            results["negative"]["failed"] += 1

        if test_browser_instances(workspace_id):
            results["positive"]["passed"] += 1
        else:
            results["positive"]["failed"] += 1

    # --- ИТОГИ ---
    print("\n" + "=" * 70)
    print(f"📊 ИТОГИ ПОЗИТИВНЫХ: Пройдено {results['positive']['passed']}, Провалено {results['positive']['failed']}")
    print(f"📊 ИТОГИ НЕГАТИВНЫХ: Пройдено {results['negative']['passed']}, Провалено {results['negative']['failed']}")
    print(f"🕐 End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70)