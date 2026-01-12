from typing import Dict


class PlannerAgent:
    """
    Planner Agent - Creates execution plan for the pipeline
    Decides: number of rounds, candidates per round, screening criteria
    """
    
    def create_plan(self, custom_params: Dict = None) -> Dict:
        """
        Create a plan for molecule generation pipeline
        
        Returns:
            Dict with plan parameters
        """
        default_plan = {
            "rounds": 3,
            "candidates_per_round": 50,
            "max_violations": 1,
        }
        
        if custom_params:
            default_plan.update(custom_params)
        
        return default_plan
