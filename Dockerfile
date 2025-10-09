# Базовый образ Python
FROM python:3.13-slim

# Создаём рабочую директорию внутри контейнера
WORKDIR /app

# Копируем все файлы из репозитория в контейнер
COPY . /app

# Устанавливаем зависимости (если есть requirements.txt)
RUN if [ -f requirements.txt ]; then pip install --no-cache-dir -r requirements.txt; fi

# Временная проверка — выводим содержимое директории /app
RUN ls -la /app

# Команда для запуска бота
CMD ["python3", "locatorbot.py"]
