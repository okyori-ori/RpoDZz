# Список задач на FastAPI

В этой папке:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8010
```

Открыть http://127.0.0.1:8010/docs. GET / возвращает приветствие, POST /tasks создаёт задачу со статусом 201, GET /tasks возвращает список. TaskCreate содержит title от 1 до 100 символов и completed=False по умолчанию. Задачи хранятся в Python-списке, перезапуск очищает их. Использовать один процесс сервера.

Проверка: python tests.py. В /docs нужно выполнить два POST, затем GET /tasks и POST с пустым title. Ожидаемые статусы 201, 200 и 422. Скриншоты ручной проверки пока не приложены.