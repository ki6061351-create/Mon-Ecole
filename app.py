import os
from flask import Flask, request
from flask import redirect
from flask import render_template_string
import sqlite3

app = Flask(__name__)
app.secret_key = "mon-ecole-secret-123"


def db():
    c = sqlite3.connect("ecole.db")
    c.row_factory = sqlite3.Row
    return c


def init():
    c = db()
    q1 = "CREATE TABLE IF NOT EXISTS "
    q1 += "ecoles(id INTEGER PRIMARY KEY, "
    q1 += "nom TEXT, directeur TEXT, "
    q1 += "tel TEXT, ville TEXT)"
    c.execute(q1)
    q2 = "CREATE TABLE IF NOT EXISTS "
    q2 += "eleves(id INTEGER PRIMARY KEY, "
    q2 += "ecole INTEGER, nom TEXT, "
    q2 += "prenom TEXT, classe TEXT, "
    q2 += "parent TEXT, tel TEXT, "
    q2 += "total INTEGER, paye INTEGER)"
    c.execute(q2)
    q3 = "CREATE TABLE IF NOT EXISTS "
    q3 += "profs(id INTEGER PRIMARY KEY, "
    q3 += "ecole INTEGER, nom TEXT, "
    q3 += "prenom TEXT, matiere TEXT, tel TEXT)"
    c.execute(q3)
    q4 = "CREATE TABLE IF NOT EXISTS "
    q4 += "notes(id INTEGER PRIMARY KEY, "
    q4 += "ecole INTEGER, eleve INTEGER, "
    q4 += "matiere TEXT, note REAL)"
    c.execute(q4)
    c.commit()
    c.close()


init()
S = "<style>body{font-family:Arial;"
S += "padding:15px;background:#f5f5f5}"
S += ".b{background:#fff;padding:18px;"
S += "border-radius:12px;max-width:600px;"
S += "margin:auto}input,select,textarea{"
S += "width:100%;padding:12px;margin:7px 0;"
S += "border:1px solid #ccc;border-radius:8px}"
S += "button,.btn{display:block;width:100%;"
S += "padding:13px;margin:7px 0;background:#1a73e8;"
S += "color:#fff;border:none;border-radius:8px;"
S += "text-align:center;text-decoration:none}"
S += "table{width:100%;border-collapse:collapse}"
S += "td,th{border:1px solid #ddd;padding:7px}</style>"


def num(v):
    try:
        return int(str(v or 0).replace(" ", ""))
    except:
        return 0


@app.route("/")
def home():
    return """
    <div style='text-align:center; padding:20px; font-family:Arial; max-width:500px; margin:auto'>
        <h1 style='color:#1a237e; font-size:36px'>🎓 KABA EDU</h1>
        <p style='color:grey'>L'ecole connectee</p>
        <h2 style='font-size:28px'>Bienvenue sur <span style='color:#1976d2'>KABA EDU</span></h2>
        <h3>La gestion de votre ecole simplifiee</h3>
        <p>Gerez vos eleves, vos enseignants et vos finances en toute simplicite, depuis votre mobile.</p>
        <br>
        <a href='/inscrire-ecole'><button style='padding:15px 25px; background:#2e7d32; color:white; border:none; border-radius:10px; font-size:16px; margin:5px'>Commencer Gratuitement</button></a>
        <a href='/connexion/1'><button style='padding:15px 25px; background:#1976d2; color:white; border:none; border-radius:10px; font-size:16px; margin:5px'>Se Connecter</button></a>
        <br><br>
        <div style='display:flex; gap:10px; justify-content:center'>
            <div style='background:#e3f2fd; padding:15px; border-radius:15px; flex:1'><h3>🧑‍🎓 Eleves</h3><p>Inscriptions, classes, resultats</p></div>
            <div style='background:#e8f5e9; padding:15px; border-radius:15px; flex:1'><h3>👨‍🏫 Profs</h3><p>Enseignants, cours, emploi du temps</p></div>
            <div style='background:#fff8e1; padding:15px; border-radius:15px; flex:1'><h3>💰 Paiements</h3><p>Frais de scolarite en temps reel</p></div>
        </div>
        <br>
        <h3>Nos Tarifs - Simple pour votre ecole</h3>
        <div style='display:flex; gap:10px; justify-content:center'>
            <div style='border:1px solid #ccc; padding:15px; border-radius:15px; flex:1'><p>Mensuel</p><h2>300.000 GNF / mois</h2><p>Acces illimite<br>Gestion eleves & profs<br>Gestion paiements</p></div>
            <div style='border:2px solid #1976d2; background:#e3f2fd; padding:15px; border-radius:15px; flex:1'><p>Annuel - Populaire</p><h2>2.500.000 GNF / an</h2><p>Tout le plan Mensuel<br>2 mois offerts<br>Support prioritaire</p></div>
        </div>
        <br>
        <a href='/inscrire-ecole'><button style='padding:15px; width:90%; background:#2e7d32; color:white; border:none; border-radius:10px; font-size:16px'>Commencer Gratuitement</button></a>
        <p style='color:grey; font-size:12px'>Essai gratuit - Sans carte bancaire<br>© 2026 KABA EDU - Tous droits reserves</p>
    </div>
    """


