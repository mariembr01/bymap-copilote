from typing import List
from pydantic import BaseModel

A_COMPLETER = "à compléter"

class Commerce(BaseModel):
    nom: str
    categorie: str
    ville: str

class Offre(BaseModel):
    titre: str = A_COMPLETER
    produits: List[str] = []
    prix_ou_remise: str = A_COMPLETER
    date_debut: str = A_COMPLETER
    date_fin: str = A_COMPLETER
    conditions: List[str] = []

class Textes(BaseModel):
    fr: str
    ar: str
    derja: str

class GenerateRequest(BaseModel):
    commerce: Commerce
    demande: str

class ValidateRequest(BaseModel):
    offre: Offre
    textes: Textes

def champs_a_completer(offre: Offre) -> List[str]:
    manquants = []
    for nom in ["titre", "prix_ou_remise", "date_debut", "date_fin"]:
        if getattr(offre, nom).strip().lower() == A_COMPLETER:
            manquants.append(nom)
    if not offre.produits:
        manquants.append("produits")
    if not offre.conditions:
        manquants.append("conditions")
    return manquants