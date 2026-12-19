import os, random
from flask import Flask, request, redirect, render_template_string
import sqlite3
from datetime import date

app = Flask(__name__)
app.secret_key = "mon-ecole-secret-123"

def db():
    c = sqlite3.connect("ecole.db")
    c.row_factory = sqlite3.Row
    return c

def init():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS ecoles(id INTEGER PRIMARY KEY, nom TEXT, directeur TEXT, tel TEXT, ville TEXT, mdp TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS eleves(id INTEGER PRIMARY KEY, ecole INTEGER, nom TEXT, prenom TEXT, classe TEXT, parent TEXT, tel TEXT, total INTEGER, paye INTEGER)")
    c.execute("CREATE TABLE IF NOT EXISTS profs(id INTEGER PRIMARY KEY, ecole INTEGER, nom TEXT, prenom TEXT, matiere TEXT, tel TEXT, classe TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, ecole INTEGER, eleve INTEGER, matiere TEXT, note REAL)")
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, ecole INTEGER, nom TEXT, prenom TEXT, tel TEXT, role TEXT, identifiant TEXT, mdp TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS paiements(id INTEGER PRIMARY KEY, ecole INTEGER, eleve INTEGER, montant INTEGER, date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS demandes_paiement(id INTEGER PRIMARY KEY, ecole INTEGER, nom_ecole TEXT, montant INTEGER, code TEXT, tel_envoyeur TEXT, statut TEXT, date TEXT)")
    c.commit(); c.close()

init()
S = "<style>body{font-family:Arial;padding:15px;background:#f5f5f5}.b{background:#fff;padding:18px;border-radius:12px;max-width:600px;margin:auto}input,select,textarea{width:100%;padding:12px;margin:7px 0;border:1px solid #ccc;border-radius:8px}button,.btn{display:block;width:100%;padding:13px;margin:7px 0;background:#1a73e8;color:#fff;border:none;border-radius:8px;text-align:center;text-decoration:none}table{width:100%;border-collapse:collapse}td,th{border:1px solid #ddd;padding:7px}h3.classe{background:#1a73e8;color:#fff;padding:10px;border-radius:8px}</style>"

def num(v):
    try: return int(str(v or 0).replace(" ", ""))
    except: return 0

def gen_identifiant(nom):
    base = "".join([x for x in (nom or "USER").upper() if x.isalpha()])[:6] or "USER"
    return f"{base}-{random.randint(1000,9999)}"

CLASSES = ["Petite Section","Moyenne Section","Grande Section","CI","CP1","CP2","CE1","CE2","CM1","CM2","7eme","8eme","9eme","10eme","11eme","12eme","Terminale"]
CLASSES_OPTIONS = "".join([f"<option>{c}</option>" for c in CLASSES])

@app.route("/")
def home():
    return """
    <div style='text-align:center; padding:20px; font-family:Arial; max-width:500px; margin:auto'>
        <h1 style='color:#1a237e; font-size:36px'>🎓 KABA EDU</h1>
        <p style='color:grey'>L'ecole connectee</p>
        <h2>Bienvenue sur <span style='color:#1976d2'>KABA EDU</span></h2>
        <p>Gerez vos eleves, vos enseignants et vos finances en toute simplicite.</p><br>
        <a href='/inscrire-ecole'><button style='padding:15px 25px; background:#2e7d32; color:white; border:none; border-radius:10px; font-size:16px; margin:5px'>Commencer Gratuitement</button></a>
        <a href='/liste'><button style='padding:15px 25px; background:#1976d2; color:white; border:none; border-radius:10px; font-size:16px; margin:5px'>Se Connecter</button></a>
        <br><br><a href='/inscrire-ecole'><button style='padding:15px; width:90%; background:#2e7d32; color:white; border:none; border-radius:10px; font-size:16px'>Commencer Gratuitement</button></a>
        <p style='color:grey; font-size:12px'>© 2026 KABA EDU</p>
    </div>
    """

@app.route("/inscrire-ecole", methods=["GET", "POST"])
def inscrire_ecole():
    if request.method == "POST":
        c = db()
        cur = c.execute("INSERT INTO ecoles(nom,directeur,tel,ville,mdp) VALUES(?,?,?,?,?)", (request.form.get("nom") or "", request.form.get("directeur") or "", request.form.get("tel") or "", request.form.get("ville") or "", request.form.get("mdp") or "1234"))
        eid = cur.lastrowid; c.commit(); c.close()
        return redirect("/connexion/" + str(eid))
    h = "<div class=b><h2>Creer mon ecole</h2><form method=POST><input name=nom placeholder='Nom de ecole' required><input name=directeur placeholder='Nom directeur' required><input name=tel placeholder='Telephone' required><input name=ville placeholder='Ville'><input type=password name=mdp placeholder='Mot de passe (ex: 1234)' required><button>CREER MON ECOLE</button></form><a href=/>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/liste")
def liste():
    c = db(); rows = c.execute("SELECT * FROM ecoles").fetchall(); c.close()
    h = "<div class=b><h2>Mes Ecoles</h2>"
    for r in rows: h += f"<p><b>{r['nom']}</b></p><a class=btn href=/connexion/{r['id']}>ENTRER</a><a class=btn style='background:#e53935' href=/supprimer_ecole/{r['id']}>SUPPRIMER</a><hr>"
    h += "<a class=btn style='background:#2e7d32' href=/inscrire-ecole>CREER UNE NOUVELLE ECOLE</a><a href=/>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/logout")
def logout(): return redirect("/")

@app.route("/connexion/<int:eid>", methods=["GET", "POST"])
def connexion(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/liste")
    msg = ""
    if request.method == "POST":
        if (request.form.get("mdp") or "") == (e["mdp"] or "1234"):
            c.close(); return redirect(f"/choisir-role/{eid}")
        else: msg = "<p style='color:red'>Mot de passe faux !</p>"
    c.close()
    h = f"<div class=b><h2>{e['nom']}</h2>{msg}<p>Mot de passe de l'ecole (PDG)</p><form method=POST><input type=password name=mdp placeholder='Mot de passe' required><button>ENTRER</button></form><a href=/liste>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/choisir-role/<int:eid>")
