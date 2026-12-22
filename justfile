set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

# list commands
default:
    @just --list

# install JavaScript dependencies (app, website, shared packages)
install:
    npm install

# start PostgreSQL, Adminer and Django in Docker
up:
    docker compose up -d --build

# stop the Docker services (data is kept)
down:
    docker compose down

# follow the Django logs
logs:
    docker compose logs -f server

# apply database migrations
migrate:
    docker compose exec server python manage.py migrate

# create migrations after changing models
makemigrations:
    docker compose exec server python manage.py makemigrations

# create a Django admin login
superuser:
    docker compose exec server python manage.py createsuperuser

# run the server tests
test:
    docker compose exec server python manage.py test

# start the website (Astro)
web:
    npm run dev -w apps/web

# start the mobile app (Expo)
app:
    npm start -w apps/mobile

# create the local Python venv for the server (editor autocomplete, commands without Docker)
[windows]
venv:
    py -3.14 -m venv server/.venv
    server/.venv/Scripts/python -m pip install -r server/requirements.txt

[unix]
venv:
    python3 -m venv server/.venv
    server/.venv/bin/python -m pip install -r server/requirements.txt
