from typing import Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.trace import Trace


async def add_trace(
    session: AsyncSession,
    run_id: str,
    agent_name: str,
    action: str,
    payload: Dict[str, Any],
) -> None:
    """
    Add a trace entry for agent action
    
    Args:
        session: Database session
        run_id: Run ID
        agent_name: Name of agent (Planner, Generator, Ranker)
        action: Action performed (create_plan, generate, rank)
        payload: Flexible data for the action
    """
    trace = Trace(
        run_id=run_id,
        agent_name=agent_name,
        action=action,
        payload=payload,
    )
    session.add(trace)
    await session.commit()


async def add_planner_trace(
    session: AsyncSession,
    run_id: str,
    plan: Dict[str, Any],
) -> None:
    """Add trace for planner action"""
    await add_trace(
        session,
        run_id,
        "Planner",
        "create_plan",
        plan,
    )


async def add_generator_trace(
    session: AsyncSession,
    run_id: str,
    round_num: int,
    seeds: list,
    generated_count: int,
) -> None:
    """Add trace for generator action"""
    await add_trace(
        session,
        run_id,
        "Generator",
        "generate_smiles",
        {
            "round": round_num,
            "seeds": seeds,
            "generated_count": generated_count,
        },
    )


async def add_ranker_trace(
    session: AsyncSession,
    run_id: str,
    round_num: int,
    evaluated_count: int,
    top_molecules: list,
) -> None:
    """Add trace for ranker action"""
    await add_trace(
        session,
        run_id,
        "Ranker",
        "select_top",
        {
            "round": round_num,
            "evaluated_count": evaluated_count,
            "top_molecules": top_molecules,
        },
    )