def choisir_role(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); c.close()
    if not e: return redirect("/liste")
    return f"""
    <div style='text-align:center; padding:20px; font-family:Arial; max-width:500px; margin:auto'>
        <h1 style='color:#1a237e'>🎓 KABA EDU</h1><h2>{e['nom']}</h2><p>Qui es-tu ? Choisis ton role</p><br>
        <a href='/login-role/{eid}/directeur'><button style='padding:18px; width:100%; background:#1976d2; color:white; border:none; border-radius:12px; font-size:18px; margin:8px 0'>👨‍🏫 DIRECTEUR</button></a>
        <a href='/login-role/{eid}/comptable'><button style='padding:18px; width:100%; background:#2e7d32; color:white; border:none; border-radius:12px; font-size:18px; margin:8px 0'>🧮 COMPTABLE</button></a>
        <a href='/login-role/{eid}/pdg'><button style='padding:18px; width:100%; background:#ef6c00; color:white; border:none; border-radius:12px; font-size:18px; margin:8px 0'>💼 PDG / FONDATEUR</button></a>
        <br><a href='/liste'>Retour</a>
    </div>
    """

@app.route("/login-role/<int:eid>/<role>", methods=["GET", "POST"])
def login_role(eid, role):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/liste")
    msg = ""
    if request.method == "POST":
        identifiant = (request.form.get("identifiant") or "").strip().upper()
        mdp = request.form.get("mdp") or ""
        if role == "pdg":
            if mdp == (e["mdp"] or "1234"): c.close(); return redirect(f"/dash/{eid}?role=pdg")
            else: msg = "<p style='color:red'>Mot de passe PDG faux !</p>"
        else:
            u = c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?", (eid, role, identifiant)).fetchone()
            if not u: msg = "<p style='color:red'>Identifiant introuvable. Demande au PDG de t'inscrire.</p>"
            elif not u["mdp"]: c.close(); return redirect(f"/creer-mdp/{u['id']}")
            elif u["mdp"] == mdp: c.close(); return redirect(f"/dash/{eid}?role={role}")
            else: msg = "<p style='color:red'>Mot de passe faux !</p>"
    c.close()
    titre = {"directeur":"DIRECTEUR","comptable":"COMPTABLE","pdg":"PDG / FONDATEUR"}.get(role, role.upper())
    couleur = {"directeur":"#1976d2","comptable":"#2e7d32","pdg":"#ef6c00"}.get(role, "#1976d2")
    h = f"<div class=b><h2 style='color:{couleur}'>{titre}</h2>{msg}<p>{e['nom']}</p><form method=POST>"
    if role != "pdg": h += "<input name=identifiant placeholder='Ton identifiant (ex: SYLLA-4821)' required>"
    h += "<input type=password name=mdp placeholder='Mot de passe' required><button>ENTRER</button></form><a href=/choisir-role/{eid}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/inscrire-directeur/<int:eid>", methods=["GET", "POST"])
def inscrire_directeur(eid): return inscrire_user(eid, "directeur")
@app.route("/inscrire-comptable/<int:eid>", methods=["GET", "POST"])
def inscrire_comptable(eid): return inscrire_user(eid, "comptable")

def inscrire_user(eid, role):
    if request.method == "POST":
        nom = request.form.get("nom") or ""; prenom = request.form.get("prenom") or ""; tel = request.form.get("tel") or ""
        identifiant = gen_identifiant(nom)
        c = db(); cur = c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp) VALUES(?,?,?,?,?,?,?)", (eid, nom, prenom, tel, role, identifiant, "")); uid = cur.lastrowid; c.commit(); c.close()
        return redirect(f"/identifiant-cree/{uid}")
    titre = "Inscrire un Directeur" if role=="directeur" else "Inscrire un Comptable"
    h = f"<div class=b><h2>{titre}</h2><p>Tu mets juste Nom, Prenom, Telephone. L'application cree l'identifiant toute seule.</p><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><input name=tel placeholder='Numero de telephone' required><button>CREER IDENTIFIANT</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/identifiant-cree/<int:uid>")
def identifiant_cree(uid):
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone(); c.close()
    if not u: return redirect("/")
    h = f"<div class=b><h2>✅ {u['role'].upper()} cree !</h2><p><b>Nom :</b> {u['nom']} {u['prenom']}<br><b>Telephone :</b> {u['tel']}</p><div style='background:#e3f2fd; padding:15px; border-radius:10px; text-align:center'><p>Son identifiant :</p><h1 style='color:#1976d2'>{u['identifiant']}</h1><p>Envoie cet identifiant sur WhatsApp a {u['prenom']}.</p></div><a class=btn href=/creer-mdp/{u['id']}>CREER MOT DE PASSE</a><a href=/dash/{u['ecole']}?role=pdg>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/creer-mdp/<int:uid>", methods=["GET", "POST"])
def creer_mdp(uid):
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u: c.close(); return redirect("/")
    msg = ""
    if request.method == "POST":
        p1 = request.form.get("mdp1") or ""; p2 = request.form.get("mdp2") or ""
        if len(p1) < 4: msg = "<p style='color:red'>Mot de passe trop court, mets au moins 4 caracteres.</p>"
        elif p1 != p2: msg = "<p style='color:red'>Les 2 mots de passe ne sont pas les memes !</p>"
        else:
            c.execute("UPDATE users SET mdp=? WHERE id=?", (p1, uid)); c.commit(); c.close(); return redirect(f"/login-role/{u['ecole']}/{u['role']}")
    c.close()
    h = f"<div class=b><h2>Bonjour {u['prenom']} !</h2><p>Ton identifiant : <b>{u['identifiant']}</b></p>{msg}<p>Cree ton mot de passe :</p><form method=POST><input type=password name=mdp1 placeholder='Creer un mot de passe' required><input type=password name=mdp2 placeholder='Confirmer le mot de passe' required><button>TERMINER</button></form></div>"
    return render_template_string(S + h)

