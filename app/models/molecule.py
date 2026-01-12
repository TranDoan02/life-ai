from sqlalchemy import String, Integer, Float, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column
from app.models.base import Base


class Molecule(Base):
    """Molecule model - stores generated molecules with properties"""
    __tablename__ = "molecules"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[str] = mapped_column(String, ForeignKey("runs.id"), index=True)
    round: Mapped[int] = mapped_column(Integer)
    smiles: Mapped[str] = mapped_column(String(500), index=True)
    
    # RDKit computed properties
    qed: Mapped[float] = mapped_column(Float)
    violations: Mapped[int] = mapped_column(Integer)
    score: Mapped[float] = mapped_column(Float)
    
    # Additional properties for reference
    mw: Mapped[float] = mapped_column(Float)
    logp: Mapped[float] = mapped_column(Float)
