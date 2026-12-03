import time
import metrics
import database
from seed_history import seed  # <--- импортируем функцию наполнения

if __name__ == "__main__":
    print("Запуск приложения в Docker (Headless режим)...")
    database.init_db()
    seed()  # <--- наполняем журналы, если они пусты
    metrics.start_server()
    print("HTTP-сервер метрик запущен на порту 8000")

    # Бесконечный цикл, чтобы контейнер не завершался
    while True:
        time.sleep(1)