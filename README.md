# Placement-Portal-V2
MAD 2 Project Placement Portal

# Running steps:

sudo service redis-server start

python app.py

python -m celery -A celery_worker.celery worker --beat --pool=solo --loglevel=info

To check whether redis is working or not: redis-cli ping (should say PONG)

for frontend there is package.json files should do
first of all : npm install
and then run : npm run dev


