import json, os, time, urllib.request
from pathlib import Path

API = "http://localhost:8000/generate"
PRIX_1M_TOKENS = float(os.getenv("PRIX_1M_TOKENS", "0"))  # prix en $ pour 1M tokens
DOSSIER = Path(__file__).parent
CHAMPS = ["prix_ou_remise", "date_debut", "date_fin"]

def appeler(commerce, demande):
    req = urllib.request.Request(
        API, data=json.dumps({"commerce": commerce, "demande": demande}).encode("utf-8"),
        headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=180) as r:
        return json.loads(r.read().decode("utf-8"))

def main():
    data = json.loads((DOSSIER / "dataset.json").read_text(encoding="utf-8"))
    ok = total = inventees = 0
    alertes_attendues = alertes_detectees = fausses_alertes = 0
    temps, tokens, echecs = [], [], 0
    lignes = []

    for i, cas in enumerate(data["cas"], 1):
        commerce = data["commerces"][cas["commerce"]]
        try:
            res = appeler(commerce, cas["demande"])
        except Exception as e:
            echecs += 1
            lignes.append(f"| {i} | ÉCHEC | {str(e)[:40]} |")
            continue

        offre = res["offre"]
        local_ok = local_total = 0

        # 1) produits attendus
        produits_txt = " ".join(offre["produits"]).lower()
        for p in cas["produits"]:
            local_total += 1
            local_ok += p.lower() in produits_txt

        # 2) remise / prix attendu
        if cas["remise_contient"]:
            local_total += 1
            local_ok += cas["remise_contient"].lower() in offre["prix_ou_remise"].lower()

        # 3) champs à compléter (et valeurs inventées)
        for c in CHAMPS:
            manque_attendu = c in cas["a_completer"]
            manque_reel = offre[c].strip().lower() == "à compléter"
            local_total += 1
            local_ok += manque_attendu == manque_reel
            if manque_attendu and not manque_reel:
                inventees += 1

        # 4) alertes
        types = [a["type"] for a in res["alertes"]]
        inventees += types.count("valeur_inventee")
        for a in cas["alertes"]:
            alertes_attendues += 1
            alertes_detectees += a in types
        fausses_alertes += len([t for t in types if t != "valeur_inventee" and t not in cas["alertes"]])

        ok += local_ok; total += local_total
        temps.append(res["metriques"]["temps_s"]); tokens.append(res["metriques"]["tokens"])
        lignes.append(f"| {i} | {local_ok}/{local_total} | {', '.join(types) or '-'} |")
        time.sleep(2)  # évite de dépasser le quota gratuit

    n = max(len(temps), 1)
    cout = (sum(tokens) / n) / 1_000_000 * PRIX_1M_TOKENS
    md = f"""# Résultats d'évaluation

| Mesure | Résultat |
|---|---|
| Demandes réussies / échecs | {len(temps)} / {echecs} |
| Champs correctement extraits | {ok}/{total} ({100*ok/max(total,1):.0f} %) |
| Valeurs inventées | {inventees} |
| Formulations trompeuses détectées | {alertes_detectees}/{alertes_attendues} |
| Fausses alertes | {fausses_alertes} |
| Temps de réponse moyen | {sum(temps)/n:.1f} s |
| Tokens moyens par offre | {sum(tokens)/n:.0f} |
| Coût estimé par offre | {cout:.5f} $ |

## Détail par demande

| # | Champs corrects | Alertes renvoyées |
|---|---|---|
""" + "\n".join(lignes)
    (DOSSIER / "results.md").write_text(md, encoding="utf-8")
    print(md)

if __name__ == "__main__":
    main()