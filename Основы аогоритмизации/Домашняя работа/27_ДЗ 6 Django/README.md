# ДЗ 6 Django Личный кабинет игрового клуба

В этой папке выполнить:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py createsuperuser
.\.venv\Scripts\python.exe manage.py runserver 8011
```

Войти администратором в http://127.0.0.1:8011/admin/. В Users добавить player1, задать свой пароль, затем на странице изменения указать First name «Алексей» и сохранить. Пароль не публикуется в репозитории.

На /login/ используется AuthenticationForm и login(). Ошибка отображается текстом «Неверный логин или пароль». После успеха открывается /club/, приветствие берёт first_name из request.user. login_required отправляет гостя на /login/. Форма выхода использует POST с CSRF и logout(). GET /logout/ запрещён.

Проверка: python manage.py test. Проверяются неверный и верный пароль, приветствие, гость, выход, CSRF и создание player1 через админку в тестовой базе. Перед обычным запуском player1 создаётся вручную с собственным паролем.