uvicorn app.main:app --reload

LOCAL DB DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/db_name

Not using fastapicli so running with ^


asyncpg # for async connection to pg

pydantic-settings# for async postgres


from FastAPI beyond crud by Ssali Jonathan

# Alembic Migration
alembic init -t(template) async(template to use) migrations(folder)
alembic init -t async migrations


Use asgiref to convert async code to sync to run inside celery(which doesnt support async)

celery -A src.celery_tasks.celery_app worker

flower: is the visual representation of celery tasks
celery -A src.celery_tasks.celery_app flower

DEFAULT SWAGGER DOCS = http://localhost:8000/docs

OPENAPI SCHEMA  = localhost:8000/openapi.json (localhost:8000/api/v1/openapi.json after specifying url)

USING SCHEMATHESIS on the OPEN API SCHEMA

st run http://localhost:8000/openapi.json    
st run http://localhost:8000/openapi.json --checks all 
^If you get errors add --experimental=openapi-3.1  