@app.route("/liste")
def liste():
    c = db()
    rows = c.execute("SELECT * FROM ecoles").fetchall()
    c.close()
    h = "<div class=b><h2>Mes Ecoles</h2>"
    for r in rows:
        h += "<p><b>" + r["nom"] + "</b></p>"
        h += "<a class=btn href=/connexion/"
        h += str(r["id"]) + ">ENTRER</a>"
        h += "<a class=btn style='background:#e53935' href=/supprimer_ecole/"
        h += str(r["id"])
        h += " onclick=\"return confirm('Supprimer cette ecole ?')\">SUPPRIMER</a>"
        h += "<hr>"
    h += "<a href=/>Retour</a></div>"
    return render_template_string(S + h)


@app.route("/dash/<int:eid>")
def dash(eid):
    c = db()
    q = "SELECT * FROM ecoles WHERE id=?"
    e = c.execute(q, (eid,)).fetchone()
    c.close()
    if not e:
        return redirect("/")
    # Compteurs
    try:
        c2 = db()
        nb_e = c2.execute("SELECT COUNT(*) FROM eleves WHERE ecole_id=?", (eid,)).fetchone()[0]
        nb_p = c2.execute("SELECT COUNT(*) FROM professeurs WHERE ecole_id=?", (eid,)).fetchone()[0]
        total = c2.execute("SELECT SUM(montant) FROM paiements WHERE ecole_id=?", (eid,)).fetchone()[0] or 0
        c2.close()
    except:
        nb_e = 0
        nb_p = 0
        total = 0

    return f"""
    <div style='text-align:center; padding:15px; font-family:Arial; max-width:500px; margin:auto'>
        <h1 style='color:#1a237e'>🎓 KABA EDU</h1>
        <h2>{e["nom"]}</h2>
        <p>Bienvenue {e["directeur"]}</p>
        <div style='display:flex; gap:10px; justify-content:center'>
            <div style='background:#e3f2fd; padding:15px; border-radius:15px; flex:1'><h2>{nb_e}</h2><p>Eleves</p></div>
            <div style='background:#fff3e0; padding:15px; border-radius:15px; flex:1'><h2>{nb_p}</h2><p>Profs</p></div>
            <div style='background:#e8f5e9; padding:15px; border-radius:15px; flex:1'><h2>{total} GNF</h2><p>Recettes</p></div>
        </div>
        <br>
        <div style='background:#fff3e0; border-radius:15px; padding:15px; margin:10px 0; text-align:left'>
            <h3>💼 FONDATEUR DE L'ECOLE</h3>
            <p>Vue d'ensemble et finances</p>
            <a href='/dash/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Tableau de Bord</button></a>
            <a href='/paiements/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Argent de mon ecole</button></a>
            <a href='/statistiques/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Statistiques</button></a>
        </div>
        <div style='background:#e8f5e9; border-radius:15px; padding:15px; margin:10px 0; text-align:left'>
            <h3>🧮 COMPTABLE - Finance</h3>
            <p>Paiements et suivi financier</p>
            <a href='/paiements/{eid}'><button style='padding:12px; margin:3px; border-radius:10px; background:#2e7d32; color:white'>Gerer Paiements</button></a>
            <a href='/recus/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Recus</button></a>
            <a href='/retards/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Retards</button></a>
        </div>
        <div style='background:#e3f2fd; border-radius:15px; padding:15px; margin:10px 0; text-align:left'>
            <h3>👨‍🏫 DIRECTEUR - Pedagogie</h3>
            <p>Gestion pedagogique - Pas d'acces argent</p>
            <a href='/liste/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Voir Eleves</button></a>
            <a href='/profs/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Voir Profs</button></a>
            <a href='/resultats/{eid}'><button style='padding:12px; margin:3px; border-radius:10px'>Resultats</button></a>
            <a href='/emploi'><button style='padding:12px; margin:3px; border-radius:10px'>Emploi du temps</button></a>
            <p style='color:grey'>🔒 Argent cache pour Directeur - Acces reserve au Fondateur et au Comptable.</p>
        </div>
        <a href='/logout'><button style='padding:15px; width:90%; background:red; color:white; border-radius:10px'>Deconnexion</button></a>
    </div>
    """


