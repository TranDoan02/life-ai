from typing import Dict
from datetime import datetime
from app.core.celery_app import celery_app
from app.agents.planner import PlannerAgent
from app.agents.generator import GeneratorAgent
from app.agents.ranker import RankerAgent
from app.services.rdkit_service import compute_properties
from app.services.screening import screen
from app.services.trace_service import add_planner_trace, add_generator_trace, add_ranker_trace
from app.core.database import AsyncSessionLocal
from app.models.run import Run
from app.models.molecule import Molecule
from sqlalchemy import select


@celery_app.task(bind=True)
def run_pipeline_task(self, run_id: str = None, custom_params: Dict = None):
    """
    Main pipeline task - runs the agentic loop
    
    Flow:
    1. Planner creates plan
    2. For each round:
       - Generator creates candidates from seeds
       - RDKit computes properties
       - Screening filters molecules
       - Ranker selects top molecules as new seeds
    3. Save results to database
    """
    import asyncio
    
    # Use task ID as run ID if not provided
    if not run_id:
        run_id = self.request.id
    
    # Run async code in sync Celery task
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    result = loop.run_until_complete(_run_pipeline_async(run_id, custom_params))
    loop.close()
    
    return result


async def _run_pipeline_async(run_id: str, custom_params: Dict = None):
    """Async implementation of pipeline"""
    
    run = None
    async with AsyncSessionLocal() as db:
        try:
            # Create or get run record
            result = await db.execute(select(Run).where(Run.id == run_id))
            run = result.scalar_one_or_none()
            
            if not run:
                # Create new run
                run = Run(
                    id=run_id,
                    status="running"
                )
                db.add(run)
                await db.commit()
                await db.refresh(run)
            else:
                # Update existing run
                run.status = "running"
                await db.commit()
            
            # Initialize agents
            planner = PlannerAgent()
            generator = GeneratorAgent()
            ranker = RankerAgent()
            
            # Step 1: Create plan
            plan = planner.create_plan(custom_params)
            
            # Update run with plan
            run.rounds = plan["rounds"]
            run.candidates_per_round = plan["candidates_per_round"]
            run.max_violations = plan["max_violations"]
            await db.commit()
            
            # Log planner action
            await add_planner_trace(db, run_id, plan)
            
            # Initial seeds
            seeds = ["CCO", "CCC", "CCCC"]
            
            # Step 2: Run rounds
            for round_num in range(1, plan["rounds"] + 1):
                # Generate candidates
                smiles_list = generator.generate(seeds, plan["candidates_per_round"])
                
                # Log generator action
                await add_generator_trace(
                    db, 
                    run_id, 
                    round_num, 
                    seeds, 
                    len(smiles_list)
                )
                
                run.total_generated += len(smiles_list)
                
                # Evaluate with RDKit and screen
                evaluated = []
                for smi in smiles_list:
                    props = compute_properties(smi)
                    if not props:
                        continue
                    
                    passed, violations = screen(props, plan["max_violations"])
                    
                    # Calculate score
                    score = props["qed"] - (0.1 * violations)
                    
                    # Save molecule to database
                    molecule = Molecule(
                        run_id=run_id,
                        round=round_num,
                        smiles=smi,
                        qed=props["qed"],
                        violations=violations,
                        score=score,
                        mw=props["mw"],
                        logp=props["logp"],
                    )
                    db.add(molecule)
                    
                    run.total_screened += 1
                    
                    if passed:
                        evaluated.append({
                            "smiles": smi,
                            "qed": props["qed"],
                            "violations": violations,
                            "score": score,
                        })
                
                await db.commit()
                
                # Rank molecules
                if evaluated:
                    top_molecules = ranker.rank(evaluated, top_k=5)
                    seeds = [m["smiles"] for m in top_molecules]
                    
                    # Log ranker action
                    await add_ranker_trace(
                        db,
                        run_id,
                        round_num,
                        len(evaluated),
                        [{"smiles": m["smiles"], "score": m["score"]} for m in top_molecules]
                    )
                else:
                    # No molecules passed screening, keep old seeds
                    pass
            
            # Update final count
            run.final_count = len(seeds)
            
            # Complete run
            run.status = "completed"
            run.finished_at = datetime.utcnow()
            await db.commit()
            
            return {
                "run_id": run_id,
                "status": "completed",
                "total_generated": run.total_generated,
                "total_screened": run.total_screened,
                "final_count": run.final_count,
                "final_molecules": seeds,
            }
        
        except Exception as e:
            # Handle errors
            if run:
                run.status = "failed"
                run.finished_at = datetime.utcnow()
                await db.commit()
            
            raise
