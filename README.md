# ZennoBrowser API Smoke Tests

Набор автоматизированных тестов для проверки API продукта ZennoBrowser.

## 📋 Описание

Скрипт выполняет базовое тестирование API через HTTP-запросы:
- ✅ **Positive Tests:** CRUD-операции (создание, чтение, обновление, удаление)
- ✅ **Negative Tests:** Проверка валидации и обработки ошибок
- ✅ **Security:** Проверка авторизации по токену

## 🛠 Требования

- Python 3.9+
- ZennoBrowser (установлен и запущен)
- API Token (из личного кабинета https://zennolab.com/ru/products/zennobrowser/ ZennoBrowser в разделе  API Control временный)

## 🚀 Установка и запуск

# 1. Скачиваем проект с GitHub 
git clone https://github.com/Mihalnaa/zenno-api-tests.git

# 2. Заходим внутрь скачанной папки 
cd zenno-api-tests

# 3. Теперь можно устанавливать библиотеки и запускать тесты
pip install -r requirements.txt
python zenno_api_smoke_tests.py