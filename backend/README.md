# Class Fund Backend (Flask + SQLite)

## 1. Setup

```bash
cd backend
python -m venv .venv
# Windows PowerShell
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

Copy env file:

```bash
cp .env.example .env
```

## 2. Initialize DB

```bash
python init_db.py
```

## 3. Create Users

Create super account:

```bash
python scripts/create_super.py
```

Batch import admin/user:

```bash
python scripts/import_users.py --csv import_users.csv
```

Batch import reimbursed expense records:

```bash
python scripts/import_payout.py --csv import_payout.csv
```

`import_payout.csv` format (5 columns):

```csv
date,payer,content,image_folder,amount
2026-03-01,alice,printer paper,./proofs/row1,38.50
```

## 4. Run

```bash
python run.py
```

Server: `http://127.0.0.1:28119`

## 5. Key Endpoints

Base path: `/api/v1`

- `POST /auth/login`
- `POST /auth/change-password`
- `GET /auth/me`
- `POST /auth/logout`
- `GET /users` (super)
- `PUT /users/<id>/role` (super)
- `GET /funds/board`
- `POST /funds/expense` (admin/super)
- `PUT /funds/expense/<id>` (super)
- `PATCH /funds/expense/<id>/status` (super)
- `POST|PUT /funds/income[/<id>]` (super)
- `POST|PUT /funds/collect[/<id>]` (super)
- `DELETE /funds/record/<type>/<id>` (super)
- `GET /export/excel?start_date=YYYY-MM-DD&end_date=YYYY-MM-DD` (super)

Uploads are served at `/uploads/<filename>`.

## 6. Example cURL

Login:

```bash
curl -X POST http://127.0.0.1:28119/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"super1","password":"Password123!"}'
```

Create income:

```bash
curl -X POST http://127.0.0.1:28119/api/v1/funds/income \
  -H "Authorization: Bearer <TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{"date":"2026-03-01","amount":"120.50","income_type":"online"}'
```

Create expense with proofs:

```bash
curl -X POST http://127.0.0.1:28119/api/v1/funds/expense \
  -H "Authorization: Bearer <TOKEN>" \
  -F "date=2026-03-01" \
  -F "content=Printer" \
  -F "amount=35.00" \
  -F "proofs=@./proof1.jpg"
```

## 7. Run Tests

```bash
pytest -q
```
