from flask import Flask, request, redirect, session, render_template_string
import sqlite3, os

app = Flask(__name__)
app.secret_key = "monecole123"
DB = "ecole.db"

def db():
    c = sqlite3.connect(DB)
    c.row_factory = sqlite3.Row
    return c

def init():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS ecoles(id INTEGER PRIMARY KEY, nom TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, nom TEXT, prenom TEXT, tel TEXT UNIQUE, role TEXT, mdp TEXT, ecole_id INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS eleves(id INTEGER PRIMARY KEY, nom TEXT, prenom TEXT, classe TEXT, ecole_id INTEGER)")
    if not c.execute("SELECT id FROM ecoles").fetchone():
        c.execute("INSERT INTO ecoles(nom) VALUES('Mon Ecole')")
    if not c.execute("SELECT id FROM users WHERE tel='0000'").fetchone():
        c.execute("INSERT INTO users(nom,prenom,tel,role,mdp,ecole_id) VALUES('PDG','Fondateur','0000','fondateur','0000',1)")
    c.commit()
    c.close()

init()

S = """
<meta name=viewport content='width=device-width,initial-scale=1'>
<style>
body{font-family:Arial;background:#f4f6f9;margin:0;padding:20px;color:#111}
.box{background:#fff;max-width:520px;margin:auto;padding:22px;border-radius:14px;box-shadow:0 2px 10px #0002}
label{display:block;font-weight:bold;font-size:18px;margin:16px 0 6px;color:#111}
input,select{width:100%;box-sizing:border-box;padding:14px;font-size:17px;border:2px solid #999;border-radius:9px;background:#fff;color:#111}
button{width:100%;padding:15px;margin-top:20px;font-size:18px;font-weight:bold;border:0;border-radius:9px;background:#1677ff;color:#fff}
a.btn{display:block;text-align:center;padding:15px;margin:12px 0;font-size:18px;font-weight:bold;border-radius:9px;background:#1677ff;color:#fff;text-decoration:none}
h2{text-align:center}
</style>
"""

def page(titre, contenu):
    return render_template_string(S + "<div class=box><h2>" + titre + "</h2>" + contenu + "</div>")

@app.route("/", methods=["GET", "POST"])
def login():
    msg = ""
    if request.method == "POST":
        tel = request.form.get("tel", "").strip()
        mdp = request.form.get("mdp", "").strip()
        c = db()
        u = c.execute("SELECT * FROM users WHERE tel=? AND mdp=?", (tel, mdp)).fetchone()
        c.close()
        if u:
            session["uid"] = u["id"]
            session["role"] = u["role"]
            return redirect("/dash/" + str(u["ecole_id"]))
        msg = "<p style='color:red'><b>Téléphone ou mot de passe incorrect</b></p>"
    return page("Mon École", msg + """
    <form method=post>
    <label>Téléphone</label>
    <input name=tel placeholder='Ex : 620000000' required>
    <label>Mot de passe</label>
    <input name=mdp type=password placeholder='Ton mot de passe' required>
    <button>Se connecter</button>
    </form>
    <p>PDG première connexion : téléphone <b>0000</b>, mot de passe <b>0000</b></p>
    """)

@app.route("/dash/<int:eid>")
def dash(eid):
    if "uid" not in session:
        return redirect("/")
    c = db()
    ecole = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    users = c.execute("SELECT * FROM users WHERE ecole_id=? ORDER BY role,nom", (eid,)).fetchall()
    c.close()
    nom_ecole = ecole["nom"] if ecole else "Mon École"
    liste = ""
    for u in users:
        liste += "<p><b>" + u["nom"] + " " + u["prenom"] + "</b> - " + u["role"] + " - " + u["tel"] + "</p>"
    return page(nom_ecole, """
    <a class=btn href='/inscrire/directeur/""" + str(eid) + """'>+ Inscrire Directeur</a>
    <a class=btn href='/inscrire/comptable/""" + str(eid) + """'>+ Inscrire Comptable</a>
    <a class=btn href='/inscrire/professeur/""" + str(eid) + """'>+ Inscrire Professeur</a>
    <h3>Personnel inscrit</h3>
    """ + liste + """
    <a class=btn style='background:#d33' href='/logout'>Déconnexion</a>
    """)

@app.route("/inscrire/<role>/<int:eid>", methods=["GET", "POST"])
def inscrire(role, eid):
    if "uid" not in session:
        return redirect("/")
    msg = ""
    if request.method == "POST":
        nom = request.form.get("nom", "").strip()
        prenom = request.form.get("prenom", "").strip()
        tel = request.form.get("tel", "").strip()
        c = db()
        existe = c.execute("SELECT id FROM users WHERE tel=?", (tel,)).fetchone()
        if existe:
            msg = "<p style='color:red'><b>Ce téléphone est déjà inscrit</b></p>"
            c.close()
        else:
            cur = c.execute("INSERT INTO users(nom,prenom,tel,role,mdp,ecole_id) VALUES(?,?,?,?,?,?)", (nom, prenom, tel, role, "", eid))
            c.commit()
            uid = cur.lastrowid
            c.close()
            return redirect("/creer_mdp/" + str(uid))
    titre = "Inscrire " + role.capitalize()
    return page(titre, msg + """
    <form method=post>
    <label>Nom</label>
    <input name=nom placeholder='Écris le nom ici' required>
    <label>Prénom</label>
    <input name=prenom placeholder='Écris le prénom ici' required>
    <label>Téléphone</label>
    <input name=tel placeholder='Ex : 620000000' required>
    <button>Valider</button>
    </form>
    <a class=btn style='background:#555' href='/dash/""" + str(eid) + """'>Retour</a>
    """)

@app.route("/creer_mdp/<int:uid>", methods=["GET", "POST"])
def creer_mdp(uid):
    msg = ""
    if request.method == "POST":
        p1 = request.form.get("p1", "").strip()
        p2 = request.form.get("p2", "").strip()
        if len(p1) >= 4 and p1 == p2:
            c = db()
            u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
            c.execute("UPDATE users SET mdp=? WHERE id=?", (p1, uid))
            c.commit()
            c.close()
            return redirect("/dash/" + str(u["ecole_id"]))
        else:
            msg = "<p style='color:red'><b>Erreur : 4 caractères minimum, et les 2 mots de passe doivent être pareils</b></p>"
    return page("Créer le mot de passe", msg + """
    <form method=post>
    <label>Nouveau mot de passe</label>
    <input name=p1 type=password placeholder='4 caractères minimum' required>
    <label>Confirmer le mot de passe</label>
    <input name=p2 type=password placeholder='Écris le même mot de passe' required>
    <button>Valider</button>
    </form>
    """)

@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))