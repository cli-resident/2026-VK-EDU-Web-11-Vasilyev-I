# AskRu

Учебный сайт вопросов и ответов на Django и PostgreSQL.

## Локальный запуск

Нужны Python 3.12 и PostgreSQL 17. Создайте базу askru и пользователя с доступом к ней.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env.local
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Перед миграциями заполните в .env.local параметры своей базы и SECRET_KEY. Для тестов пользователь PostgreSQL должен иметь право CREATEDB.

## Docker Compose

Скопируйте .env.example в .env.docker, задайте пароль и SECRET_KEY. Для контейнера укажите DB_HOST=db и DB_PORT=5432.

```sh
docker compose --env-file .env.docker up --build
docker compose --env-file .env.docker exec web python manage.py createsuperuser
```

Миграции выполняются при запуске web. Данные БД и аватары сохраняются в volumes. Файлы окружения не коммитятся.

## Тестовые данные

```sh
python manage.py fill_db 10001
```

Команда добавляет ratio пользователей и тегов, ratio * 10 вопросов, ratio * 100 ответов и ratio * 200 оценок. Использует Faker и bulk_create пакетами. Повторный запуск добавляет новую порцию. Минимальный ratio равен 2, иначе невозможно создать заданное число уникальных голосов. У тестовых пользователей отключён пароль.

## Страницы

- / - новые вопросы, поиск через q
- /hot/ - популярные вопросы
- /tag/<имя>/ - вопросы по тегу
- /question/<id>/ - вопрос и ответы
- /login/, /signup/, /profile/, /ask/ - формы
- /admin/ - административная панель

Вопросы разбиты по 20, ответы по 30. Неизвестные объекты возвращают 404, неверный номер страницы заменяется на 1. В ДЗ 4 работают регистрация, вход, выход, профиль, публикация вопросов и ответов. Голосование и выбор правильного ответа выполняются через AJAX с CSRF. Изменять профиль можно только свой, правильный ответ выбирает автор вопроса. Аватары: JPG, PNG и WebP до 5 МБ, имена файлов случайные. После ответа открывается нужная страница с якорем.

```sh
python manage.py test
```

Debug toolbar подключается только при DEBUG=True. Данные выбираются с select_related и prefetch_related. Исходная верстка ДЗ 1 находится в public.


## ДЗ 5

Скопируйте .env.example в .env.docker. Задайте DB_PASSWORD, SECRET_KEY, CENTRIFUGO_API_KEY и CENTRIFUGO_TOKEN_SECRET случайными строками. В контейнерах используйте REDIS_HOST=redis, EMAIL_HOST=maildev и CENTRIFUGO_API_URL=http://centrifugo:8000/api. Адрес WebSocket предназначен для браузера: ws://localhost:8001/connection/websocket.

```sh
docker compose --env-file .env.docker up -d --build
docker compose --env-file .env.docker exec web python manage.py test
docker compose --env-file .env.docker exec web python manage.py fill_db 10
```

Сайт: http://localhost:8000, письма: http://localhost:1080. Worker выполняет задачи, beat каждые SIDEBAR_INTERVAL секунд обновляет кеш. Redis DB 0 используется для кеша, 1 для очереди, 2 для расписания и результатов. При отсутствии кеша данные рассчитываются при запросе. Теги считаются за три календарных месяца, рейтинг авторов за последние семь дней по сумме рейтингов вопросов и ответов.

Чтобы проверить обновления, откройте один вопрос в двух браузерах. Отправьте ответ в первом. Во втором он появится без перезагрузки. На второй и следующих страницах ответов появится уведомление. Письмо автору вопроса будет видно в MailDev. В поиске введите часть запроса и подождите 300 мс: появятся ссылки на найденные вопросы. Поиск учитывает русские словоформы через PostgreSQL, индекс создаётся миграцией.


## ДЗ 6

Запуск выполняется той же командой Docker Compose. Сайт через nginx: http://localhost, напрямую через Gunicorn: http://localhost:8000. Отдельное WSGI-приложение: http://localhost:8081/?name=Ivan. Оно выводит GET и POST параметры без Django. Для примера POST:

```sh
curl -d "name=Ivan&name=Anna" "http://localhost:8081/?page=2"
```

Gunicorn запускает Django двумя процессами из infra/gunicorn.conf.py. Отдельное приложение использует infra/demo.conf.py. nginx отдаёт /uploads/ и /media/ из media, /static/ и файлы с расширениями из собранной статики. /sample.html доступен без Django. Статика получает Expires и Cache-Control, текстовые ответы сжимаются gzip. Конфиг nginx содержит меньше 50 строк.

Для безопасного сравнения proxy_cache включён только на /benchmark/cached. Обычные страницы сайта проксируются без кеша. /benchmark/dynamic проксируется к тому же WSGI-обработчику без кеша.

```sh
docker compose --env-file .env.docker run --rm benchmark
```

Пять файлов вывода ab сохраняются в bench/results. Каждый прогон: 1000 запросов, 10 одновременно, без keep-alive и gzip. Все документы имеют размер 8192 байта. Динамический обработчик собирает HTML с параметрами и временем, выполняет 3000 SHA-256 операций как фиксированную вычислительную нагрузку. Искусственных задержек нет. Это сравнение учебного WSGI-обработчика, а не всего Django-сайта. Итоги и условия измерений находятся в bench/results/README.md.
