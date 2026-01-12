import asyncio
from app.core.database import AsyncSessionLocal
from app.models.run import Run
from sqlalchemy import select

async def list_recent_runs():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Run).order_by(Run.created_at.desc()).limit(5))
        runs = result.scalars().all()
        for run in runs:
            print(f"ID: {run.id} | Status: {run.status} | Created: {run.created_at}")

if __name__ == "__main__":
    import sys
    asyncio.run(list_recent_runs())