@app.route("/dash/<int:eid>")
def dash(eid):
    role = request.args.get("role", "pdg")
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/")
    nb_e = c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0]
    nb_p = c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?", (eid,)).fetchone()[0]
    total = c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] or 0
    retards = c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=? AND (total - paye) > 0", (eid,)).fetchone()[0]
    c.close()
    show_directeur = role in ["pdg", "directeur"]
    show_comptable = role in ["pdg", "comptable"]
    show_pdg = role == "pdg"
    # Boutons haut selon role : Comptable = seulement Inscrire Eleve, Directeur/PDG = Eleve + Prof
    top_btns = f"<a href='/eleve/{eid}?role={role}'><button style='padding:15px; width:100%; background:#2e7d32; color:white; border:none; border-radius:12px; font-size:16px; margin:5px 0'>+ INSCRIRE UN ELEVE</button></a>"
    if role in ["pdg", "directeur"]:
        top_btns += f"<a href='/profs/{eid}?role={role}'><button style='padding:15px; width:100%; background:#1976d2; color:white; border:none; border-radius:12px; font-size:16px; margin:5px 0'>+ INSCRIRE UN PROF</button></a>"
    dir_html = ""
    if show_directeur:
        dir_html = f"""
        <div style='background:#e3f2fd; border-radius:15px; padding:15px; margin:10px 0; text-align:left'>
            <h3>1 - DIRECTEUR</h3>
            <a href='/eleves/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Voir Eleves par Classe</button></a>
            <a href='/profs/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Voir Profs</button></a>
            <a href='/resultats/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Resultats</button></a>
            <a href='/bulletins/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Bulletins par Classe</button></a>
            <a href='/eleve/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px; background:#2e7d32; color:white'>+ Inscrire un eleve</button></a>
            <a href='/beaucoup/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Inscrire beaucoup a la fois</button></a>
            <a href='/photo/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Inscrire par photo</button></a>
            <a href='/profs/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>+ Inscrire un Prof</button></a>
        </div>
        """
    compt_html = ""
    if show_comptable:
        compt_html = f"""
        <div style='background:#e8f5e9; border-radius:15px; padding:15px; margin:10px 0; text-align:left'>
            <h3>2 - COMPTABLE</h3>
            <a href='/paiements/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px; background:#2e7d32; color:white'>Gerer Paiements - Recette Jour / Mois</button></a>
            <a href='/recus/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Recus par Classe</button></a>
            <a href='/retards/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>Retards de paiement ({retards})</button></a>
            <a href='/eleve/{eid}?role={role}'><button style='padding:12px; margin:3px; border-radius:10px'>+ Inscrire un eleve</button></a>
        </div>
        """
    pdg_html = ""
    if show_pdg:
        pdg_html = f"""
        <div style='background:#fff3e0; border-radius:15px; padding:15px; margin:10px 0; text-align:left'>
            <h3>3 - PDG / FONDATEUR</h3>
            <a href='/dash/{eid}?role=pdg'><button style='padding:12px; margin:3px; border-radius:10px'>Tableau de Bord</button></a>
            <a href='/statistiques/{eid}?role=pdg'><button style='padding:12px; margin:3px; border-radius:10px'>Statistiques</button></a>
            <a href='/inscrire-directeur/{eid}'><button style='padding:12px; margin:3px; border-radius:10px; background:#ef6c00; color:white'>+ Inscrire un Directeur</button></a>
            <a href='/inscrire-comptable/{eid}'><button style='padding:12px; margin:3px; border-radius:10px; background:#ef6c00; color:white'>+ Inscrire un Comptable</button></a>
            <a href='/abonnement'><button style='padding:12px; margin:3px; border-radius:10px'>Payer Abonnement</button></a>
        </div>
        """
    return f"""
    <div style='text-align:center; padding:15px; font-family:Arial; max-width:500px; margin:auto'>
        <h1 style='color:#1a237e'>🎓 KABA EDU</h1><h2>{e['nom']}</h2><p>Bienvenue - Role : {role.upper()}</p>
        <div style='display:flex; gap:10px; justify-content:center'>
            <div style='background:#e3f2fd; padding:15px; border-radius:15px; flex:1'><h2>{nb_e}</h2><p>Eleves</p></div>
            <div style='background:#fff3e0; padding:15px; border-radius:15px; flex:1'><h2>{nb_p}</h2><p>Profs</p></div>
            <div style='background:#e8f5e9; padding:15px; border-radius:15px; flex:1'><h2>{total} GNF</h2><p>Recettes</p></div>
        </div><br>{top_btns}{dir_html}{compt_html}{pdg_html}
        <a href='/choisir-role/{eid}'><button style='padding:15px; width:90%; background:#666; color:white; border-radius:10px'>Changer de Role</button></a>
        <a href='/logout'><button style='padding:15px; width:90%; background:red; color:white; border-radius:10px'>Deconnexion</button></a>
    </div>
    """

# --- ELEVES PAR CLASSE : chaque classe son groupe ---
@app.route("/eleves/<int:eid>")
@app.route("/liste/<int:eid>")
def eleves_liste(eid):
    role = request.args.get("role", "pdg")
    classe_filtre = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if classe_filtre:
        rows = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?", (eid, classe_filtre)).fetchall()
    else:
        rows = c.execute("SELECT * FROM eleves WHERE ecole=?", (eid,)).fetchall()
    c.close()
    # Grouper par classe
    groupes = {}
    for r in rows: groupes.setdefault(r["classe"] or "Sans classe", []).append(r)
    h = f"<div class=b><h2>Eleves par Classe - {ec['nom'] if ec else ''}</h2><a class=btn style='background:#2e7d32' href=/eleve/{eid}?role={role}>+ INSCRIRE UN ELEVE</a>"
    h += f"<p>Choisis une classe :</p><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes les classes</option>"
    for cl in CLASSES:
        sel = "selected" if cl == classe_filtre else ""
        h += f"<option {sel}>{cl}</option>"
    h += f"</select><input type=hidden name=role value={role}></form>"
    if not rows: h += "<p>Aucun eleve dans cette classe.</p>"
    for cl in sorted(groupes.keys()):
        liste = groupes[cl]
        h += f"<h3 class=classe>📚 {cl} - {len(liste)} eleves</h3>"
        for r in liste:
            reste = (r["total"] or 0) - (r["paye"] or 0)
            h += f"<p><b>{r['nom']} {r['prenom']}</b> - Paye: {r['paye']} / {r['total']} - Reste: {reste} <br><a href=/bulletin/{r['id']}>Bulletin</a></p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/paiements/<int:eid>", methods=["GET", "POST"])
