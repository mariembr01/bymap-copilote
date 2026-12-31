import os, json, re, time
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI, APIStatusError, APIConnectionError

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
    timeout=60,
    max_retries=0,   # on gère nous-mêmes les nouvelles tentatives
)
MODEL = os.getenv("LLM_MODEL")
PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name: str, **values) -> str:
    texte = (PROMPTS / name).read_text(encoding="utf-8")
    for cle, valeur in values.items():
        texte = texte.replace(f"[[{cle}]]", valeur)
    return texte


def call_llm_json(prompt: str):
    """Renvoie (dict_json, tokens_utilises). Réessaie si le service est surchargé ou limité."""
    options = {}
    if os.getenv("LLM_REASONING"):
        options["reasoning_effort"] = os.getenv("LLM_REASONING")

    derniere_erreur = None
    for essai in range(4):
        try:
            r = client.chat.completions.create(
                model=MODEL,
                temperature=0.2,
                response_format={"type": "json_object"},
                messages=[{"role": "user", "content": prompt}],
                **options,
            )
            contenu = r.choices[0].message.content or ""
            contenu = re.sub(r"^```(?:json)?|```$", "", contenu.strip()).strip()
            tokens = r.usage.total_tokens if r.usage else 0
            return json.loads(contenu), tokens
        except json.JSONDecodeError as e:
            derniere_erreur = e
        except (APIStatusError, APIConnectionError) as e:
            derniere_erreur = e
            code = getattr(e, "status_code", None)
            if code in (400, 401, 403, 404):    # erreurs définitives
                raise
            time.sleep(10 * (essai + 1))         # 429/503 : attend 10 s, 20 s, 30 s
    raise RuntimeError(f"Échec après plusieurs essais : {derniere_erreur}")