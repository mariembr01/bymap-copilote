from app.llm import call_llm_json

data, tokens = call_llm_json('Réponds uniquement avec ce JSON : {"ok": true}')
print(data, tokens)