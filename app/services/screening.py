from typing import Dict, Tuple


def screen(props: Dict, max_violations: int = 1) -> Tuple[bool, int]:
    """
    Screen molecules using Lipinski's Rule of Five
    
    Rules:
    - Molecular weight <= 500 Da
    - LogP <= 5
    - H-bond donors <= 5
    - H-bond acceptors <= 10
    
    Args:
        props: Dictionary of molecular properties
        max_violations: Maximum allowed violations
    
    Returns:
        Tuple of (passed, violations_count)
    """
    violations = 0
    
    # Rule 1: Molecular weight
    if props.get("mw", 0) > 500:
        violations += 1
    
    # Rule 2: LogP
    if props.get("logp", 0) > 5:
        violations += 1
    
    # Rule 3: H-bond donors
    if props.get("hbd", 0) > 5:
        violations += 1
    
    # Rule 4: H-bond acceptors
    if props.get("hba", 0) > 10:
        violations += 1
    
    passed = violations <= max_violations
    
    return passed, violations
