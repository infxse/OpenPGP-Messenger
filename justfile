set windows-shell := ["powershell.exe", "-NoLogo", "-Command"]

python := if os_family() == "windows" { "server/.venv/Scripts/python" } else { "server/.venv/bin/python" }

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

# run every quality check: lint, types, tests (needs 'just up' and 'just venv')
check: lint typecheck test

# check linting, formatting and missing migrations
lint:
    {{python}} -m ruff check server
    {{python}} -m ruff format --check server
    docker compose exec -T server python manage.py makemigrations --check --dry-run
    npx biome ci --error-on-warnings .

# fix linting and formatting where possible
fix:
    {{python}} -m ruff check --fix server
    {{python}} -m ruff format server
    npx biome check --write .

# check TypeScript, Astro and Vue types
typecheck:
    npm run typecheck --workspaces --if-present

# run all tests (server and shared packages)
test:
    docker compose exec -T server python manage.py test
    npm test --workspaces --if-present

# start the website (Astro)
web:
    npm run dev -w apps/web

# start the mobile app (Expo)
app:
    npm start -w apps/mobile

# create the local Python venv for the server (linting, editor autocomplete)
[windows]
venv:
    py -3.14 -m venv server/.venv
    {{python}} -m pip install -r server/requirements-dev.txt

[unix]
venv:
    python3 -m venv server/.venv
    {{python}} -m pip install -r server/requirements-dev.txt