@app.route("/eleve/<int:eid>", methods=["GET", "POST"])
def eleve(eid):
    if request.method == "POST":
        c = db()
        q = "INSERT INTO eleves"
        q += "(ecole,nom,"
        q += "prenom,classe,"
        q += "parent,tel,total,paye)"
        q += " VALUES(?,?,?,?,?,?,?,?)"
        a = request.form.get("nom") or ""
        b = request.form.get("prenom") or ""
        d = request.form.get("classe") or ""
        f = request.form.get("parent") or ""
        g = request.form.get("tel") or ""
        t1 = num(request.form.get("total"))
        t2 = num(request.form.get("paye"))
        c.execute(q, (eid, a, b, d, f, g, t1, t2))
        c.commit()
        c.close()
        return redirect("/eleves/" + str(eid))
    h = "<div class=b><h2>Inscrire un eleve</h2>"
    h += "<form method=POST>"
    h += "<input name=nom placeholder='Nom' required>"
    h += "<input name=prenom placeholder='Prenom' required>"
    h += "<input name=classe placeholder='Classe' required>"
    h += "<input name=parent placeholder='Parent' required>"
    h += "<input name=tel placeholder='Telephone' required>"
    h += "<input name=total placeholder='Frais total'>"
    h += "<input name=paye placeholder='Frais paye'>"
    h += "<button>ENREGISTRER</button></form>"
    h += "<a href=/dash/" + str(eid) + ">Retour</a></div>"
    return render_template_string(S + h)


@app.route("/beaucoup/<int:eid>", methods=["GET", "POST"])
def beaucoup(eid):
    msg = ""
    if request.method == "POST":
        lignes = (request.form.get("liste") or "").splitlines()
        c = db()
        n = 0
        for li in lignes:
            p = li.split(",")
            if len(p) >= 3:
                q = "INSERT INTO eleves"
                q += "(ecole,nom,"
                q += "prenom,classe,"
                q += "parent,tel,total,paye)"
                q += " VALUES(?,?,?,?,?,?,?,?)"
                c.execute(
                    q, (eid, p[0].strip(), p[1].strip(), p[2].strip(), "", "", 0, 0)
                )
                n += 1
        c.commit()
        c.close()
        msg = "<p>" + str(n) + " eleves ajoutes</p>"
    h = "<div class=b><h2>Inscrire beaucoup</h2>" + msg
    h += "<p>Nom, Prenom, Classe</p>"
    h += "<form method=POST>"
    h += "<textarea name=liste rows=6></textarea>"
    h += "<button>ENREGISTRER TOUS</button></form>"
    h += "<a href=/dash/" + str(eid) + ">Retour</a></div>"
    return render_template_string(S + h)


