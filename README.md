# CRM Салона красоты

Веб-приложение с разделением на REST API бэкенд и клиентский фронтенд для цифровизации процессов салона красоты: ведения базы клиентов, оформления записей к мастерам и автоматического подсчета выручки.

## Стек технологий
- **Backend:** Python, Flask, SQLite
- **Frontend:** HTML5, CSS3, Vanilla JavaScript (Fetch API)

## Запуск проекта локально

1. Клонируйте репозиторий и перейдите в папку проекта:
   ```bash
  git clone https://github.com/vgrishagina2012-debug/beauty-salon-crm.git
   cd beauty-salon-crm
   ```

2. Создайте виртуальное окружение и установите зависимости:
   ```bash
   py -m venv .venv
   .venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

3. Запустите сервер:
   ```bash
   .venv\Scripts\python.exe backend/app.py
   ```

4. Откройте в браузере: `http://127.0.0.1:5000`