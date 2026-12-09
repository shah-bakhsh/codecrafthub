# CodeCraftHub

A personalized learning platform for tracking developer courses and completion goals. Educational full-stack project using Python, Flask, JSON file storage and a single HTML/CSS/JavaScript dashboard.

## Features

- Full course CRUD through a REST API and browser dashboard
- Persistent JSON storage; no database required
- Validation, HTTP status codes and CORS
- Search, status filtering, statistics and completion progress
- Automated API tests and GitHub Actions workflow
- Bolt.new / Bolt.diy prompt in `BOLT_PROMPT.md`

## Run locally

Requirements: Python 3.10+ (3.12 recommended), curl and optionally Git.

Linux/macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
```

Open http://127.0.0.1:5000/ in your browser. The API is at http://127.0.0.1:5000/api/courses.

## API

| Method | Path | Success |
| --- | --- | --- |
| GET | /api/courses | 200, array |
| POST | /api/courses | 201, object |
| GET | /api/courses/{id} | 200, object |
| PUT | /api/courses/{id} | 200, object |
| DELETE | /api/courses/{id} | 200, message |
| GET | /api/courses?q=python | 200, filtered array |
| GET | /api/courses/stats | 200, totals |

POST and PUT require `name`, `description`, `target_completion_date` (YYYY-MM-DD), and `status` (Not Started, In Progress, Completed). ID and creation timestamp are assigned by the server. PUT replaces the editable fields. Invalid input returns 400; missing resources return 404; errors use an `error` string in JSON.

## Test with curl (Bash)

Run the server in one terminal and these commands in another. Use the ID returned by POST; 1 assumes a fresh file.

```bash
curl -i -X POST http://127.0.0.1:5000/api/courses -H 'Content-Type: application/json' -d '{"name":"Python","description":"Learn Python","target_completion_date":"2027-01-30","status":"Not Started"}'
curl -i http://127.0.0.1:5000/api/courses
curl -i http://127.0.0.1:5000/api/courses/1
curl -i -X PUT http://127.0.0.1:5000/api/courses/1 -H 'Content-Type: application/json' -d '{"name":"Python","description":"Learn Python","target_completion_date":"2027-01-30","status":"Completed"}'
curl -i http://127.0.0.1:5000/api/courses/stats
curl -i -X DELETE http://127.0.0.1:5000/api/courses/1
curl -i -X POST http://127.0.0.1:5000/api/courses -H 'Content-Type: application/json' -d '{}'
curl -i -X OPTIONS http://127.0.0.1:5000/api/courses -H 'Origin: http://localhost:8000' -H 'Access-Control-Request-Method: POST' -H 'Access-Control-Request-Headers: Content-Type'
```

Automated tests (after dependencies are installed):

```bash
python -m unittest discover -s tests -v
```

Tests use isolated temporary storage rather than changing courses.json.

## Course assessment

Use `BOLT_PROMPT.md` in the course-provided Bolt tool, export its generated HTML, compare it against `index.html`, and test CRUD in your browser. The reference HTML was authored with ChatGPT, not exported from Bolt. Submit the HTML requested by the actual assessment instructions; the four individual grading tasks were not supplied and exact grading compatibility is not guaranteed.

## Troubleshooting and scope

- If imports fail, install dependencies in the active environment.
- If the dashboard cannot connect, ensure Flask is running on port 5000. Hosted Bolt previews may not reach local services even with CORS enabled.
- If a port or origin changes, update `API_BASE_URL` in the HTML.
- Course data lives in `courses.json`; optionally set `COURSES_FILE` to another path.
- This is a localhost-only educational app, with permissive CORS and no authentication. Do not expose it publicly without access control and restricted origins. JSON writes are serialized within one process; use a database for concurrent production workers.
