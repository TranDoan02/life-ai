import pytest
from app.agents.planner import PlannerAgent
from app.agents.generator import GeneratorAgent
from app.agents.ranker import RankerAgent
from app.services.rdkit_service import compute_properties, validate_smiles
from app.services.screening import screen


def test_planner_creates_plan():
    """Test planner agent creates valid plan"""
    planner = PlannerAgent()
    plan = planner.create_plan()
    
    assert "rounds" in plan
    assert "candidates_per_round" in plan
    assert "max_violations" in plan
    assert plan["rounds"] > 0


def test_planner_custom_params():
    """Test planner accepts custom parameters"""
    planner = PlannerAgent()
    custom = {"rounds": 5}
    plan = planner.create_plan(custom)
    
    assert plan["rounds"] == 5


def test_generator_creates_molecules():
    """Test generator creates molecules"""
    generator = GeneratorAgent()
    seeds = ["CCO", "CCC"]
    molecules = generator.generate(seeds, 10)
    
    assert len(molecules) == 10
    assert all(isinstance(m, str) for m in molecules)


def test_ranker_ranks_molecules():
    """Test ranker ranks molecules correctly"""
    ranker = RankerAgent()
    molecules = [
        {"smiles": "CCO", "qed": 0.8, "violations": 0},
        {"smiles": "CCC", "qed": 0.6, "violations": 1},
        {"smiles": "CCCC", "qed": 0.9, "violations": 0},
    ]
    
    ranked = ranker.rank(molecules, top_k=2)
    
    assert len(ranked) == 2
    assert ranked[0]["qed"] >= ranked[1]["qed"]


def test_rdkit_compute_properties():
    """Test RDKit computes properties for valid SMILES"""
    props = compute_properties("CCO")  # Ethanol
    
    assert props is not None
    assert "mw" in props
    assert "qed" in props
    assert props["mw"] > 0


def test_rdkit_invalid_smiles():
    """Test RDKit handles invalid SMILES"""
    props = compute_properties("INVALID")
    
    assert props is None


def test_validate_smiles():
    """Test SMILES validation"""
    assert validate_smiles("CCO") == True
    assert validate_smiles("INVALID") == False


def test_screening_lipinski():
    """Test screening with Lipinski rules"""
    # Good molecule
    good_props = {
        "mw": 300,
        "logp": 2,
        "hbd": 2,
        "hba": 3,
    }
    passed, violations = screen(good_props, max_violations=1)
    assert passed == True
    assert violations == 0
    
    # Bad molecule
    bad_props = {
        "mw": 600,  # Too heavy
        "logp": 6,   # Too lipophilic
        "hbd": 2,
        "hba": 3,
    }
    passed, violations = screen(bad_props, max_violations=1)
    assert passed == False
    assert violations == 2
