# Placement Portal V2

A web app for one placement season of a college. Companies post drives, students apply, and the placement office approves
both and sees everything. Every application moves along the same five steps: applied, shortlisted, interview, selected, placed.

**[Open the demo](https://placement-portal-v2-five.vercel.app)** and look around as a student, a company or the placement office. No password needed.

It is the second version, made for the MAD 2 course project: a Flask API with a Vue app that you can also install on a phone.

![A company moves its candidates from stage to stage on a board](docs/board.png)

| A student looks at the open drives | The placement office starts the day | On a phone |
| --- | --- | --- |
| ![Drives next to their details](docs/drives.png) | ![Applications by stage and what waits for a decision](docs/office.png) | ![The next two weeks of a student](docs/phone.png) |

## What each person can do

- **Student**: see at once which drives fit, apply, follow each application, keep a profile and a resume, export the
  applications as CSV, download a letter for each placement.
- **Company**: post drives, move candidates between stages with the mouse, the keyboard or a list on the phone, plan
  interviews, open resumes, write down placements.
- **Placement office**: approve or reject companies and drives, blacklist and allow again, correct the marks of a student,
  send the monthly report, read every mail the portal has written.

Students get a reminder each morning about interviews in the next 3 days and drives that close within 7 days. The report
goes to the admin at the start of each month.

## Run it on your own machine

You need Python 3.13 and Node 20.19 or newer.

```sh
cd backend
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
python app.py                # http://localhost:5000
```

```sh
cd frontend
npm install
npm run dev                  # http://localhost:5173
```

Open http://localhost:5173 and log in as `kramit1116@gmail.com` with the password `123`. That password only exists on your
own machine. Start the backend with `DEMO=1 python app.py` and an empty database to get sample data and one-click logins.

After `npm run build` the backend also serves the finished app by itself, at http://localhost:5000.

### With Redis and Celery

If Redis answers when the app starts, it keeps the cache, and a Celery worker runs the exports, the report and the reminders:

```sh
redis-server
cd backend && python -m celery -A celery_worker.celery worker --beat --pool=solo --loglevel=info
```

Without Redis nothing is missing. The same tasks then run inside the request that asked for them, and the cache is kept in
memory. A number in the database changes with every edit, so a cached list is never older than the last change.

## Settings

All of them are in [.env.sample](.env.sample). Copy it to `backend/.env`.

## Online

`vercel.json` is ready for Vercel's free plan: the Vue app as files, the API as one Python function, and one cron job a day.
It needs `DATABASE_URL` (Postgres), `SECRET_KEY`, `ADMIN_PASSWORD` and `CRON_SECRET`, and `DEMO=1` for the demo. The daily job
calls `/api/internal/daily`, which sends what is due that day, and in the demo writes the sample data again.

## Tests

```sh
cd backend
pip install -r requirements-dev.txt
pytest                                                   # SQLite
TEST_DATABASE_URL=postgresql://user:password@host/empty pytest   # Postgres, the database must be empty
```

[api.yaml](api.yaml) describes the API. A test fails when it no longer matches the code.

## Limits

- One college for each copy, and one login for each company.
- Students type their own marks. They are fixed after the first application, but nobody checks them against the college records.
- Resumes are PDF, DOC or DOCX with at most 2 MB, and are kept in the database.
- On the free plan the scheduled jobs run once a day, at about 3 in the morning in India.
- Without a connection the installed app opens but shows no data, because answers of the API are never stored on the phone.

The typeface is [Anek Latin](https://github.com/EkType/Anek) by Ek Type, under the SIL Open Font License.
