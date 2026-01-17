uvicorn app.main:app --reload

LOCAL DB DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/db_name

Not using fastapicli so running with ^


asyncpg # for async connection to pg

pydantic-settings# for async postgres


from FastAPI beyond crud by Ssali Jonathan

# Alembic Migration
alembic init -t(template) async(template to use) migrations(folder)
alembic init -t async migrations