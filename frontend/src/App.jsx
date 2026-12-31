import { useState } from "react";

const API = "http://localhost:8000";

const CHAMPS = [
  ["titre", "Titre"],
  ["prix_ou_remise", "Prix ou remise"],
  ["date_debut", "Date de début (JJ/MM/AAAA)"],
  ["date_fin", "Date de fin (JJ/MM/AAAA)"],
];

const LANGUES = [
  ["fr", "Français", false],
  ["ar", "العربية", true],
  ["derja", "Derja", true],
];

const manque = (champ, val) =>
  val.trim().toLowerCase() === "à compléter" ||
  (champ.startsWith("date") && !/\d/.test(val));

export default function App() {
  const [commerce, setCommerce] = useState({ nom: "", categorie: "", ville: "" });
  const [demande, setDemande] = useState("");
  const [res, setRes] = useState(null);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const generer = async () => {
    setLoading(true);
    setMessage("");
    setRes(null);
    try {
      const r = await fetch(`${API}/generate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ commerce, demande }),
      });
      if (!r.ok) throw new Error(await r.text());
      setRes(await r.json());
    } catch (e) {
      setMessage("Erreur : " + e.message);
    }
    setLoading(false);
  };

  const majOffre = (champ, val) =>
    setRes({ ...res, offre: { ...res.offre, [champ]: val } });
  const majTexte = (l, val) =>
    setRes({ ...res, textes: { ...res.textes, [l]: val } });

  const encoreAcompleter =
    res && CHAMPS.some(([c]) => manque(c, res.offre[c]));

  const valider = async () => {
    try {
      const r = await fetch(`${API}/validate/${res.id}`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ offre: res.offre, textes: res.textes }),
      });
      setMessage(r.ok ? "✅ Offre validée" : "Erreur : " + (await r.text()));
    } catch (e) {
      setMessage("Erreur : " + e.message);
    }
  };

  const messageOk = message.startsWith("✅");

  return (
    <div className="container">
      <header className="header">
        <h1>Copilote d'offres ByMap</h1>
        <p>Transformez quelques mots en offre prête à publier</p>
      </header>

      <section className="card">
        <h2><span className="step">1</span> Votre commerce</h2>
        <div className="grid3">
          {[["nom", "Nom"], ["categorie", "Catégorie"], ["ville", "Ville"]].map(([c, lib]) => (
            <div key={c}>
              <label>{lib}</label>
              <input
                value={commerce[c]}
                placeholder={lib}
                onChange={(e) => setCommerce({ ...commerce, [c]: e.target.value })}
              />
            </div>
          ))}
        </div>
      </section>

      <section className="card">
        <h2><span className="step">2</span> Votre offre en quelques mots</h2>
        <textarea
          rows={3}
          value={demande}
          placeholder="ex : pizza thon 2 achetées 1 offerte ce week-end"
          onChange={(e) => setDemande(e.target.value)}
        />
        <div className="actions">
          <button className="btn" onClick={generer} disabled={loading || !demande}>
            {loading && <span className="spinner" />}
            {loading ? "Génération..." : "Générer"}
          </button>
        </div>
        {!res && message && (
          <div className={`message ${messageOk ? "ok" : "error"}`}>{message}</div>
        )}
      </section>

      {res && (
        <section className="card">
          <h2><span className="step">3</span> Vérifiez et corrigez</h2>

          {res.alertes.map((a, i) => (
            <div key={i} className="alert">⚠️ {a.message}</div>
          ))}

          <div className="grid2">
            {CHAMPS.map(([c, lib]) => {
              const m = manque(c, res.offre[c]);
              return (
                <div key={c} className={`field ${m ? "missing" : ""}`}>
                  <label>{lib}</label>
                  <input value={res.offre[c]} onChange={(e) => majOffre(c, e.target.value)} />
                  {m && <div className="hint">À compléter</div>}
                </div>
              );
            })}
          </div>

          <div className="tags">
            <strong>Produits :</strong>
            {res.offre.produits.length ? (
              res.offre.produits.map((p, i) => <span key={i} className="tag">{p}</span>)
            ) : (
              <span className="tag empty">à compléter</span>
            )}
          </div>
          <div className="tags">
            <strong>Conditions :</strong>
            {res.offre.conditions.length ? (
              res.offre.conditions.map((p, i) => <span key={i} className="tag">{p}</span>)
            ) : (
              <span className="tag empty">à compléter</span>
            )}
          </div>

          {LANGUES.map(([l, lib, rtl]) => (
            <div key={l} style={{ marginTop: 14 }}>
              <label>Texte {lib}</label>
              <textarea
                rows={3}
                className={rtl ? "rtl" : ""}
                value={res.textes[l]}
                onChange={(e) => majTexte(l, e.target.value)}
              />
            </div>
          ))}

          <div className="actions">
            <button className="btn success" onClick={valider} disabled={encoreAcompleter}>
              Valider l'offre
            </button>
            {encoreAcompleter && (
              <span style={{ color: "var(--danger)", fontSize: "0.9rem" }}>
                Complétez les champs en rouge pour valider.
              </span>
            )}
          </div>

          {message && <div className={`message ${messageOk ? "ok" : "error"}`}>{message}</div>}
        </section>
      )}
    </div>
  );
}