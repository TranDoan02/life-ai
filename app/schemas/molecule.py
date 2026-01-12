from pydantic import BaseModel
from typing import Optional


class MoleculeBase(BaseModel):
    smiles: str
    round: int = 0


class MoleculeProperties(BaseModel):
    qed: Optional[float] = None
    violations: Optional[int] = None
    score: Optional[float] = None
    mw: Optional[float] = None
    logp: Optional[float] = None


class MoleculeResponse(MoleculeBase, MoleculeProperties):
    id: int
    run_id: str
    
    class Config:
        from_attributes = True
