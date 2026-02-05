# Todo Backend API

Backend API for the Todo Full-Stack Web Application using FastAPI and SQLModel with Neon PostgreSQL.

## Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd todo-app/backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/macOS
   # or
   .\venv\Scripts\activate   # Windows
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   Copy `.env.example` to `.env` and fill in your values:
   ```bash
   cp .env.example .env
   ```

   Required environment variables:
   - `DATABASE_URL`: Neon PostgreSQL connection string
   - `API_HOST`: Host to bind (default: 0.0.0.0)
   - `API_PORT`: Port to listen (default: 8000)
   - `DEBUG`: Enable debug mode (default: false)
   - `LOG_LEVEL`: Logging verbosity (default: info)

5. **Initialize database**
   Run migrations to create tables:
   ```bash
   alembic upgrade head
   ```

   Or create tables directly:
   ```bash
   python -c "from src.models.database import create_tables; create_tables()"
   ```

## Running the Server

```bash
uvicorn src.main:app --reload
```

Server will be available at `http://localhost:8000`

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Project Structure

```
backend/
├── src/
│   ├── models/
│   │   ├── __init__.py
│   │   ├── task.py          # Task SQLModel
│   │   └── database.py      # DB connection
│   ├── api/
│   │   ├── __init__.py
│   │   ├── routes/
│   │   │   ├── __init__.py
│   │   │   └── tasks.py     # Task endpoints
│   │   └── schemas/
│   │       ├── __init__.py
│   │       ├── task.py      # Pydantic schemas
│   │       └── errors.py    # Error schemas
│   ├── main.py              # FastAPI app
│   └── config.py            # Env configuration
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_crud.py
│   └── test_user_isolation.py
├── alembic/
│   └── versions/
├── requirements.txt
├── .env.example
└── README.md
```

## Example API Usage

### Create a Task
```bash
curl -X POST "http://localhost:8000/users/{user_id}/tasks"   -H "Content-Type: application/json"   -d '{"title": "Buy groceries", "description": "Milk, eggs, bread"}'
```

### List Tasks
```bash
curl "http://localhost:8000/users/{user_id}/tasks?page=1&page_size=20"
```

### Get Single Task
```bash
curl "http://localhost:8000/users/{user_id}/tasks/{task_id}"
```

### Update Task
```bash
curl -X PUT "http://localhost:8000/users/{user_id}/tasks/{task_id}"   -H "Content-Type: application/json"   -d '{"title": "Buy groceries and supplies", "is_completed": true}'
```

### Delete Task
```bash
curl -X DELETE "http://localhost:8000/users/{user_id}/tasks/{task_id}"
```