@app.route("/photo/<int:eid>", methods=["GET", "POST"])
def photo(eid):
    msg = ""
    if request.method == "POST":
        c = db()
        nom = request.form.get("nom") or ""
        prenom = request.form.get("prenom") or ""
        classe = request.form.get("classe") or ""
        if nom and prenom:
            c.execute(
                "INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye) VALUES(?,?,?,?,?,?,?,?)",
                (eid, nom, prenom, classe, "", "", 0, 0),
            )
            c.commit()
            msg = "<p>Eleve ajoute avec photo !</p>"
        c.close()
    h = "<div class=b><h2>Inscrire par photo</h2>" + msg
    h += "<form method=POST>"
    h += "<p>Prends la photo de la liste ou de l'eleve</p>"
    h += "<input type=file>"
    h += "<input name=nom placeholder='Nom eleve' required>"
    h += "<input name=prenom placeholder='Prenom' required>"
    h += "<input name=classe placeholder='Classe' required>"
    h += "<button>ENREGISTRER AVEC PHOTO</button></form>"
    h += "<a href=/dash/" + str(eid) + ">Retour</a></div>"
    return render_template_string(S + h)


@app.route("/profs/<int:eid>", methods=["GET", "POST"])
@app.route("/prof/<int:eid>", methods=["GET", "POST"])
def profs(eid):
    c = db()
    ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if request.method == "POST":
        nom = request.form.get("nom") or ""
        cycle = request.form.get("cycle") or "Primaire"
        classe = request.form.get("classe") or ""
        matiere = request.form.get("matiere") or ""
        if cycle in ["Maternelle", "Primaire"]:
            matiere = "Toutes matieres"
        c.execute(
            "INSERT INTO profs(ecole,nom,classe,matiere) VALUES(?,?,?,?)",
            (eid, nom + " [" + cycle + "]", classe, matiere),
        )
        c.commit()
    profs_list = c.execute("SELECT * FROM profs WHERE ecole=?", (eid,)).fetchall()
    c.close()
    h = f"<div class=b><h2>Professeurs - {ec['nom']} (Primaire a Terminale)</h2>"
    h += "<form method=POST><input name=nom placeholder='Nom professeur' required>"
    h += "<select name=cycle required><option>Maternelle</option><option>Primaire</option><option>College</option><option>Lycee</option></select>"
    h += "<select name=classe required><option>Petite Section</option><option>Moyenne Section</option><option>Grande Section</option><option>CI</option><option>CP1</option><option>CP2</option><option>CE1</option><option>CE2</option><option>CM1</option><option>CM2</option><option>7eme</option><option>8eme</option><option>9eme</option><option>10eme</option><option>11eme</option><option>12eme</option><option>Terminale</option></select>"
    h += "<select name=matiere><option>Toutes matieres</option><option>Francais</option><option>Maths</option><option>Anglais</option><option>Histoire-Geo</option><option>Physique</option><option>Chimie</option><option>Biologie</option><option>Economie</option><option>Philosophie</option></select>"
    h += "<p>Primaire : choisis Toutes matieres. College/Lycee : choisis 1 matiere.</p>"
    h += "<button>AJOUTER PROF</button></form>"
    for p in profs_list:
        h += f"<p>{p['nom']} - Classe : {p['classe']} - Matiere : {p['matiere']}</p>"
    h += f"<a href=/dash/{eid}>Retour</a></div>"
    return render_template_string(S + h)


@app.route("/resultats/<int:eid>", methods=["GET", "POST"])
def resultats(eid):
    c = db()
    q = "SELECT * FROM eleves WHERE ecole=?"
    ev = c.execute(q, (eid,)).fetchall()
    if request.method == "POST":
        q2 = "INSERT INTO notes"
        q2 += "(ecole,eleve,matiere,note)"
        q2 += " VALUES(?,?,?,?)"
        a = num(request.form.get("eleve"))
        b = request.form.get("matiere") or ""
        d = num(request.form.get("note"))
        c.execute(q2, (eid, a, b, d))
        c.commit()
    q3 = "SELECT notes.*, eleves.nom, "
    q3 += "eleves.prenom FROM notes JOIN eleves "
    q3 += "ON notes.eleve=eleves.id "
    q3 += "WHERE notes.ecole=?"
    ns = c.execute(q3, (eid,)).fetchall()
    c.close()
    opt = ""
    for e in ev:
        opt += "<option value=" + str(e["id"]) + ">"
        opt += e["nom"] + " " + e["prenom"] + "</option>"
    h = "<div class=b><h2>Resultats</h2>"
    h += "<form method=POST>"
    h += "<select name=eleve>" + opt + "</select>"
    h += "<input name=matiere placeholder='Matiere' required>"
    h += "<input name=note placeholder='Note sur 20'>"
    h += "<button>ENREGISTRER NOTE</button></form>"
    h += "<table><tr><th>Eleve</th>"
    h += "<th>Matiere</th><th>Note</th></tr>"
    for n in ns:
        h += "<tr><td>" + n["nom"] + " " + n["prenom"] + "</td>"
        h += "<td>" + n["matiere"] + "</td>"
        h += "<td>" + str(n["note"]) + "</td></tr>"
    h += "</table>"
    h += "<a href=/dash/" + str(eid) + ">Retour</a></div>"
    return render_template_string(S + h)


