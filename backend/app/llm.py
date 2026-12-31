import os, json, re
from pathlib import Path
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

client = OpenAI(
    base_url=os.getenv("LLM_BASE_URL"),
    api_key=os.getenv("LLM_API_KEY"),
    timeout=60,
    max_retries=1,
)
MODEL = os.getenv("LLM_MODEL")
PROMPTS = Path(__file__).resolve().parent.parent / "prompts"


def load_prompt(name: str, **values) -> str:
    texte = (PROMPTS / name).read_text(encoding="utf-8")
    for cle, valeur in values.items():
        texte = texte.replace(f"[[{cle}]]", valeur)
    return texte


def call_llm_json(prompt: str):
    """Renvoie (dict_json, tokens_utilises). Relance une fois si le JSON est invalide."""
    for essai in range(2):
        r = client.chat.completions.create(
            model=MODEL,
            temperature=0.2,
            reasoning_effort="low",
            response_format={"type": "json_object"},
            messages=[{"role": "user", "content": prompt}],
        )
        contenu = r.choices[0].message.content or ""
        contenu = re.sub(r"^```(?:json)?|```$", "", contenu.strip()).strip()
        try:
            tokens = r.usage.total_tokens if r.usage else 0
            return json.loads(contenu), tokens
        except json.JSONDecodeError:
            continue
    raise ValueError("Le modèle n'a pas renvoyé un JSON valide")