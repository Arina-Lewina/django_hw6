# django_hw6 — «Django REST Framework»

ДЗ-6 курса Django: API на DRF поверх предыдущих ДЗ
(приложения `employees` и `workplaces`).

## API (ДЗ-6)

Все эндпоинты API начинаются с `/api/v1/`.

### Список эндпоинтов

| Метод | Адрес | Доступ |
| --- | --- | --- |
| GET | `/api/v1/employees/` | список сотрудников, пагинация по 10 (`?page=2`) |
| GET | `/api/v1/employees/?skills=SQL,HTML` | фильтрация по навыкам (любой из перечисленных) |
| GET | `/api/v1/employees/?min_tenure=400&max_tenure=800` | фильтрация по стажу в днях |
| POST | `/api/v1/employees/` | добавление сотрудника — только администратор |
| GET | `/api/v1/employees/<id>/` | подробное личное дело — доступно всем |
| PUT / PATCH | `/api/v1/employees/<id>/` | изменение — только администратор |
| PATCH | `/api/v1/employees/<id>/move/` | перемещение за стол (`{"desk_number": N}`) — смотритель и администратор |
| DELETE | `/api/v1/employees/<id>/` | удаление — только администратор |
| POST | `/api/v1/auth/jwt/create/` | получение JWT: `{"username": ..., "password": ...}` |
| POST | `/api/v1/auth/jwt/refresh/` | обновление токена по `refresh` |
| POST | `/api/v1/auth/jwt/verify/` | проверка токена |
| GET | `/api/v1/auth/users/me/` | профиль текущего пользователя (Djoser) |

Заголовок для авторизованных запросов: `Authorization: Bearer <access-token>`.

### Роли и права

- **Посетитель** (без авторизации) — просмотр списка и карточек
  сотрудников, фильтрация.
- **Смотритель** — перемещает сотрудников между столами:
  `PATCH /api/v1/employees/<id>/move/`.
- **Администратор** (is_staff) — добавление, изменение, удаление
  сотрудников, а также перемещение между столами.

Права реализованы кастомным классом `EmployeePermission`
(`employees/api/permissions.py`) и правом `move_employee` на модель
`Employee`. Учётная запись смотрителя создаётся командой `seed_demo`:
логин `watchman`, пароль `watchman12345` (входит в группу
«Смотритель» с правом перемещения). Администратор создаётся
`createsuperuser`.

### Примеры запросов (curl)

```bash
# Токен администратора
curl -X POST http://127.0.0.1:8000/api/v1/auth/jwt/create/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin12345"}'

# Список сотрудников с пагинацией (доступно всем)
curl http://127.0.0.1:8000/api/v1/employees/

# Фильтрация по навыку и стажу
curl "http://127.0.0.1:8000/api/v1/employees/?skills=SQL&min_tenure=400"

# Добавление сотрудника (только администратор)
curl -X POST http://127.0.0.1:8000/api/v1/employees/ \
  -H "Authorization: Bearer <access-token>" \
  -H "Content-Type: application/json" \
  -d '{"first_name": "Иван", "last_name": "Петров", "gender": "M", \
       "position": "designer", "workplace": 9, \
       "skills": [{"skill": "HTML", "level": 3}]}'

# Перемещение сотрудника за стол (смотритель или администратор)
curl -X PATCH http://127.0.0.1:8000/api/v1/employees/1/move/ \
  -H "Authorization: Bearer <access-token>" \
  -H "Content-Type: application/json" \
  -d '{"desk_number": 5}'
```

Валидатор соседних столов работает и через API: попытка посадить
разработчика рядом с тестировщиком вернёт `400` с текстом ошибки.

## Что добавлено

- К модели `Employee` добавлено поле `hire_date` — дата приёма на работу,
  а также поле `position` (должность) — оно нужно для валидатора.
- Навыки переделаны в отдельную модель: `Skill` + `EmployeeSkill`
  с уровнем освоения от 1 до 5 (Новичок … Эксперт).
- Валидатор `validate_adjacent_desks` (`employees/validators.py`):
  тестировщик не может работать за соседним столом с разработчиком
  (и наоборот). Проверка выполняется при сохранении записи
  (метод `clean` модели), в том числе в админке.
- Главная страница: общее количество сотрудников в базе и карточки
  4 последних нанятых сотрудников (по дате приёма).
- Карточка сотрудника: имя, фамилия, навыки, первое изображение
  галереи, стаж в днях.
- Список сотрудников: пагинация по 10 на странице.
- Подробная карточка: заглавное фото (первое в галерее), имя, фамилия,
  пол, навыки с уровнями освоения, стаж в днях, номер стола,
  галерея без первого изображения.
- Запросы оптимизированы `select_related` и `prefetch_related`.
- Файлы изображений удаляются с диска при удалении записи
  (сигнал `post_delete` из ДЗ-3).
- Код отформатирован black и isort, проверен flake8 (PEP 8).

## Тесты

Тесты хранятся по приложениям в пакете `employees/tests/`
и разбиты по функциональному признаку:

- `test_routes.py` — доступность адресов и права доступа;
- `test_content.py` — контекст и содержимое страниц;
- `test_logic.py` — бизнес-логика (валидатор соседних столов);
- `test_api.py` — API: пагинация, фильтрация, CRUD, права ролей
  и JWT-аутентификация.

Запуск:

```bash
python manage.py test -v 2
```

## Запуск

```bash
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py seed_demo   # необязательно: тестовые сотрудники и картинки
python manage.py runserver
```

- Сайт: http://127.0.0.1:8000/
- Админка: http://127.0.0.1:8000/admin/ (там добавляются сотрудники,
  навыки и галереи — валидатор сработает и там)
