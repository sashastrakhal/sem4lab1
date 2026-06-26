#!/bin/bash
# Скрипт для встановлення PostgreSQL 16, запуску та створення БД

set -e  # зупинитись при помилці

echo "=== 1. Встановлення PostgreSQL 16 ==="
sudo apt install postgresql-16 -y

echo "=== 2. Запуск PostgreSQL ==="
sudo pg_ctlcluster 16 main start
# або: sudo systemctl start postgresql

echo "=== 3. Створення бази даних 'kcal_tracker_db' ==="
sudo -u postgres psql -c "CREATE DATABASE kcal_tracker_db;"
sudo -u postgres psql -c "ALTER USER postgres PASSWORD 'postgres';"

echo "=== 4. Перевірка підключення ==="
psql -h localhost -U postgres -d kcal_tracker_db -c "\\conninfo"

echo ""
echo "✅ PostgreSQL 16 налаштовано! База 'kcal_tracker_db' готова."
echo "Тепер виконайте міграції Django:"
echo "  cd kcal_project && source ../venv/bin/activate && python manage.py migrate"
