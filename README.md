## Requirements
1. Install docker and docker compose plugin
2. Install python and python-venv

## Setup Local Db
```
cd deploy
cp env.example .env
docker compose up -d --build
```

## Setup Backend
```
cd chatr-be
python -m venv ../env
source ../env/bin/activate
pip install -r requirements.txt
```

Create `chatr-be/.env` with
```
cd chatr-be
cp env.example .env
```

## Migrate and Import Routes Data
```
python manage.py migrate
python manage.py import_routes ../
```

## Run
API
```
python manage.py runserver
```

Worker and beat (checks pending payments every 30 seconds),
```
celery -A core worker -B -l info --pool=solo
```

## Tests
```
python manage.py test
```
## Architecture

![alt text](architecture.png)