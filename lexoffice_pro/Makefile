.PHONY: run migrate shell test lint build up down logs

run:
	python manage.py runserver --settings=lexoffice.settings.development

migrate:
	python manage.py makemigrations
	python manage.py migrate

shell:
	python manage.py shell_plus --ipython

test:
	pytest tests/ -v --cov=apps --cov-report=html

lint:
	flake8 apps/ --max-line-length=120
	black apps/ --check

format:
	black apps/
	isort apps/

worker:
	celery -A lexoffice worker --loglevel=info

beat:
	celery -A lexoffice beat --loglevel=info

collectstatic:
	python manage.py collectstatic --noinput

build:
	docker-compose build

up:
	docker-compose up -d

down:
	docker-compose down

logs:
	docker-compose logs -f web

superuser:
	python manage.py createsuperuser

loaddata:
	python manage.py loaddata fixtures/initial_data.json
