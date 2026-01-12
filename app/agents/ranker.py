from typing import List, Dict


class RankerAgent:
    """
    Ranker Agent - Ranks molecules based on properties and screening results
    Uses QED score and violations to rank molecules
    """
    
    def rank(self, molecules: List[Dict], top_k: int = 5) -> List[Dict]:
        """
        Rank molecules by quality score
        
        Args:
            molecules: List of molecule dicts with properties
            top_k: Number of top molecules to return
        
        Returns:
            Top-k ranked molecules
        """
        if not molecules:
            return []
        
        # Score = QED - penalty for violations
        # Higher QED is better, fewer violations is better
        scored = []
        for mol in molecules:
            qed = mol.get("qed", 0.0)
            violations = mol.get("violations", 0)
            
            # Simple scoring: QED with penalty for violations
            score = qed - (0.1 * violations)
            
            mol_with_score = mol.copy()
            mol_with_score["score"] = score
            scored.append(mol_with_score)
        
        # Sort by score descending
        sorted_molecules = sorted(
            scored,
            key=lambda m: m["score"],
            reverse=True
        )
        
        return sorted_molecules[:top_k]