@app.route("/abonnement")
def abonnement():
    return """
    <h2 style='text-align:center'>Abonnement KABA EDU</h2>
    <div style='text-align:center; padding:20px'>
        <div style='border:2px solid blue; padding:20px; margin:10px; border-radius:15px'>
            <h3>PAR MOIS</h3>
            <h2>300.000 GNF / mois</h2>
            <button style='padding:15px; background:blue; color:white; border-radius:10px'>Payer 300.000 GNF</button>
        </div>
        <div style='border:2px solid orange; padding:20px; margin:10px; border-radius:15px; background:#fff8e1'>
            <h3>ANNEE SCOLAIRE - 9 MOIS</h3>
            <h2>2.500.000 GNF / an</h2>
            <p>Au lieu de 2.700.000 GNF - Vous economisez 200.000 GNF</p>
            <button style='padding:15px; background:orange; color:white; border-radius:10px'>Payer 2.500.000 GNF</button>
        </div>
        <p>Il vous reste 6 mois avant la fin de l'annee scolaire.</p>
        <a href='/'>Retour</a>
    </div>
    """


@app.route("/fondateur/<int:eid>")
def fondateur(eid):
    c = db()
    q = "SELECT COUNT(*) c FROM ecoles"
    ne = c.execute(q).fetchone()["c"]
    c.close()
    h = "<div class=b><h2>Fondateur PDG</h2>"
    h += "<p>Nombre ecoles : " + str(ne) + "</p>"
    h += "<p>7 ecoles = 700000 GNF par mois</p>"
    h += "<a href=/dash/" + str(eid) + ">Retour</a></div>"
    return render_template_string(S + h)


@app.route("/directeur/<int:eid>")
def directeur(eid):
    c = db()
    q = "SELECT * FROM ecoles WHERE id=?"
    e = c.execute(q, (eid,)).fetchone()
    q2 = "SELECT COUNT(*) c FROM eleves "
    q2 += "WHERE ecole=?"
    ne = c.execute(q2, (eid,)).fetchone()["c"]
    c.close()
    h = "<div class=b><h2>Directeur</h2>"
    h += "<p>Ecole : " + e["nom"]
    h += "<br>Eleves : " + str(ne) + "</p>"
    h += "<a href=/dash/" + str(eid) + ">Retour</a></div>"
    return render_template_string(S + h)


@app.route("/supprimer_ecole/<int:eid>", methods=["GET", "POST"])
def supprimer_ecole(eid):
    if request.method == "POST":
        code = request.form.get("code") or ""
        if code == "PDG271108":
            c = db()
            c.execute("DELETE FROM ecoles WHERE id=?", (eid,))
            c.execute("DELETE FROM eleves WHERE ecole=?", (eid,))
            c.execute("DELETE FROM profs WHERE ecole=?", (eid,))
            c.execute("DELETE FROM notes WHERE ecole=?", (eid,))
            try:
                c.execute("DELETE FROM demandes WHERE ecole=?", (eid,))
            except:
                pass
            c.commit()
            c.close()
            return redirect("/liste")
        else:
            h = "<div class=b><h2>Code faux !</h2>"
            h += "<p>Seul le Fondateur peut supprimer.</p>"
            h += "<a href=/liste>Retour</a></div>"
            return render_template_string(S + h)
    h = "<div class=b><h2>Supprimer cette ecole ?</h2>"
    h += "<p>Seul le Fondateur peut supprimer.</p>"
    h += "<form method=POST>"
    h += "<input type=password name=code placeholder='CODE FONDATEUR' required>"
    h += "<button>SUPPRIMER DEFINITIVEMENT</button></form>"
    h += "<a href=/liste>Annuler</a></div>"
    return render_template_string(S + h)


