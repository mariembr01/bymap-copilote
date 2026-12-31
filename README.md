# Copilote d'offres ByMap (test PFE IA-02)

Application web qui transforme quelques mots d'un commerçant en offre structurée (JSON validé par schéma) et en textes de publication en français, arabe et derja. Le commerçant relit, corrige et valide : rien n'est considéré comme publié avant sa validation.

## Captures d'écran

**1. Saisie**
![Saisie](docs/1-saisie.png)

**2. Proposition avec alertes et champs à compléter**
![Proposition](docs/2-verifier-corriger.png)

**3. Validation par le commerçant**
![Validation](docs/3-validation.png)

## Lancement

### Backend
```bash
cd backend
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
copy .env.example .env       # puis renseigner la clé API
uvicorn app.main:app --reload
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```
Ouvrir http://localhost:5173 (le backend doit tourner sur le port 8000).

## Architecture
- **Backend** : FastAPI + Pydantic (validation du schéma de l'offre).
- **LLM** : [modèle utilisé] via l'API compatible OpenAI. Prompts versionnés dans `backend/prompts/`.
- **Garde-fous** : `backend/app/guardrails.py`.
- **Trace** : SQLite (`trace.db`), avec la version générée et la version validée.
- **Frontend** : React (Vite).

## Choix du modèle
[Ex. : Gemini (offre gratuite), choisi pour sa rapidité et son support du français et de l'arabe.]

## Garde-fous et validation humaine
- Un champ absent de la demande vaut « à compléter » (calculé en code, pas par le LLM).
- Les dates sont remises à « à compléter » si la demande ne contient aucun chiffre.
- Détection de « gratuit » avec achat exigé, et des superlatifs non prouvables.
- Détection de nombres présents dans les textes générés mais absents de la demande.
- Le bouton « Valider » reste désactivé tant qu'un champ est « à compléter ».
- Chaque offre garde en base la version générée, la version validée et son statut.


## Limites
- La qualité de la derja est inégale et n'a pas été relue par des locuteurs.
- La détection des formulations trompeuses repose sur des mots-clés.
- Les dates relatives (« ce week-end ») ne sont pas converties : elles restent à compléter.
- [Ajoute ici ce que tu as réellement observé.]

## Hypothèses
- « Ce week-end » et les jours de semaine sont laissés « à compléter ».
- [Autres hypothèses.]

## Usage de l'IA
[Déclare honnêtement : j'ai utilisé Claude pour m'aider à structurer le projet, écrire le code, et j'ai relu et testé chaque partie. Précise ce que tu as toi-même modifié ou décidé.]

### Coût

[Coût mensuel (20 offres/mois) = tokens moyens par offre × 20 × prix par token]
