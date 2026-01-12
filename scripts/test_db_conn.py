import asyncio
import asyncpg
from app.core.config import settings

async def test_conn():
    # Parse URL manually for asyncpg connect
    # postgresql+asyncpg://postgres:postgres@localhost:5432/molecule_db
    user = "postgres"
    password = "postgres"
    database = "molecule_db"
    host = "localhost"
    port = 5432
    
    print(f"Connecting to {host}:{port} ({database}) as {user}...")
    try:
        conn = await asyncpg.connect(user=user, password=password, database=database, host=host, port=port)
        print("Connection successful!")
        version = await conn.fetchval("SELECT version()")
        print(f"PostgreSQL version: {version}")
        await conn.close()
    except Exception as e:
        print(f"Connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_conn())
