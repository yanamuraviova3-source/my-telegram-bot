# Используем официальный Python образ
FROM python:3.13-slim

# Создаём рабочую директорию
WORKDIR /app

# Копируем все файлы репозитория в контейнер
COPY . /app

# Устанавливаем зависимости, если есть файл requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# Команда для запуска бота
CMD ["python3", "c:/Users/ppant/ChillLocator/locatorbot.py"]

