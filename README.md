\# SignaIP – FullStack (Next.js + FastAPI)



Aplicación CRUD para gestión de registros de marca.



\## Tech

\- \*\*Frontend\*\*: Next.js (App Router), TypeScript, TailwindCSS.

\- \*\*Backend\*\*: FastAPI, SQLAlchemy, Pydantic v2, Uvicorn.

\- \*\*DB\*\*: SQLite (archivo `api/brands.db`).



\## Estructura

signaip-fullstack/

├─ api/ # Backend FastAPI

│ └─ app/main.py

└─ web/ # Frontend Next.js

└─ src/app/page.tsx



\## Ejecutar local

Backend:

```bash

cd api

python -m venv .venv

.\\.venv\\Scripts\\activate     # Windows

pip install -r requirements.txt

uvicorn app.main:app --reload --port 8000


Frontend local

cd web
echo NEXT_PUBLIC_API_URL=http://localhost:8000 > .env.local
npm install
npm run dev  # http://localhost:3000

Endpoints clave

GET /health

POST /brands (201, 400 si application_number duplicado)

GET /brands?q=texto

GET /brands/{id}

PUT /brands/{id}

DELETE /brands/{id}

