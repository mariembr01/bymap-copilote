import { useState } from "react";
const API = "http://localhost:8000";

export default function App() {
  const [commerce, setCommerce] = useState({ nom: "", categorie: "", ville: "" });
  const [demande, setDemande] = useState("");
  const [res, setRes] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const generer = async () => {
    setLoading(true); setMessage(""); setRes(null);
    try {
      const r = await fetch(`${API}/generate`, {
        method: "POST", headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ commerce, demande }),
      });
      if (!r.ok) throw new Error(await r.text());
      setRes(await r.json());
    } catch (e) { setMessage("Erreur : " + e.message); }
    setLoading(false);
  };

  const majOffre = (champ, val) => setRes({ ...res, offre: { ...res.offre, [champ]: val } });
  const majTexte = (l, val) => setRes({ ...res, textes: { ...res.textes, [l]: val } });

  const encoreAcompleter = res && ["titre", "prix_ou_remise", "date_debut", "date_fin"]
    .some((c) => res.offre[c].trim().toLowerCase() === "à compléter");

  const valider = async () => {
    const r = await fetch(`${API}/validate/${res.id}`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ offre: res.offre, textes: res.textes }),
    });
    setMessage(r.ok ? "✅ Offre validée" : "Erreur : " + (await r.text()));
  };

  return (
    <div style={{ maxWidth: 800, margin: "auto", padding: 20, fontFamily: "sans-serif" }}>
      <h1>Copilote d'offres ByMap</h1>

      <h3>1. Votre commerce</h3>
      {["nom", "categorie", "ville"].map((c) => (
        <input key={c} placeholder={c} value={commerce[c]}
          onChange={(e) => setCommerce({ ...commerce, [c]: e.target.value })}
          style={{ marginRight: 8 }} />
      ))}
      <h3>2. Votre offre en quelques mots</h3>
      <textarea rows={3} style={{ width: "100%" }} value={demande}
        placeholder="ex : pizza thon 2 achetées 1 offerte ce week-end"
        onChange={(e) => setDemande(e.target.value)} />
      <button onClick={generer} disabled={loading || !demande}>
        {loading ? "Génération..." : "Générer"}
      </button>

      {res && (<>
        <h3>3. Vérifiez et corrigez</h3>
        {res.alertes.map((a, i) => (
          <div key={i} style={{ background: "#fff3cd", padding: 8, margin: "4px 0" }}>⚠️ {a.message}</div>
        ))}
        {["titre", "prix_ou_remise", "date_debut", "date_fin"].map((c) => (
          <div key={c}>
            <label>{c} : </label>
            <input value={res.offre[c]} onChange={(e) => majOffre(c, e.target.value)}
              style={{ width: "70%",
                border: res.offre[c].toLowerCase() === "à compléter" ? "2px solid red" : "1px solid #aaa" }} />
          </div>
        ))}
        <p><b>Produits :</b> {res.offre.produits.join(", ") || "à compléter"}</p>
        <p><b>Conditions :</b> {res.offre.conditions.join(", ") || "à compléter"}</p>

        {["fr", "ar", "derja"].map((l) => (
          <div key={l}>
            <label>Texte {l}</label>
            <textarea rows={3} style={{ width: "100%" }} value={res.textes[l]}
              dir={l === "fr" ? "ltr" : "rtl"} onChange={(e) => majTexte(l, e.target.value)} />
          </div>
        ))}
        <button onClick={valider} disabled={encoreAcompleter}>Valider l'offre</button>
        {encoreAcompleter && <small> Complétez les champs en rouge pour valider.</small>}
      </>)}
      <p>{message}</p>
    </div>
  );
}