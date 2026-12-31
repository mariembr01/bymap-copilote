import json, time
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import ValidationError

from .schemas import (GenerateRequest, ValidateRequest, Offre, Textes, champs_a_completer)
from .llm import load_prompt, call_llm_json
from .guardrails import detecter_alertes
from . import storage

app = FastAPI(title="Copilote ByMap")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173"],
                   allow_methods=["*"], allow_headers=["*"])
storage.init_db()

@app.post("/generate")
def generate(req: GenerateRequest):
    debut = time.perf_counter()
    commerce = req.commerce.model_dump()
    commerce_txt = json.dumps(commerce, ensure_ascii=False)

    # 1) texte libre -> offre structurée
    prompt1 = load_prompt("extract_offer.txt", COMMERCE=commerce_txt, DEMANDE=req.demande)
    try:
        data, tok1 = call_llm_json(prompt1)
    except Exception as e:
        raise HTTPException(502, f"Le modèle est indisponible : {e}")
    try:
        offre = Offre.model_validate(data)          # validation du schéma
    except ValidationError as e:
        raise HTTPException(422, f"Offre invalide renvoyée par le modèle : {e}")

    # 2) offre -> 3 textes (à partir de l'offre validée uniquement)
    prompt2 = load_prompt("write_texts.txt", COMMERCE=commerce_txt,
                          OFFRE=offre.model_dump_json())
    try:
        data2, tok2 = call_llm_json(prompt2)
    except Exception as e:
        raise HTTPException(502, f"Le modèle est indisponible : {e}")
    try:
        textes = Textes.model_validate(data2)
    except ValidationError as e:
        raise HTTPException(422, f"Textes invalides : {e}")

    # 3) garde-fous
    manquants = champs_a_completer(offre)
    alertes = detecter_alertes(req.demande, textes.model_dump())

    resultat = {
        "offre": offre.model_dump(),
        "textes": textes.model_dump(),
        "champs_a_completer": manquants,
        "alertes": alertes,
        "metriques": {"temps_s": round(time.perf_counter() - debut, 2), "tokens": tok1 + tok2},
    }
    resultat["id"] = storage.sauver_generation(commerce, req.demande, resultat)
    return resultat

@app.post("/validate/{offre_id}")
def validate(offre_id: int, req: ValidateRequest):
    if champs_a_completer(req.offre):
        raise HTTPException(400, "Des champs sont encore « à compléter ».")
    if not storage.sauver_validation(offre_id, req.model_dump()):
        raise HTTPException(404, "Offre introuvable")
    return {"id": offre_id, "status": "validee"}