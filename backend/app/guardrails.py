import re

SUPERLATIFS = [r"le moins cher", r"la moins chère", r"le meilleur", r"la meilleure",
               r"\bunique\b", r"n°\s?1", r"numéro 1"]

def _chiffres(texte: str) -> set:
    # convertit les chiffres arabes ٠-٩ en 0-9 puis extrait les nombres
    table = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")
    return set(re.findall(r"\d+", texte.translate(table)))

def detecter_alertes(demande: str, textes: dict) -> list:
    alertes = []
    d = demande.lower()

    for motif in SUPERLATIFS:
        if re.search(motif, d):
            alertes.append({"type": "superlatif",
                            "message": "Formulation non prouvable (superlatif) : à retirer ou justifier."})
            break

    if "gratuit" in d and re.search(r"achet|à partir|dès|minimum", d):
        alertes.append({"type": "gratuit_trompeur",
                        "message": "« Gratuit » alors qu'un achat est exigé : préférer « offert »."})

    # valeurs inventées : un nombre dans un texte généré mais absent de la demande
    autorises = _chiffres(d)
    for langue, texte in textes.items():
        for n in _chiffres(texte) - autorises:
            alertes.append({"type": "valeur_inventee",
                            "message": f"Le texte {langue} contient le nombre {n}, absent de la demande."})
    return alertes