def paiements(eid):
    role = request.args.get("role", "pdg")
    today = str(date.today())
    mois = today[:7]
    c = db()
    if request.method == "POST":
        eleve_id = num(request.form.get("eleve")); montant = num(request.form.get("montant"))
        if eleve_id and montant:
            c.execute("UPDATE eleves SET paye = paye + ? WHERE id=? AND ecole=?", (montant, eleve_id, eid))
            c.execute("INSERT INTO paiements(ecole,eleve,montant,date) VALUES(?,?,?,?)", (eid, eleve_id, montant, today))
            c.commit()
    rows = c.execute("SELECT * FROM eleves WHERE ecole=?", (eid,)).fetchall()
    total_paye = c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] or 0
    total_du = c.execute("SELECT SUM(total) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] or 0
    recette_jour = c.execute("SELECT SUM(montant) FROM paiements WHERE ecole=? AND date=?", (eid, today)).fetchone()[0] or 0
    recette_mois = c.execute("SELECT SUM(montant) FROM paiements WHERE ecole=? AND date LIKE ?", (eid, mois + "%")).fetchone()[0] or 0
    c.close()
    opt = "".join([f"<option value={r['id']}>{r['nom']} {r['prenom']} - {r['classe']}</option>" for r in rows])
    h = f"<div class=b><h2>Argent de mon ecole</h2><div style='background:#e8f5e9; padding:12px; border-radius:10px'><p><b>💰 Recette du jour ({today}) : {recette_jour} GNF</b><br><b>📅 Recette du mois ({mois}) : {recette_mois} GNF</b><br><b>Total paye : {total_paye} GNF</b><br><b>Total du : {total_du} GNF</b><br><b>Reste : {total_du - total_paye} GNF</b></p></div>"
    h += f"<form method=POST><select name=eleve>{opt}</select><input name=montant placeholder='Montant paye' required><button>ENREGISTRER PAIEMENT</button></form>"
    # Grouper par classe
    groupes = {}
    for r in rows: groupes.setdefault(r["classe"] or "Sans classe", []).append(r)
    for cl in sorted(groupes.keys()):
        h += f"<h3 class=classe>{cl}</h3>"
        for r in groupes[cl]: h += f"<p>{r['nom']} {r['prenom']} - Paye {r['paye']} / {r['total']}</p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/eleve/<int:eid>", methods=["GET", "POST"])
def eleve(eid):
    role = request.args.get("role", "pdg")
    if request.method == "POST":
        c = db()
        c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye) VALUES(?,?,?,?,?,?,?,?)", (eid, request.form.get("nom") or "", request.form.get("prenom") or "", request.form.get("classe") or "", request.form.get("parent") or "", request.form.get("tel") or "", num(request.form.get("total")), num(request.form.get("paye"))))
        c.commit(); c.close()
        return redirect(f"/eleves/{eid}?role={role}&classe={request.form.get('classe') or ''}")
    h = f"<div class=b><h2>Inscrire un eleve par Classe</h2><p>Choisis sa classe, il ira directement dans son groupe.</p><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><select name=classe required>{CLASSES_OPTIONS}</select><input name=parent placeholder='Parent' required><input name=tel placeholder='Telephone' required><input name=total placeholder='Frais total'><input name=paye placeholder='Frais paye'><button>ENREGISTRER DANS SA CLASSE</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/beaucoup/<int:eid>", methods=["GET", "POST"])
def beaucoup(eid):
    role = request.args.get("role", "pdg")
    msg = ""
    if request.method == "POST":
        lignes = (request.form.get("liste") or "").splitlines(); c = db(); n = 0
        for li in lignes:
            p = li.split(",")
            if len(p) >= 3:
                c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye) VALUES(?,?,?,?,?,?,?,?)", (eid, p[0].strip(), p[1].strip(), p[2].strip(), "", "", 0, 0)); n += 1
        c.commit(); c.close(); msg = f"<p>{n} eleves ajoutes</p>"
    h = f"<div class=b><h2>Inscrire beaucoup</h2>{msg}<p>Nom, Prenom, Classe</p><form method=POST><textarea name=liste rows=6></textarea><button>ENREGISTRER TOUS</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/photo/<int:eid>", methods=["GET", "POST"])
def photo(eid):
    role = request.args.get("role", "pdg")
    msg = ""
    if request.method == "POST":
        c = db(); nom = request.form.get("nom") or ""; prenom = request.form.get("prenom") or ""; classe = request.form.get("classe") or ""
        if nom and prenom:
            c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye) VALUES(?,?,?,?,?,?,?,?)", (eid, nom, prenom, classe, "", "", 0, 0)); c.commit(); msg = "<p>Eleve ajoute avec photo !</p>"
        c.close()
    h = f"<div class=b><h2>Inscrire par photo</h2>{msg}<form method=POST><input type=file><input name=nom placeholder='Nom eleve' required><input name=prenom placeholder='Prenom' required><select name=classe>{CLASSES_OPTIONS}</select><button>ENREGISTRER AVEC PHOTO</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/profs/<int:eid>", methods=["GET", "POST"])
