from typing import List
import random


class GeneratorAgent:
    """
    Generator Agent - Generates new molecule candidates
    Uses simple SMILES mutations (mock implementation for demo)
    In production: would use ML models or more sophisticated chemistry
    """
    
    def generate(self, seeds: List[str], n: int) -> List[str]:
        """
        Generate new molecule candidates from seed molecules
        
        Args:
            seeds: List of seed SMILES strings
            n: Total number of candidates to generate
        
        Returns:
            List of generated SMILES strings
        """
        if not seeds:
            # Default seeds if none provided
            seeds = ["CCO", "CCC", "CCCC"]
        
        results = []
        per_seed = max(1, n // len(seeds))
        
        # Simple mutations for demo
        mutations = ["C", "CC", "O", "N", "Cl", "F"]
        
        for seed in seeds:
            for i in range(per_seed):
                # Add random mutation
                mutation = random.choice(mutations)
                new_smiles = seed + mutation
                results.append(new_smiles)
                
                if len(results) >= n:
                    break
            
            if len(results) >= n:
                break
        
        return results[:n]