@app.route("/connexion/<int:eid>", methods=["GET", "POST"])
def connexion(eid):
    c = db()
    try:
        c.execute("ALTER TABLE ecoles ADD COLUMN mdp TEXT")
    except:
        pass
    e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    c.close()
    if not e:
        return redirect("/liste")
    msg = ""
    if request.method == "POST":
        mdp = request.form.get("mdp") or ""
        vrai = e["mdp"] or "1234"
        if mdp == vrai:
            return redirect("/dash/" + str(eid))
        else:
            msg = "<p style='color:red'>Mot de passe faux !</p>"
    h = "<div class=b><h2>" + e["nom"] + "</h2>" + msg
    h += "<p>Entre le mot de passe de ton ecole</p>"
    h += "<form method=POST>"
    h += "<input type=password name=mdp placeholder='Mot de passe' required>"
    h += "<button>ENTRER</button></form>"
    h += "<a href=/liste>Retour</a></div>"
    return render_template_string(S + h)


@app.route("/bulletin/<int:eid>")
def bulletin(eid):
    c = db()
    el = c.execute("SELECT * FROM eleves WHERE id=?", (eid,)).fetchone()
    if not el:
        c.close()
        return redirect("/liste")
    ec = c.execute("SELECT * FROM ecoles WHERE id=?", (el["ecole"],)).fetchone()
    notes = c.execute("SELECT * FROM notes WHERE eleve=?", (eid,)).fetchall()
    # moyenne par matiere
    mats = {}
    for n in notes:
        m = n["matiere"]
        if m not in mats:
            mats[m] = []
        mats[m].append(n["note"])
    lignes = ""
    total = 0
    nb = 0
    for m, ns in mats.items():
        moy = sum(ns) / len(ns)
        total += moy
        nb += 1
        lignes += f"<tr><td>{m}</td><td>{round(moy,2)}</td></tr>"
    moy_gen = round(total / nb, 2) if nb else 0
    # rang
    tous = c.execute("SELECT id FROM eleves WHERE ecole=?", (el["ecole"],)).fetchall()
    c.close()
    h = "<div class=b style='background:white;color:black;text-align:left'>"
    h += f"<h2 style='text-align:center'>BULLETIN DE NOTES</h2>"
    h += f"<h3 style='text-align:center'>{ec['nom'] if ec else ''}</h3>"
    h += f"<p><b>Eleve :</b> {el['nom']} &nbsp; <b>Classe :</b> {el['classe']}</p>"
    h += "<table border=1 width=100% cellpadding=8><tr><th>Matiere</th><th>Moyenne</th></tr>"
    h += lignes
    h += "</table>"
    h += f"<h3>Moyenne Generale : {moy_gen} / 20</h3>"
    h += f"<p>Rang : a voir dans Resultats</p>"
    h += "<p>Signature Directeur : _____________ &nbsp; Signature Parent : _____________</p>"
    h += "<button onclick='window.print()'>IMPRIMER BULLETIN</button>"
    h += f"<br><a href=/dash/{el['ecole']}>Retour</a></div>"
    return render_template_string(S + h)