@app.route("/prof/<int:eid>", methods=["GET", "POST"])
def profs(eid):
    role = request.args.get("role", "pdg")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if request.method == "POST":
        nom = request.form.get("nom") or ""; cycle = request.form.get("cycle") or "Primaire"; classe = request.form.get("classe") or ""; matiere = request.form.get("matiere") or ""
        if cycle in ["Maternelle", "Primaire"]: matiere = "Toutes matieres"
        c.execute("INSERT INTO profs(ecole,nom,classe,matiere) VALUES(?,?,?,?)", (eid, nom + " [" + cycle + "]", classe, matiere)); c.commit()
    profs_list = c.execute("SELECT * FROM profs WHERE ecole=?", (eid,)).fetchall(); c.close()
    h = f"<div class=b><h2>Professeurs - {ec['nom'] if ec else ''}</h2><form method=POST><input name=nom placeholder='Nom professeur' required><select name=cycle required><option>Maternelle</option><option>Primaire</option><option>College</option><option>Lycee</option></select><select name=classe required>{CLASSES_OPTIONS}</select><select name=matiere><option>Toutes matieres</option><option>Francais</option><option>Maths</option><option>Anglais</option><option>Histoire-Geo</option><option>Physique</option><option>Chimie</option><option>Biologie</option><option>Economie</option><option>Philosophie</option></select><button>AJOUTER PROF</button></form>"
    for p in profs_list: h += f"<p>{p['nom']} - Classe : {p['classe']} - Matiere : {p['matiere']}</p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/resultats/<int:eid>", methods=["GET", "POST"])
def resultats(eid):
    role = request.args.get("role", "pdg")
    c = db(); ev = c.execute("SELECT * FROM eleves WHERE ecole=?", (eid,)).fetchall()
    if request.method == "POST":
        c.execute("INSERT INTO notes(ecole,eleve,matiere,note) VALUES(?,?,?,?)", (eid, num(request.form.get("eleve")), request.form.get("matiere") or "", num(request.form.get("note")))); c.commit()
    ns = c.execute("SELECT notes.*, eleves.nom, eleves.prenom FROM notes JOIN eleves ON notes.eleve=eleves.id WHERE notes.ecole=?", (eid,)).fetchall(); c.close()
    opt = "".join([f"<option value={e['id']}>{e['nom']} {e['prenom']} - {e['classe']}</option>" for e in ev])
    h = f"<div class=b><h2>Resultats</h2><form method=POST><select name=eleve>{opt}</select><input name=matiere placeholder='Matiere' required><input name=note placeholder='Note sur 20'><button>ENREGISTRER NOTE</button></form><table><tr><th>Eleve</th><th>Matiere</th><th>Note</th></tr>"
    for n in ns: h += f"<tr><td>{n['nom']} {n['prenom']}</td><td>{n['matiere']}</td><td>{n['note']}</td></tr>"
    h += f"</table><a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/abonnement")
def abonnement():
    return "<h2 style='text-align:center'>Abonnement KAIRABA KABA</h2><div style='text-align:center; padding:20px'><div style='border:2px solid blue; padding:20px; margin:10px; border-radius:15px'><h3>PAR MOIS</h3><h2>300.000 GNF / mois</h2></div><div style='border:2px solid orange; padding:20px; margin:10px; border-radius:15px; background:#fff8e1'><h3>ANNEE SCOLAIRE - 9 MOIS</h3><h2>2.500.000 GNF / an</h2></div><a href='/'>Retour</a></div>"

@app.route("/fondateur/<int:eid>")
def fondateur(eid):
    c = db(); ne = c.execute("SELECT COUNT(*) FROM ecoles").fetchone()[0]; c.close()
    h = f"<div class=b><h2>Fondateur PDG</h2><p>Nombre ecoles : {ne}</p><a href=/dash/{eid}?role=pdg>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/directeur/<int:eid>")
def directeur(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); ne = c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0]; c.close()
    h = f"<div class=b><h2>Directeur</h2><p>Ecole : {e['nom'] if e else ''}<br>Eleves : {ne}</p><a href=/dash/{eid}?role=directeur>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/supprimer_ecole/<int:eid>", methods=["GET", "POST"])
def supprimer_ecole(eid):
    if request.method == "POST":
        code = request.form.get("code") or ""
        if code == "PDG271108":
            c = db(); c.execute("DELETE FROM ecoles WHERE id=?", (eid,)); c.execute("DELETE FROM eleves WHERE ecole=?", (eid,)); c.execute("DELETE FROM profs WHERE ecole=?", (eid,)); c.execute("DELETE FROM notes WHERE ecole=?", (eid,)); c.commit(); c.close(); return redirect("/liste")
        else:
            h = "<div class=b><h2>Code faux !</h2><a href=/liste>Retour</a></div>"; return render_template_string(S + h)
    h = "<div class=b><h2>Supprimer cette ecole ?</h2><form method=POST><input type=password name=code placeholder='CODE FONDATEUR' required><button>SUPPRIMER DEFINITIVEMENT</button></form><a href=/liste>Annuler</a></div>"
    return render_template_string(S + h)

@app.route("/bulletin/<int:eid>")
def bulletin(eid):
    c = db(); el = c.execute("SELECT * FROM eleves WHERE id=?", (eid,)).fetchone()
    if not el: c.close(); return redirect("/liste")
    ec = c.execute("SELECT * FROM ecoles WHERE id=?", (el["ecole"],)).fetchone()
    notes = c.execute("SELECT * FROM notes WHERE eleve=?", (eid,)).fetchall()
    mats = {}
    for n in notes: mats.setdefault(n["matiere"], []).append(n["note"])
    lignes = ""; total = 0; nb = 0
    for m, ns in mats.items():
        moy = sum(ns) / len(ns); total += moy; nb += 1; lignes += f"<tr><td>{m}</td><td>{round(moy,2)}</td></tr>"
    moy_gen = round(total / nb, 2) if nb else 0; c.close()
    h = f"<div class=b><h2 style='text-align:center'>BULLETIN DE NOTES</h2><h3 style='text-align:center'>{ec['nom'] if ec else ''}</h3><p><b>Eleve :</b> {el['nom']} &nbsp; <b>Classe :</b> {el['classe']}</p><table border=1 width=100% cellpadding=8><tr><th>Matiere</th><th>Moyenne</th></tr>{lignes}</table><h3>Moyenne Generale : {moy_gen} / 20</h3><button onclick='window.print()'>IMPRIMER BULLETIN</button><br><a href=/dash/{el['ecole']}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/bulletins/<int:eid>")
