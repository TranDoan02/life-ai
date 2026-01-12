from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.run import Run
from app.models.molecule import Molecule
from app.models.trace import Trace
from app.schemas.run import RunCreate, RunResponse, RunStartResponse
from app.schemas.molecule import MoleculeResponse
from app.tasks.run_pipeline import run_pipeline_task
from typing import List

router = APIRouter(prefix="/runs", tags=["runs"])


@router.post("", response_model=RunStartResponse)
async def start_run(
    params: RunCreate = None,
    db: AsyncSession = Depends(get_db)
):
    """
    Start a new pipeline run
    
    This endpoint:
    1. Enqueues a Celery task
    2. Creates a Run record in database with task ID
    3. Returns immediately with run_id and task_id
    """
    # Enqueue Celery task first to get task ID
    custom_params = None
    if params:
        custom_params = {
            "rounds": params.rounds,
            "candidates_per_round": params.candidates_per_round,
            "max_violations": params.max_violations,
        }
    
    task = run_pipeline_task.delay(run_id=None, custom_params=custom_params)
    
    # Create run record with task ID
    run = Run(
        id=task.id,
        status="queued",
        rounds=params.rounds if params else 3,
        candidates_per_round=params.candidates_per_round if params else 50,
        max_violations=params.max_violations if params else 1,
    )
    db.add(run)
    await db.commit()
    
    return RunStartResponse(
        run_id=task.id,
        task_id=task.id,
        status="queued"
    )


@router.get("/{run_id}", response_model=RunResponse)
async def get_run(run_id: str, db: AsyncSession = Depends(get_db)):
    """Get run status and details"""
    result = await db.execute(select(Run).where(Run.id == run_id))
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    return run


@router.get("/{run_id}/molecules", response_model=List[MoleculeResponse])
async def get_run_molecules(
    run_id: str,
    top_only: bool = False,
    db: AsyncSession = Depends(get_db)
):
    """Get molecules for a run"""
    query = select(Molecule).where(Molecule.run_id == run_id)
    
    # Order by score descending
    query = query.order_by(Molecule.score.desc())
    
    if top_only:
        query = query.limit(10)
    
    result = await db.execute(query)
    molecules = result.scalars().all()
    
    return molecules


@router.get("/{run_id}/trace")
async def get_run_trace(
    run_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get trace/audit trail for a run
    
    This shows all agent decisions and actions throughout the pipeline execution.
    Critical for debugging and reproducibility.
    """
    # Check if run exists
    result = await db.execute(select(Run).where(Run.id == run_id))
    run = result.scalar_one_or_none()
    
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")
    
    # Get all traces for this run
    result = await db.execute(
        select(Trace)
        .where(Trace.run_id == run_id)
        .order_by(Trace.created_at)
    )
    traces = result.scalars().all()
    
    return {
        "run_id": run_id,
        "run_status": run.status,
        "trace_count": len(traces),
        "traces": [
            {
                "id": t.id,
                "agent_name": t.agent_name,
                "action": t.action,
                "payload": t.payload,
                "created_at": t.created_at,
            }
            for t in traces
        ]
    }


@router.get("", response_model=List[RunResponse])
async def list_runs(
    limit: int = 10,
    db: AsyncSession = Depends(get_db)
):
    """List recent runs"""
    result = await db.execute(
        select(Run).order_by(Run.created_at.desc()).limit(limit)
    )
    runs = result.scalars().all()
    
    return runs
