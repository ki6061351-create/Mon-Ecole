from flask import Flask, render_template, request, redirect
import sqlite3, os

app = Flask(__name__)
DB = os.path.join("data", "mon_ecole.db")

def get_db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    return conn

@app.route("/")
def accueil():
    return render_template("index.html")

@app.route("/inscrire", methods=["GET", "POST"])
def inscrire():
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            "INSERT INTO eleves (nom, prenom, classe) VALUES (?,?,?)",
            (request.form["nom"], request.form["prenom"], request.form["classe"])
        )
        conn.commit()
        conn.close()
        return redirect("/directeur")
    return render_template("inscrire.html")

@app.route("/inscrire_groupe", methods=["GET", "POST"])
def inscrire_groupe():
    if request.method == "POST":
        texte = request.form["liste"]
        conn = get_db()
        for ligne in texte.split("\n"):
            ligne = ligne.strip()
            if not ligne:
                continue
            if "-" in ligne:
                nom_complet, classe = ligne.split("-", 1)
            else:
                nom_complet, classe = ligne, "10eme"
            parts = nom_complet.strip().split()
            prenom = parts[0] if parts else ""
            nom = " ".join(parts[1:]) if len(parts) > 1 else ""
            conn.execute(
                "INSERT INTO eleves (nom, prenom, classe) VALUES (?,?,?)",
                (nom, prenom, classe.strip())
            )
        conn.commit()
        conn.close()
        return redirect("/directeur")
    return render_template("inscrire_groupe.html")

@app.route("/inscrire_photo", methods=["GET", "POST"])
def inscrire_photo():
    if request.method == "POST":
        return render_template("inscrire_photo.html", message="Photo recue !")
    return render_template("inscrire_photo.html")

@app.route("/inscrire_prof", methods=["GET", "POST"])
def inscrire_prof():
    if request.method == "POST":
        conn = get_db()
        conn.execute(
            "INSERT INTO profs (nom, matiere, classe) VALUES (?,?,?)",
            (request.form["nom"], request.form["matiere"], request.form["classe"])
        )
        conn.commit()
        conn.close()
        return redirect("/directeur")
    return render_template("inscrire_prof.html")

@app.route("/payer")
def payer():
    mois_restants = 7
    prix = 100000
    total_restant = mois_restants * prix
    total_annee = (9 * prix) - 50000
    return render_template(
        "payer.html",
        total_restant_net=total_restant,
        total_annee_avec_reduction=total_annee
    )

@app.route("/confirmation_orange", methods=["POST"])
def confirmation_orange():
    montant = request.form.get("montant")
    if montant == "700000":
        jours = 210
    elif montant == "850000":
        jours = 270
    else:
        jours = 30
    return "OK, debloque pour " + str(jours) + " jours"

@app.route("/directeur")
def directeur():
    conn = get_db()
    eleves = conn.execute("SELECT * FROM eleves").fetchall()
    conn.close()
    return render_template("directeur.html", eleves=eleves)

@app.route("/professeur")
def professeur():
    conn = get_db()
    eleves = conn.execute("SELECT * FROM eleves").fetchall()
    conn.close()
    return render_template("professeur.html", eleves=eleves)

@app.route("/comptable")
def comptable():
    conn = get_db()
    eleves = conn.execute("SELECT * FROM eleves").fetchall()
    total_recu = sum([e["frais_paye"] or 0 for e in eleves])
    total_reste = sum([(e["frais_total"] or 0) - (e["frais_paye"] or 0) for e in eleves])
    conn.close()
    return render_template(
        "comptable.html",
        eleves=eleves,
        total_recu=total_recu,
        total_reste=total_reste
    )

@app.route("/pdg")
def pdg():
    conn = get_db()
    eleves = conn.execute("SELECT * FROM eleves").fetchall()
    conn.close()
    return render_template("pdg.html", nb_eleves=len(eleves))

    import os
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)