def bulletins_par_classe(eid):
    role = request.args.get("role", "pdg")
    classe = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?", (eid, classe)).fetchall() if classe else []
    c.close()
    h = f"<div class=b><h2>Bulletins par Classe - {ec['nom'] if ec else ''}</h2><p>Choisis la classe :</p><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>-- Choisir une classe --</option>"
    for cl in CLASSES:
        sel = "selected" if cl == classe else ""
        h += f"<option {sel}>{cl}</option>"
    h += f"</select><input type=hidden name=role value={role}></form>"
    if classe:
        h += f"<h3 class=classe>📚 {classe} - {len(eleves)} eleves</h3>"
        for el in eleves: h += f"<p>{el['nom']} {el['prenom']} - <a href=/bulletin/{el['id']}>Voir Bulletin</a> - <a href=/bulletins_classe/{eid}/{classe}>Imprimer toute la classe</a></p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"
    return render_template_string(S + h)

@app.route("/bulletins_classe/<int:eid>/<classe>")
def bulletins_classe(eid, classe):
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?", (eid, classe)).fetchall()
    h = f"<div class=b><h2 style='text-align:center'>BULLETINS - CLASSE {classe}</h2><h3 style='text-align:center'>{ec['nom'] if ec else ''}</h3><button onclick='window.print()'>IMPRIMER TOUTE LA CLASSE</button>"
    for el in eleves:
        notes = c.execute("SELECT * FROM notes WHERE eleve=?", (el["id"],)).fetchall(); mats = {}
        for n in notes: mats.setdefault(n["matiere"], []).append(n["note"])
        total = 0; nb = 0; lignes = ""
        for m, ns in mats.items():
            moy = sum(ns) / len(ns); total += moy; nb += 1; lignes += f"<tr><td>{m}</td><td>{round(moy,2)}</td></tr>"
        moy_gen = round(total / nb, 2) if nb else 0
        h += f"<hr><h3>Eleve : {el['nom']} - Classe : {el['classe']}</h3><table border=1 width=100% cellpadding=8><tr><th>Matiere</th><th>Moyenne</th></tr>{lignes}</table><h4>Moyenne Generale : {moy_gen} / 20</h4>"
    c.close(); h += f"<br><a href=/dash/{eid}>Retour</a></div>"; return render_template_string(S + h)

@app.route("/statistiques/<int:eid>")
@app.route("/statistiques")
def statistiques2(eid=None):
    c = db()
    if eid:
        nb_e = c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0]; nb_p = c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?", (eid,)).fetchone()[0]; total = c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] or 0
    else:
        nb_e = c.execute("SELECT COUNT(*) FROM eleves").fetchone()[0]; nb_p = c.execute("SELECT COUNT(*) FROM profs").fetchone()[0]; total = c.execute("SELECT SUM(paye) FROM eleves").fetchone()[0] or 0
    c.close(); back = f"/dash/{eid}?role=pdg" if eid else "/"
    return f"<div class=b><h2>Statistiques Ecole</h2><p>Eleves: {nb_e}</p><p>Profs: {nb_p}</p><p>Total Argent: {total} GNF</p><br><a href='{back}'>Retour</a></div>"

@app.route("/recus/<int:eid>")
@app.route("/recus")
def recus2(eid=None):
    role = request.args.get("role", "pdg")
    classe_filtre = request.args.get("classe", "")
    c = db()
    if eid:
        if classe_filtre: rows = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=? AND paye>0", (eid, classe_filtre)).fetchall()
        else: rows = c.execute("SELECT * FROM eleves WHERE ecole=? AND paye>0", (eid,)).fetchall()
    else:
        rows = c.execute("SELECT * FROM eleves WHERE paye>0").fetchall()
    c.close()
    html = "<div class=b><h2>Recus par Classe</h2>"
    html += f"<form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes les classes</option>"
    for cl in CLASSES:
        sel = "selected" if cl == classe_filtre else ""
        html += f"<option {sel}>{cl}</option>"
    html += f"</select><input type=hidden name=role value={role}></form>"
    groupes = {}
    for r in rows: groupes.setdefault(r["classe"] or "Sans classe", []).append(r)
    for cl in sorted(groupes.keys()):
        html += f"<h3 class=classe>📚 {cl} - {len(groupes[cl])} recus</h3>"
        for r in groupes[cl]: html += f"<div style='border:1px solid #ccc; padding:10px; margin:10px; border-radius:10px'>Recu - {r['nom']} {r['prenom']} - {r['classe']} - Paye: {r['paye']} GNF / {r['total']} GNF</div>"
    back = f"/dash/{eid}?role={role}" if eid else "/"; html += f"<br><a href='{back}'>Retour</a></div>"; return render_template_string(S + html)

@app.route("/retards/<int:eid>")
@app.route("/retards")
def retards2(eid=None):
    role = request.args.get("role", "pdg")
    c = db(); rows = c.execute("SELECT * FROM eleves WHERE ecole=?" if eid else "SELECT * FROM eleves", (eid,) if eid else ()).fetchall(); c.close()
    html = "<div class=b><h2>Retards de Paiement par Classe</h2>"
    groupes = {}
    for e in rows:
        reste = (e["total"] or 0) - (e["paye"] or 0)
        if reste > 0: groupes.setdefault(e["classe"] or "Sans classe", []).append((e, reste))
    for cl in sorted(groupes.keys()):
        html += f"<h3 class=classe>📚 {cl}</h3>"
        for e, reste in groupes[cl]: html += f"<div style='border:1px solid orange; padding:10px; margin:10px; border-radius:10px'>{e['nom']} {e['prenom']} - {e['classe']} - Reste: {reste} GNF</div>"
    back = f"/dash/{eid}?role={role}" if eid else "/"; html += f"<br><a href='{back}'>Retour</a></div>"; return render_template_string(S + html)