@app.route("/bulletins_classe/<int:eid>/<classe>")
def bulletins_classe(eid, classe):
    c = db()
    ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    eleves = c.execute(
        "SELECT * FROM eleves WHERE ecole=? AND classe=?", (eid, classe)
    ).fetchall()
    h = "<div class=b style='background:white;color:black;text-align:left'>"
    h += f"<h2 style='text-align:center'>BULLETINS - CLASSE {classe}</h2>"
    h += f"<h3 style='text-align:center'>{ec['nom'] if ec else ''}</h3>"
    h += "<button onclick='window.print()'>IMPRIMER TOUTE LA CLASSE</button>"
    for el in eleves:
        notes = c.execute("SELECT * FROM notes WHERE eleve=?", (el["id"],)).fetchall()
        mats = {}
        for n in notes:
            mats.setdefault(n["matiere"], []).append(n["note"])
        total = 0
        nb = 0
        lignes = ""
        for m, ns in mats.items():
            moy = sum(ns) / len(ns)
            total += moy
            nb += 1
            lignes += f"<tr><td>{m}</td><td>{round(moy,2)}</td></tr>"
        moy_gen = round(total / nb, 2) if nb else 0
        h += "<hr style='border:2px solid black'>"
        h += f"<h3>Eleve : {el['nom']} - Classe : {el['classe']}</h3>"
        h += (
            "<table border=1 width=100% cellpadding=8><tr><th>Matiere</th><th>Moyenne</th></tr>"
            + lignes
            + "</table>"
        )
        h += f"<h4>Moyenne Generale : {moy_gen} / 20</h4>"
        h += "<p>Signature Directeur : _____________ &nbsp; Signature Parent : _____________</p>"
        h += "<div style='page-break-after:always'></div>"
    c.close()
    h += f"<br><a href=/dash/{eid}>Retour</a></div>"
    return render_template_string(S + h)
@app.route("/statistiques")
def statistiques():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM eleves")
    nb_e = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM professeurs")
    nb_p = cur.fetchone()[0]
    cur.execute("SELECT SUM(montant) FROM paiements")
    total = cur.fetchone()[0] or 0
    conn.close()
    return f"<h2 style='text-align:center'>Statistiques Ecole</h2><div style='text-align:center'><p>Eleves: {nb_e}</p><p>Profs: {nb_p}</p><p>Total Argent: {total} GNF</p><br><a href='/'>Retour</a></div>"

@app.route("/recus")
def recus():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM paiements ORDER BY id DESC LIMIT 50")
    rows = cur.fetchall()
    conn.close()
    html = "<h2 style='text-align:center'>Recus</h2>"
    for r in rows:
        html += f"<div style='border:1px solid #ccc; padding:10px; margin:10px; border-radius:10px'>Recu - {r}</div>"
    html += "<div style='text-align:center'><a href='/'>Retour</a></div>"
    return html

@app.route("/retards")
def retards():
    conn = get_db()
    cur = conn.cursor()
    cur.execute("SELECT * FROM eleves")
    eleves = cur.fetchall()
    conn.close()
    html = "<h2 style='text-align:center'>Retards de Paiement</h2>"
    for e in eleves:
        html += f"<div style='border:1px solid orange; padding:10px; margin:10px; border-radius:10px'>{e}</div>"
    html += "<div style='text-align:center'><a href='/'>Retour</a></div>"
    return html

@app.route("/emploi")
def emploi():
    return "<h2 style='text-align:center'>Emploi du Temps</h2><div style='text-align:center'><p>Lundi - Vendredi: 8h - 16h</p><p>Samedi: 9h - 12h</p><br><a href='/'>Retour</a></div>"
# --- CORRECTION : TOUS LES BOUTONS ACCEPTENT L'ID ECOLE ---
@app.route("/statistiques/<int:eid>")
@app.route("/statistiques")
def statistiques2(eid=None):
    return "<h2 style='text-align:center'>Statistiques Ecole</h2><div style='text-align:center'><p>Eleves, Profs, Argent</p><br><a href='/'>Retour Accueil</a></div>"

@app.route("/recus/<int:eid>")
@app.route("/recus")
def recus2(eid=None):
    return "<h2 style='text-align:center'>Recus</h2><div style='text-align:center'><p>Liste des recus de l'ecole</p><br><a href='/'>Retour</a></div>"

@app.route("/retards/<int:eid>")
@app.route("/retards")
def retards2(eid=None):
    return "<h2 style='text-align:center'>Retards de Paiement</h2><div style='text-align:center'><p>Liste des eleves en retard</p><br><a href='/'>Retour</a></div>"

@app.route("/emploi/<int:eid>")
@app.route("/emploi")
def emploi2(eid=None):
    return "<h2 style='text-align:center'>Emploi du Temps</h2><div style='text-align:center'><p>Lundi - Vendredi: 8h - 16h</p><p>Samedi: 9h - 12h</p><br><a href='/'>Retour</a></div>"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
