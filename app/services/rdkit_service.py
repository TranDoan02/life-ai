from typing import Optional, Dict
from rdkit import Chem
from rdkit.Chem import Descriptors, QED


def compute_properties(smiles: str) -> Optional[Dict]:
    """
    Compute molecular properties using RDKit
    
    Args:
        smiles: SMILES string
    
    Returns:
        Dict with molecular properties or None if invalid SMILES
    """
    try:
        mol = Chem.MolFromSmiles(smiles)
        if not mol:
            return None
        
        properties = {
            "mw": Descriptors.MolWt(mol),
            "logp": Descriptors.MolLogP(mol),
            "hbd": Descriptors.NumHDonors(mol),
            "hba": Descriptors.NumHAcceptors(mol),
            "tpsa": Descriptors.TPSA(mol),
            "rotb": Descriptors.NumRotatableBonds(mol),
            "qed": QED.qed(mol),
        }
        
        return properties
    
    except Exception as e:
        # Invalid SMILES or RDKit error
        return None


def validate_smiles(smiles: str) -> bool:
    """
    Validate if SMILES string is valid
    
    Args:
        smiles: SMILES string
    
    Returns:
        True if valid, False otherwise
    """
    try:
        mol = Chem.MolFromSmiles(smiles)
        return mol is not None
    except:
        return False