@app.route("/emploi/<int:eid>")
@app.route("/emploi")
def emploi2(eid=None):
    back = f"/dash/{eid}?role=pdg" if eid else "/"
    return f"<div class=b><h2>Emploi du Temps</h2><p>Lundi - Vendredi: 8h - 16h</p><p>Samedi: 9h - 12h</p><br><a href='{back}'>Retour</a></div>"
@app.route("/abonnement/<int:eid>")
def abonnement(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); c.close()
    return f"""
    <div style='text-align:center; padding:20px; font-family:Arial; max-width:500px; margin:auto'>
        <h1>🎓 KABA EDU</h1>
        <h2>Tes 7 jours d'essai sont finis</h2>
        <p>Ecole : {e['nom'] if e else ''}</p>
        <div style='border:2px solid #2e7d32; padding:20px; border-radius:15px; margin:10px'>
            <h3>PAR MOIS</h3><h2>300.000 GNF / mois</h2>
            <a href='/payer/{eid}/300000'><button style='padding:15px; width:100%; background:#2e7d32; color:white; border:none; border-radius:10px'>PAYER 1 MOIS</button></a>
        </div>
        <div style='border:2px solid #ef6c00; padding:20px; border-radius:15px; background:#fff8e1; margin:10px'>
            <h3>ANNEE SCOLAIRE - 9 MOIS</h3><h2>2.500.000 GNF / an</h2>
            <a href='/payer/{eid}/2500000'><button style='padding:15px; width:100%; background:#ef6c00; color:white; border:none; border-radius:10px'>PAYER ANNEE</button></a>
        </div>
        <a href='/'>Retour</a>
    </div>
    """

@app.route("/payer/<int:eid>/<int:montant>", methods=["GET", "POST"])
def payer(eid, montant):
    from datetime import date
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if request.method == "POST":
        code = request.form.get("code") or ""; tel = request.form.get("tel") or ""
        c.execute("INSERT INTO demandes_paiement(ecole,nom_ecole,montant,code,tel_envoyeur,statut,date) VALUES(?,?,?,?,?,?,?)", (eid, e['nom'] if e else '', montant, code, tel, 'en_attente', str(date.today())))
        c.commit(); c.close()
        return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Demande envoyée !</h2><p>Le PDG va vérifier ton paiement et valider.</p><a href='/'>Retour</a></div>"
    c.close()
    return f"""
    <div style='text-align:center; padding:20px; font-family:Arial; max-width:500px; margin:auto'>
        <h2>Payer {montant} GNF</h2>
        <div style='background:#fff3e0; padding:20px; border-radius:15px; text-align:left'>
            <p><b>1. Envoie l'argent sur Orange Money :</b></p>
            <p>Numéro : <b style='font-size:22px'>623 96 27 90</b><br>Nom : <b style='font-size:22px'>KAIRABA KABA</b><br>Montant : <b>{montant} GNF</b></p>
        </div>
        <form method=POST>
            <input name=tel placeholder='Ton numéro qui a envoyé' required style='width:100%; padding:12px; margin:7px 0'>
            <input name=code placeholder='Code Orange Money (ex: OM123456)' required style='width:100%; padding:12px; margin:7px 0'>
            <button style='padding:15px; width:100%; background:#2e7d32; color:white; border:none; border-radius:10px'>J'AI PAYÉ</button>
        </form>
    </div>
    """

@app.route("/demandes-paiement/<int:eid>")
def demandes_paiement(eid):
    c = db()
    rows = c.execute("""
        SELECT demandes_paiement.*, ecoles.tel as tel_ecole, ecoles.directeur as nom_directeur
        FROM demandes_paiement
        LEFT JOIN ecoles ON demandes_paiement.ecole = ecoles.id
        WHERE demandes_paiement.statut='en_attente'
        ORDER BY demandes_paiement.id DESC
    """).fetchall()
    c.close()
    h = "<div style='padding:15px; font-family:Arial; max-width:600px; margin:auto'><h2>Demandes de Paiement - TOI SEUL PDG</h2><p>Vérifie sur ton Orange Money 623 96 27 90 si l'argent est arrivé avant de valider !</p>"
    if not rows: h += "<p>Aucune demande pour le moment.</p>"
    for r in rows:
        h += f"""<div style='border:2px solid orange; padding:15px; border-radius:12px; margin:10px 0'>
        <p><b>Ecole :</b> {r['nom_ecole']}<br>
        <b>Directeur :</b> {r['nom_directeur']}<br>
        <b>📞 Numéro de l'école :</b> <span style='font-size:20px; color:green'>{r['tel_ecole']}</span><br>
        <b>📞 Numéro qui a envoyé :</b> <span style='font-size:20px; color:blue'>{r['tel_envoyeur']}</span><br>
        <b>Montant :</b> {r['montant']} GNF<br>
        <b>Code :</b> {r['code']}<br>
        <b>Date :</b> {r['date']}</p>
        <a href='/valider-paiement/{r['id']}/{eid}'><button style='padding:12px; background:green; color:white; border:none; border-radius:8px; width:48%'>✅ VALIDER</button></a>
        <a href='/refuser-paiement/{r['id']}/{eid}'><button style='padding:12px; background:red; color:white; border:none; border-radius:8px; width:48%'>❌ REFUSER</button></a>
        <br><br><a href='tel:{r['tel_envoyeur']}'><button style='padding:12px; background:#1976d2; color:white; border:none; border-radius:8px; width:100%'>📞 APPELER RAPIDEMENT</button></a>
        </div>"""
    h += f"<a href='/dash/{eid}?role=pdg'>Retour</a></div>"
    return h

@app.route("/valider-paiement/<int:did>/<int:eid>")
def valider_paiement(did, eid):
    c = db(); c.execute("UPDATE demandes_paiement SET statut='valide' WHERE id=?", (did,)); c.commit(); c.close()
    return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Validé !</h2><p>L'école peut continuer.</p><a href='/demandes-paiement/{eid}'>Retour</a></div>"

@app.route("/refuser-paiement/<int:did>/<int:eid>")
def refuser_paiement(did, eid):
    c = db(); c.execute("UPDATE demandes_paiement SET statut='refuse' WHERE id=?", (did,)); c.commit(); c.close()
    return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>❌ Refusé</h2><a href='/demandes-paiement/{eid}'>Retour</a></div>"
@app.route("/abonnement/<int:eid>")
def abonnement(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); c.close()
    return f"<div style='text-align:center; padding:20px; font-family:Arial'><h1>KABA EDU</h1><h2>Tes 7 jours d'essai sont finis</h2><p>{e['nom'] if e else ''}</p><div style='border:2px solid green; padding:20px; border-radius:15px'><h3>PAR MOIS</h3><h2>300.000 GNF / mois</h2><a href='/payer/{eid}/300000'><button style='padding:15px; width:100%; background:green; color:white; border:none; border-radius:10px'>PAYER 1 MOIS</button></a></div><div style='border:2px solid orange; padding:20px; border-radius:15px; background:#fff8e1'><h3>ANNEE - 9 MOIS</h3><h2>2.500.000 GNF / an</h2><a href='/payer/{eid}/2500000'><button style='padding:15px; width:100%; background:#ef6c00; color:white; border:none; border-radius:10px'>PAYER ANNEE</button></a></div></div>"

@app.route("/payer/<int:eid>/<int:montant>", methods=["GET", "POST"])
def payer(eid, montant):
    from datetime import date
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if request.method == "POST":
        code = request.form.get("code") or ""; tel = request.form.get("tel") or ""
        c.execute("INSERT INTO demandes_paiement(ecole,nom_ecole,montant,code,tel_envoyeur,statut,date) VALUES(?,?,?,?,?,?,?)", (eid, e['nom'] if e else '', montant, code, tel, 'en_attente', str(date.today())))
        c.commit(); c.close()
        return "<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Demande envoyée !</h2><p>Le PDG va vérifier et valider.</p><a href='/'>Retour</a></div>"
    c.close()
    return f"<div style='text-align:center; padding:20px; font-family:Arial'><h2>Payer {montant} GNF</h2><div style='background:#fff3e0; padding:20px; border-radius:15px'><p>Envoie sur Orange Money :<br>Numéro : <b>623 96 27 90</b><br>Nom : <b>KAIRABA KABA</b><br>Montant : <b>{montant} GNF</b></p></div><form method=POST><input name=tel placeholder='Ton numéro qui a envoyé' required style='width:100%; padding:12px; margin:7px 0'><input name=code placeholder='Code Orange Money' required style='width:100%; padding:12px; margin:7px 0'><button style='padding:15px; width:100%; background:green; color:white; border:none; border-radius:10px'>J AI PAYÉ</button></form></div>"

@app.route("/demandes-paiement/<int:eid>")
def demandes_paiement(eid):
    c = db(); rows = c.execute("SELECT demandes_paiement.*, ecoles.tel as tel_ecole, ecoles.directeur as nom_directeur FROM demandes_paiement LEFT JOIN ecoles ON demandes_paiement.ecole = ecoles.id WHERE demandes_paiement.statut='en_attente' ORDER BY demandes_paiement.id DESC").fetchall(); c.close()
    h = "<div style='padding:15px; font-family:Arial; max-width:600px; margin:auto'><h2>Demandes de Paiement - TOI SEUL PDG</h2><p>Vérifie sur ton Orange Money 623 96 27 90 !</p>"
    if not rows: h += "<p>Aucune demande.</p>"
    for r in rows:
        h += f"<div style='border:2px solid orange; padding:15px; border-radius:12px; margin:10px 0'><p><b>Ecole :</b> {r['nom_ecole']}<br><b>Directeur :</b> {r['nom_directeur']}<br><b>📞 Numéro école :</b> {r['tel_ecole']}<br><b>📞 Numéro envoyeur :</b> {r['tel_envoyeur']}<br><b>Montant :</b> {r['montant']} GNF<br><b>Code :</b> {r['code']}</p><a href='/valider-paiement/{r['id']}/{eid}'><button style='padding:12px; background:green; color:white; border:none; border-radius:8px; width:48%'>✅ VALIDER</button></a> <a href='/refuser-paiement/{r['id']}/{eid}'><button style='padding:12px; background:red; color:white; border:none; border-radius:8px; width:48%'>❌ REFUSER</button></a><br><br><a href='tel:{r['tel_envoyeur']}'><button style='padding:12px; background:#1976d2; color:white; border:none; border-radius:8px; width:100%'>📞 APPELER RAPIDEMENT</button></a></div>"
    h += f"<a href='/dash/{eid}?role=pdg'>Retour</a></div>"; return h

@app.route("/valider-paiement/<int:did>/<int:eid>")
def valider_paiement(did, eid):
    c = db(); c.execute("UPDATE demandes_paiement SET statut='valide' WHERE id=?", (did,)); c.commit(); c.close()
    return f"<div style='text-align:center; padding:30px'><h2>✅ Validé !</h2><a href='/demandes-paiement/{eid}'>Retour</a></div>"

@app.route("/refuser-paiement/<int:did>/<int:eid>")
def refuser_paiement(did, eid):
    c = db(); c.execute("UPDATE demandes_paiement SET statut='refuse' WHERE id=?", (did,)); c.commit(); c.close()
    return f"<div style='text-align:center; padding:30px'><h2>❌ Refusé</h2><a href='/demandes-paiement/{eid}'>Retour</a></div>"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))