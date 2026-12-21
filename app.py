import os, random, base64
from flask import Flask, request, redirect, render_template_string
import sqlite3
from datetime import date
app = Flask(__name__)
app.secret_key = "mon-ecole-secret-123"
def db():
    c = sqlite3.connect("ecole.db"); c.row_factory = sqlite3.Row; return c
def init():
    c = db()
    c.execute("CREATE TABLE IF NOT EXISTS ecoles(id INTEGER PRIMARY KEY, nom TEXT, directeur TEXT, tel TEXT, ville TEXT, mdp TEXT, type_ecole TEXT DEFAULT 'Mixte', email TEXT DEFAULT '', logo TEXT DEFAULT '', ire TEXT DEFAULT '', dsee TEXT DEFAULT '')")
    c.execute("CREATE TABLE IF NOT EXISTS eleves(id INTEGER PRIMARY KEY, ecole INTEGER, nom TEXT, prenom TEXT, classe TEXT, parent TEXT, tel TEXT, total INTEGER, paye INTEGER, matricule TEXT DEFAULT '')")
    c.execute("CREATE TABLE IF NOT EXISTS profs(id INTEGER PRIMARY KEY, ecole INTEGER, nom TEXT, prenom TEXT, matiere TEXT, tel TEXT, classe TEXT, cycle TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY, ecole INTEGER, eleve INTEGER, matiere TEXT, note REAL, type_note TEXT DEFAULT 'cours')")
    c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, ecole INTEGER, nom TEXT, prenom TEXT, tel TEXT, role TEXT, identifiant TEXT, mdp TEXT, prof_classe TEXT DEFAULT '', prof_matiere TEXT DEFAULT '', prof_cycle TEXT DEFAULT '')")
    c.execute("CREATE TABLE IF NOT EXISTS paiements(id INTEGER PRIMARY KEY, ecole INTEGER, eleve INTEGER, montant INTEGER, date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS paiements_mois(id INTEGER PRIMARY KEY, ecole INTEGER, eleve INTEGER, mois TEXT, montant INTEGER, date TEXT)")
    c.execute("CREATE TABLE IF NOT EXISTS demandes_paiement(id INTEGER PRIMARY KEY, ecole INTEGER, nom_ecole TEXT, montant INTEGER, code TEXT, tel_envoyeur TEXT, statut TEXT, date TEXT)")
    for sql in ["ALTER TABLE eleves ADD COLUMN matricule TEXT DEFAULT ''", "ALTER TABLE ecoles ADD COLUMN type_ecole TEXT DEFAULT 'Mixte'", "ALTER TABLE ecoles ADD COLUMN email TEXT DEFAULT ''", "ALTER TABLE ecoles ADD COLUMN logo TEXT DEFAULT ''", "ALTER TABLE ecoles ADD COLUMN ire TEXT DEFAULT ''", "ALTER TABLE ecoles ADD COLUMN dsee TEXT DEFAULT ''", "ALTER TABLE notes ADD COLUMN type_note TEXT DEFAULT 'cours'", "ALTER TABLE users ADD COLUMN prof_classe TEXT DEFAULT ''", "ALTER TABLE users ADD COLUMN prof_matiere TEXT DEFAULT ''", "ALTER TABLE users ADD COLUMN prof_cycle TEXT DEFAULT ''", "ALTER TABLE profs ADD COLUMN prenom TEXT DEFAULT ''", "ALTER TABLE profs ADD COLUMN cycle TEXT DEFAULT ''", "ALTER TABLE profs ADD COLUMN tel TEXT DEFAULT ''"]:
        try: c.execute(sql)
        except: pass
    c.commit(); c.close()
init()
S = "<meta name='viewport' content='width=device-width, initial-scale=1'><style>body{font-family:Arial;padding:12px;background:#f5f5f5;font-size:18px;margin:0}h1{font-size:30px}h2{font-size:24px}h3{font-size:21px}p{font-size:18px;line-height:1.5}.b{background:#fff;padding:20px;border-radius:14px;max-width:600px;margin:auto}input,select,textarea{width:100%;padding:16px;margin:8px 0;border:1px solid #ccc;border-radius:10px;font-size:18px;box-sizing:border-box}button,.btn{display:block;width:100%;padding:18px;margin:10px 0;background:#1a73e8;color:#fff;border:none;border-radius:12px;text-align:center;text-decoration:none;font-size:19px;font-weight:bold}table{width:100%;border-collapse:collapse;font-size:17px}td,th{border:1px solid #ddd;padding:10px}h3.classe{background:#1a73e8;color:#fff;padding:14px;border-radius:10px;font-size:20px}.section{border-radius:15px;padding:16px;margin:12px 0}a{font-size:18px}</style>"
def num(v):
    try: return int(str(v or 0).replace(" ", ""))
    except: return 0
def gen_identifiant(nom):
    base = "".join([x for x in (nom or "USER").upper() if x.isalpha()])[:6] or "USER"
    return f"{base}-{random.randint(1000,9999)}"
def gen_matricule(c, eid, ecole_nom):
    annee = date.today().year
    base = "".join([x for x in (ecole_nom or "ECOLE").upper() if x.isalpha()])[:4] or "ECOLE"
    nb = c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] + 1
    return f"{base}-{annee}-{nb:03d}"
def safe(row, key, default=""):
    try:
        if key in row.keys(): return row[key] if row[key] is not None else default
        return default
    except: return default
def logo_data_url():
    f = request.files.get("logo_file")
    if f and f.filename:
        try:
            data = f.read()
            if len(data) > 500000: data = data[:500000]
            ext = "jpeg"
            if ".png" in f.filename.lower(): ext = "png"
            elif ".webp" in f.filename.lower(): ext = "webp"
            return f"data:image/{ext};base64," + base64.b64encode(data).decode()
        except: return ""
    return ""
def logo_html(ec, size=80):
    if ec and safe(ec,'logo',''):
        return f"<img src='{safe(ec,'logo','')}' style='width:{size}px;height:{size}px;object-fit:contain;border-radius:10px;'>"
    return ""
PRIMAIRE = ["Petite Section","Moyenne Section","Grande Section","1ere Annee","2eme Annee","3eme Annee","4eme Annee","5eme Annee","6eme Annee"]
COLLEGE_LYCEE = ["7eme","8eme","9eme","10eme","11eme","12eme","Terminale"]
CLASSES = PRIMAIRE + COLLEGE_LYCEE
MOIS_ANNEE = ["Octobre","Novembre","Decembre","Janvier","Fevrier","Mars","Avril","Mai","Juin"]
def classe_base(classe):
    if not classe: return ""
    for suffix in [" A1"," A2"," A3"," A4"," A5"," SL"," SS"," A"," B"," C"," D"]:
        if classe.endswith(suffix): return classe[:-len(suffix)]
    return classe
def classes_pour_ecole(e):
    t = safe(e, "type_ecole", "Mixte") or "Mixte"
    if t == "Primaire": return PRIMAIRE
    if t == "College-Lycee": return COLLEGE_LYCEE
    return CLASSES
def est_primaire(classe): return classe_base(classe) in PRIMAIRE
def sur_quoi(classe): return "10" if est_primaire(classe) else "20"
def coef_matiere(m):
    m2 = (m or "").lower()
    if m2 in ["maths","math","dictee","dictée"]: return 2
    return 1
def mention(moy):
    if moy >= 16: return "Excellent"
    if moy >= 14: return "Tres Bien"
    if moy >= 12: return "Bien"
    if moy >= 10: return "Assez Bien"
    if moy >= 8: return "Passable"
    return "Insuffisant"
def calcul_bulletin(c, eleve_id, classe):
    notes = c.execute("SELECT * FROM notes WHERE eleve=?", (eleve_id,)).fetchall()
    mats = {}
    for n in notes: mats.setdefault(n["matiere"], []).append(n)
    lignes = []; total_coef = 0; total_cours = 0; total_compo = 0; total_moy = 0
    for m, ns in mats.items():
        cours = [x["note"] for x in ns if (safe(x,"type_note","cours"))=="cours"]
        compo = [x["note"] for x in ns if (safe(x,"type_note",""))=="composition"]
        mc = round(sum(cours)/len(cours),2) if cours else 0
        mp = round(sum(compo)/len(compo),2) if compo else 0
        if cours and compo: moy = round((mc+mp)/2,2)
        elif cours: moy = mc
        else: moy = mp
        coef = coef_matiere(m)
        total_coef += coef; total_cours += mc; total_compo += mp; total_moy += moy*coef
        lignes.append((m, coef, mc, mp, moy))
    moy_gen = round(total_moy/total_coef,2) if total_coef else 0
    return lignes, total_coef, total_cours, total_compo, total_moy, moy_gen
def moyenne_eleve(c, eleve_id, classe):
    _,_,_,_,_,mg = calcul_bulletin(c, eleve_id, classe)
    return mg
def rang_eleve(c, ecole_id, eleve_id, classe):
    eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?", (ecole_id, classe)).fetchall()
    scores = []
    for el in eleves:
        _,_,_,_,_,mg = calcul_bulletin(c, el["id"], el["classe"])
        scores.append((el["id"], mg))
    scores.sort(key=lambda x: x[1], reverse=True)
    for i,(eid2,_) in enumerate(scores, start=1):
        if eid2 == eleve_id: return i, len(scores)
    return 0, len(scores)
@app.errorhandler(404)
def page_introuvable(e): return redirect("/")
@app.route("/")
def home():
    return "<meta name='viewport' content='width=device-width, initial-scale=1'><div style='text-align:center; padding:25px 15px; font-family:Arial; max-width:500px; margin:auto'><h1 style='color:#1a237e; font-size:38px'>🎓 KABA EDU</h1><p style='color:grey; font-size:18px'>L'ecole connectee</p><h2 style='font-size:26px'>Bienvenue sur <span style='color:#1976d2'>KABA EDU</span></h2><p style='font-size:19px; line-height:1.5'>Gerez vos eleves, vos enseignants et vos finances en toute simplicite.</p><br><a href='/inscrire-ecole'><button style='padding:20px 25px; background:#2e7d32; color:white; border:none; border-radius:14px; font-size:20px; font-weight:bold; margin:8px; width:100%'>Commencer Gratuitement</button></a><a href='/liste'><button style='padding:20px 25px; background:#1976d2; color:white; border:none; border-radius:14px; font-size:20px; font-weight:bold; margin:8px; width:100%'>Se Connecter</button></a><br><br><p style='color:grey; font-size:14px'>© 2026 KABA EDU</p></div>"
@app.route("/inscrire-ecole", methods=["GET","POST"])
def inscrire_ecole():
    if request.method == "POST":
        logo = logo_data_url()
        c = db(); cur = c.execute("INSERT INTO ecoles(nom,directeur,tel,ville,mdp,type_ecole,email,logo,ire,dsee) VALUES(?,?,?,?,?,?,?,?,?,?)", (request.form.get("nom") or "", request.form.get("directeur") or "", request.form.get("tel") or "", request.form.get("ville") or "", request.form.get("mdp") or "1234", request.form.get("type_ecole") or "Mixte", request.form.get("email") or "", logo, request.form.get("ire") or "", request.form.get("dsee") or "")); eid = cur.lastrowid; c.commit(); c.close(); return redirect("/connexion/" + str(eid))
    return render_template_string(S + "<div class=b><h2>Creer mon ecole</h2><form method=POST enctype='multipart/form-data'><input name=nom placeholder='Nom de ecole' required><input name=directeur placeholder='Nom directeur' required><input name=tel placeholder='Telephone' required><input name=ville placeholder='Ville'><input name=email placeholder='Adresse e-mail de ecole'><label><b>🖼️ Logo de ecole - Choisis une image dans ta galerie :</b></label><input type=file name=logo_file accept='image/*'><p style='color:grey; font-size:15px'>Clique sur Choisir un fichier, prends le logo dans ta galerie. Pas de lien, c est l image elle-meme.</p><input name=ire placeholder='IRE / DPE - Ex: BOKE'><input name=dsee placeholder='DSEE - Ex: KOLABOUI'><label><b>Type d'ecole :</b></label><select name=type_ecole><option value='Primaire'>🧒 Primaire seulement (Maternelle - 6eme Annee)</option><option value='College-Lycee'>🎓 College / Lycee seulement (7eme - Terminale)</option><option value='Mixte' selected>🏫 Mixte - Primaire + College / Lycee</option></select><input type=password name=mdp placeholder='Mot de passe (ex: 1234)' required><button>CREER MON ECOLE</button></form><a href=/>Retour</a></div>")
@app.route("/changer-logo/<int:eid>", methods=["GET","POST"])
def changer_logo(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/liste")
    if request.method == "POST":
        logo = logo_data_url()
        if logo: c.execute("UPDATE ecoles SET logo=? WHERE id=?", (logo, eid)); c.commit()
        c.close(); return redirect(f"/dash/{eid}?role=pdg")
    c.close()
    return render_template_string(S + f"<div class=b><h2>🖼️ Changer le logo - {e['nom']}</h2><p>Logo actuel :</p>{logo_html(e, 100)}<form method=POST enctype='multipart/form-data'><label><b>Choisis la nouvelle image du logo dans ta galerie :</b></label><input type=file name=logo_file accept='image/*' required><button>CHANGER LE LOGO</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/liste")
def liste():
    c = db(); rows = c.execute("SELECT * FROM ecoles").fetchall(); c.close()
    h = "<div class=b><h2>Mes Ecoles</h2>"
    for r in rows:
        h += f"<p>{logo_html(r, 60)} <b>{r['nom']}</b> - {safe(r,'type_ecole','')}</p><a class=btn href=/connexion/{r['id']}>ENTRER</a><a class=btn style='background:#e53935' href=/supprimer_ecole/{r['id']}>SUPPRIMER</a><hr>"
    h += "<a class=btn style='background:#2e7d32' href=/inscrire-ecole>CREER UNE NOUVELLE ECOLE</a><a href=/>Retour</a></div>"
    return render_template_string(S + h)
@app.route("/logout")
def logout(): return redirect("/")
@app.route("/connexion/<int:eid>", methods=["GET","POST"])
def connexion(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/liste")
    msg = ""
    if request.method == "POST":
        if (request.form.get("mdp") or "") == (e["mdp"] or "1234"): c.close(); return redirect(f"/choisir-role/{eid}")
        else: msg = "<p style='color:red'>Mot de passe faux !</p>"
    lh = logo_html(e, 90)
    c.close(); return render_template_string(S + f"<div class=b><h2>{lh}<br>{e['nom']}</h2>{msg}<form method=POST><input type=password name=mdp placeholder='Mot de passe' required><button>ENTRER</button></form><a href=/oublie-mdp-ecole/{eid}>Mot de passe oublie ?</a><br><br><a href=/liste>Retour</a></div>")
@app.route("/oublie-mdp-ecole/<int:eid>", methods=["GET","POST"])
def oublie_mdp_ecole(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/liste")
    msg = ""
    if request.method == "POST":
        code = request.form.get("code") or ""; p1 = request.form.get("mdp1") or ""; p2 = request.form.get("mdp2") or ""
        if code != "PDG271108": msg = "<p style='color:red'>Code Fondateur faux ! Appelle le Fondateur KABA EDU au 623 96 27 90.</p>"
        elif len(p1) < 4: msg = "<p style='color:red'>Trop court.</p>"
        elif p1 != p2: msg = "<p style='color:red'>Pas les memes !</p>"
        else: c.execute("UPDATE ecoles SET mdp=? WHERE id=?", (p1, eid)); c.commit(); c.close(); return redirect(f"/connexion/{eid}")
    c.close(); return render_template_string(S + f"<div class=b><h2>Mot de passe oublie - {e['nom']}</h2><p>Si tu as oublie le mot de passe de ton ecole, appelle le Fondateur, il va te donner le Code Fondateur pour reinitialiser.</p><p>E-mail de l'ecole : <b>{safe(e,'email','')}</b></p>{msg}<form method=POST><input name=code placeholder='Code Fondateur' required><input type=password name=mdp1 placeholder='Nouveau mot de passe' required><input type=password name=mdp2 placeholder='Confirmer' required><button>REINITIALISER</button></form><a href=/connexion/{eid}>Retour</a></div>")
@app.route("/parametres/<int:eid>/<role>", methods=["GET","POST"])
def parametres(eid, role):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/")
    msg = ""
    if request.method == "POST":
        ancien = request.form.get("ancien") or ""; p1 = request.form.get("mdp1") or ""; p2 = request.form.get("mdp2") or ""
        identifiant = (request.form.get("identifiant") or "").strip().upper()
        if role == "pdg":
            if ancien != (e["mdp"] or "1234"): msg = "<p style='color:red'>Ancien mot de passe faux !</p>"
            elif len(p1) < 4: msg = "<p style='color:red'>Trop court.</p>"
            elif p1 != p2: msg = "<p style='color:red'>Pas les memes !</p>"
            else: c.execute("UPDATE ecoles SET mdp=? WHERE id=?", (p1, eid)); c.commit(); c.close(); return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Mot de passe change !</h2><a href='/dash/{eid}?role=pdg'>Retour</a></div>"
        else:
            u = c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?", (eid, role, identifiant)).fetchone()
            if not u: msg = "<p style='color:red'>Identifiant introuvable !</p>"
            elif ancien != (u["mdp"] or ""): msg = "<p style='color:red'>Ancien mot de passe faux !</p>"
            elif len(p1) < 4: msg = "<p style='color:red'>Trop court.</p>"
            elif p1 != p2: msg = "<p style='color:red'>Pas les memes !</p>"
            else: c.execute("UPDATE users SET mdp=? WHERE id=?", (p1, u["id"])); c.commit(); c.close(); return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Mot de passe change !</h2><p>Reconnecte-toi avec ton nouveau mot de passe.</p><a href='/dash/{eid}?role={role}'>Retour</a></div>"
    c.close()
    titre = {"directeur":"DIRECTEUR","comptable":"COMPTABLE","pdg":"PDG / FONDATEUR"}.get(role, role.upper())
    identifiant_input = "" if role=="pdg" else "<input name=identifiant placeholder='Ton identifiant' required>"
    return render_template_string(S + f"<div class=b><h2>⚙️ Parametres - {titre}</h2><p>Change ton mot de passe toi-meme, si quelqu'un d'autre le connait.</p>{msg}<form method=POST>{identifiant_input}<input type=password name=ancien placeholder='Ancien mot de passe' required><input type=password name=mdp1 placeholder='Nouveau mot de passe' required><input type=password name=mdp2 placeholder='Confirmer nouveau' required><button>CHANGER MON MOT DE PASSE</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/choisir-role/<int:eid>")
def choisir_role(eid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); c.close()
    if not e: return redirect("/liste")
    lh = logo_html(e, 80)
    return f"<meta name='viewport' content='width=device-width, initial-scale=1'><div style='text-align:center; padding:20px; font-family:Arial; max-width:500px; margin:auto'><h1 style='color:#1a237e; font-size:34px'>🎓 KABA EDU</h1>{lh}<h2>{e['nom']}</h2><p style='font-size:19px'>Qui es-tu ?</p><br><a href='/login-role/{eid}/directeur'><button style='padding:20px; width:100%; background:#1976d2; color:white; border:none; border-radius:14px; font-size:20px; font-weight:bold; margin:10px 0'>👨‍🏫 DIRECTEUR</button></a><a href='/login-role/{eid}/comptable'><button style='padding:20px; width:100%; background:#2e7d32; color:white; border:none; border-radius:14px; font-size:20px; font-weight:bold; margin:10px 0'>🧮 COMPTABLE</button></a><a href='/login-role/{eid}/prof'><button style='padding:20px; width:100%; background:#7b1fa2; color:white; border:none; border-radius:14px; font-size:20px; font-weight:bold; margin:10px 0'>📚 PROFESSEUR</button></a><a href='/login-role/{eid}/pdg'><button style='padding:20px; width:100%; background:#ef6c00; color:white; border:none; border-radius:14px; font-size:20px; font-weight:bold; margin:10px 0'>💼 PDG / FONDATEUR</button></a><br><a href='/liste'>Retour</a></div>"
@app.route("/login-role/<int:eid>/<role>", methods=["GET","POST"])
def login_role(eid, role):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if not e: c.close(); return redirect("/liste")
    msg = ""
    if request.method == "POST":
        identifiant = (request.form.get("identifiant") or "").strip().upper(); mdp = request.form.get("mdp") or ""
        if role == "pdg":
            if mdp == (e["mdp"] or "1234"): c.close(); return redirect(f"/dash/{eid}?role=pdg")
            else: msg = "<p style='color:red'>Mot de passe PDG faux !</p>"
        else:
            u = c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?", (eid, role, identifiant)).fetchone()
            if not u: msg = f"<p style='color:red'>Pas encore de {role} cree. Demande au PDG de creer un {role} d'abord.</p>"
            elif not u["mdp"]: c.close(); return redirect(f"/creer-mdp/{u['id']}")
            elif u["mdp"] == mdp:
                if role == "prof": c.close(); return redirect(f"/dash-prof/{eid}/{u['id']}")
                c.close(); return redirect(f"/dash/{eid}?role={role}")
            else: msg = "<p style='color:red'>Mot de passe faux !</p>"
    c.close()
    titre = {"directeur":"DIRECTEUR","comptable":"COMPTABLE","prof":"PROFESSEUR","pdg":"PDG / FONDATEUR"}.get(role, role.upper())
    h = f"<div class=b><h2>{titre}</h2>{msg}<p>{e['nom']}</p><form method=POST>"
    if role != "pdg": h += "<input name=identifiant placeholder='Ton identifiant' required>"
    h += f"<input type=password name=mdp placeholder='Mot de passe' required><button>ENTRER</button></form><a href=/choisir-role/{eid}>Retour</a></div>"
    return render_template_string(S + h)
@app.route("/inscrire-directeur/<int:eid>", methods=["GET","POST"])
def inscrire_directeur(eid): return inscrire_user(eid, "directeur")
@app.route("/inscrire-comptable/<int:eid>", methods=["GET","POST"])
def inscrire_comptable(eid): return inscrire_user(eid, "comptable")
def inscrire_user(eid, role):
    if request.method == "POST":
        nom = request.form.get("nom") or ""; prenom = request.form.get("prenom") or ""; tel = request.form.get("tel") or ""; identifiant = gen_identifiant(nom)
        c = db(); cur = c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp) VALUES(?,?,?,?,?,?,?)", (eid, nom, prenom, tel, role, identifiant, "")); uid = cur.lastrowid; c.commit(); c.close(); return redirect(f"/identifiant-cree/{uid}")
    titre = "Inscrire un Directeur" if role=="directeur" else "Inscrire un Comptable"
    return render_template_string(S + f"<div class=b><h2>{titre}</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><input name=tel placeholder='Telephone' required><button>CREER IDENTIFIANT</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/inscrire-prof/<int:eid>", methods=["GET","POST"])
def inscrire_prof(eid):
    c0 = db(); e = c0.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); c0.close()
    classes = classes_pour_ecole(e)
    opts = "".join([f"<option>{x}</option>" for x in classes])
    if request.method == "POST":
        nom = request.form.get("nom") or ""; prenom = request.form.get("prenom") or ""; tel = request.form.get("tel") or ""
        cycle = request.form.get("cycle") or "College"; classe = (request.form.get("classe") or "") + (request.form.get("salle") or ""); matiere = request.form.get("matiere") or ""
        if cycle in ["Maternelle","Primaire"]: matiere = "Toutes matieres"
        identifiant = gen_identifiant(nom)
        c = db(); cur = c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp,prof_classe,prof_matiere,prof_cycle) VALUES(?,?,?,?,?,?,?,?,?,?)", (eid, nom, prenom, tel, "prof", identifiant, "", classe, matiere, cycle))
        uid = cur.lastrowid
        try: c.execute("INSERT INTO profs(ecole,nom,prenom,matiere,tel,classe,cycle) VALUES(?,?,?,?,?,?,?)", (eid, nom, prenom, matiere, tel, classe, cycle))
        except: c.execute("INSERT INTO profs(ecole,nom,matiere,classe) VALUES(?,?,?,?)", (eid, nom, matiere, classe))
        c.commit(); c.close(); return redirect(f"/identifiant-cree/{uid}")
    return render_template_string(S + f"<div class=b><h2>Inscrire un Professeur</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><input name=tel placeholder='Telephone' required><label><b>Cycle :</b></label><select name=cycle><option>Maternelle</option><option>Primaire</option><option>College</option><option>Lycee</option></select><label><b>Classe :</b></label><select name=classe>{opts}</select><label><b>Salle / Serie :</b></label><select name=salle><option value=''>Pas de salle - Une seule classe (pour les petites ecoles)</option><option value=' A1'>Salle A1 (Maternelle, Primaire, College 7eme-10eme)</option><option value=' A2'>Salle A2</option><option value=' A3'>Salle A3</option><option value=' A4'>Salle A4</option><option value=' A5'>Salle A5</option><option value=' SL'>Serie SL - Serie Litteraire (11eme, 12eme, Terminale)</option><option value=' SS'>Serie SS - Serie Scientifique (11eme, 12eme, Terminale)</option></select><label><b>Matiere (College/Lycee) :</b></label><select name=matiere><option>Toutes matieres</option><option>Francais</option><option>Maths</option><option>Anglais</option><option>Histoire-Geo</option><option>Physique</option><option>Chimie</option><option>Biologie</option><option>Economie</option><option>Philosophie</option></select><p style='color:grey; font-size:15px'>Primaire / Maternelle : Matiere = Toutes matieres. College / Lycee : 1 matiere. Anglais seulement pour College / Lycee.</p><button>CREER IDENTIFIANT PROF</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/identifiant-cree/<int:uid>")
def identifiant_cree(uid):
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone(); c.close()
    if not u: return redirect("/")
    extra = ""
    if u["role"] == "prof": extra = f"<p><b>Classe :</b> {safe(u,'prof_classe','')} - <b>Matiere :</b> {safe(u,'prof_matiere','')}</p>"
    return render_template_string(S + f"<div class=b><h2>✅ {u['role'].upper()} cree !</h2><p><b>Nom :</b> {u['nom']} {u['prenom']}</p>{extra}<div style='background:#e3f2fd; padding:15px; border-radius:10px; text-align:center'><p>Son identifiant :</p><h1 style='color:#1976d2'>{u['identifiant']}</h1></div><a class=btn href=/creer-mdp/{u['id']}>CREER MOT DE PASSE</a><a href=/dash/{u['ecole']}?role=pdg>Retour</a></div>")
@app.route("/creer-mdp/<int:uid>", methods=["GET","POST"])
def creer_mdp(uid):
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u: c.close(); return redirect("/")
    msg = ""
    if request.method == "POST":
        p1 = request.form.get("mdp1") or ""; p2 = request.form.get("mdp2") or ""
        if len(p1) < 4: msg = "<p style='color:red'>Trop court.</p>"
        elif p1 != p2: msg = "<p style='color:red'>Pas les memes !</p>"
        else: c.execute("UPDATE users SET mdp=? WHERE id=?", (p1, uid)); c.commit(); c.close(); return redirect(f"/login-role/{u['ecole']}/{u['role']}")
    c.close(); return render_template_string(S + f"<div class=b><h2>Bonjour {u['prenom']} !</h2><p>Identifiant : <b>{u['identifiant']}</b></p>{msg}<form method=POST><input type=password name=mdp1 placeholder='Creer mot de passe' required><input type=password name=mdp2 placeholder='Confirmer' required><button>TERMINER</button></form></div>")
@app.route("/utilisateurs/<int:eid>")
def utilisateurs(eid):
    c = db(); rows = c.execute("SELECT * FROM users WHERE ecole=?", (eid,)).fetchall(); c.close()
    h = "<div class=b><h2>👥 Utilisateurs - Reinitialiser</h2><p>Si quelqu'un oublie son mot de passe, clique sur Reinitialiser, mets 1234, dis-lui de se reconnecter avec 1234.</p>"
    for u in rows:
        h += f"<div style='border:1px solid #ccc; padding:12px; border-radius:10px; margin:8px 0'><p><b>{u['nom']} {u['prenom']}</b> - {u['role']} - Identifiant : <b>{u['identifiant']}</b></p><a href='/reset-mdp/{u['id']}'><button style='background:#e53935'>🔑 REINITIALISER MOT DE PASSE</button></a></div>"
    if not rows: h += "<p>Pas encore d'utilisateur. Cree Directeur, Comptable ou Prof d'abord.</p>"
    h += f"<a href=/dash/{eid}?role=pdg>Retour</a></div>"
    return render_template_string(S + h)
@app.route("/reset-mdp/<int:uid>", methods=["GET","POST"])
def reset_mdp(uid):
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u: c.close(); return redirect("/")
    msg = ""
    if request.method == "POST":
        p1 = request.form.get("mdp1") or ""; p2 = request.form.get("mdp2") or ""
        if len(p1) < 4: msg = "<p style='color:red'>Trop court, mets au moins 4 chiffres.</p>"
        elif p1 != p2: msg = "<p style='color:red'>Pas les memes !</p>"
        else:
            c.execute("UPDATE users SET mdp=? WHERE id=?", (p1, uid)); c.commit(); c.close()
            return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Mot de passe change !</h2><p>Dis a {u['prenom']} de se connecter avec le nouveau mot de passe.</p><a href='/utilisateurs/{u['ecole']}'>Retour</a></div>"
    c.close()
    return render_template_string(S + f"<div class=b><h2>🔑 Reinitialiser - {u['prenom']} {u['nom']}</h2><p>Identifiant : <b>{u['identifiant']}</b> - Role : {u['role']}</p>{msg}<form method=POST><input type=password name=mdp1 placeholder='Nouveau mot de passe (ex: 1234)' required><input type=password name=mdp2 placeholder='Confirmer' required><button>CHANGER LE MOT DE PASSE</button></form><a href=/utilisateurs/{u['ecole']}>Retour</a></div>")
@app.route("/changer-mon-mdp-prof/<int:eid>/<int:uid>", methods=["GET","POST"])
def changer_mon_mdp_prof(eid, uid):
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u: c.close(); return redirect("/")
    msg = ""
    if request.method == "POST":
        ancien = request.form.get("ancien") or ""; p1 = request.form.get("mdp1") or ""; p2 = request.form.get("mdp2") or ""
        if ancien != (u["mdp"] or ""): msg = "<p style='color:red'>Ancien mot de passe faux !</p>"
        elif len(p1) < 4: msg = "<p style='color:red'>Trop court.</p>"
        elif p1 != p2: msg = "<p style='color:red'>Pas les memes !</p>"
        else: c.execute("UPDATE users SET mdp=? WHERE id=?", (p1, uid)); c.commit(); c.close(); return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Mot de passe change !</h2><a href='/dash-prof/{eid}/{uid}'>Retour</a></div>"
    c.close()
    return render_template_string(S + f"<div class=b><h2>⚙️ Parametres - Professeur</h2><p>Change ton mot de passe toi-meme.</p>{msg}<form method=POST><input type=password name=ancien placeholder='Ancien mot de passe' required><input type=password name=mdp1 placeholder='Nouveau mot de passe' required><input type=password name=mdp2 placeholder='Confirmer nouveau' required><button>CHANGER MON MOT DE PASSE</button></form><a href=/dash-prof/{eid}/{uid}>Retour</a></div>")
@app.route("/dash-prof/<int:eid>/<int:uid>")
def dash_prof(eid, uid):
    c = db(); e = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone()
    if not u or not e: c.close(); return redirect("/")
    classes = []
    if safe(u,"prof_classe",""): classes.append(safe(u,"prof_classe",""))
    for p in c.execute("SELECT * FROM profs WHERE ecole=? AND nom=?", (eid, u["nom"])).fetchall():
        if safe(p,"classe","") and safe(p,"classe","") not in classes: classes.append(safe(p,"classe",""))
    c.close()
    h = f"<meta name='viewport' content='width=device-width, initial-scale=1'><div style='text-align:center; padding:15px; font-family:Arial; max-width:500px; margin:auto'><h1 style='font-size:32px'>🎓 KABA EDU</h1><h2 style='font-size:24px'>Bonjour Prof {u['prenom']} {u['nom']}</h2><p style='font-size:19px'>Matiere : <b>{safe(u,'prof_matiere','')}</b> - Cycle : {safe(u,'prof_cycle','')}</p><p style='font-size:19px'><b>Tes classes :</b> Tape sur ta classe pour mettre les notes</p>"
    for cl in classes:
        h += f"<a href='/prof-classe/{eid}/{uid}?classe={cl}'><button style='padding:20px; width:100%; background:#7b1fa2; color:white; border:none; border-radius:14px; font-size:20px; font-weight:bold; margin:10px 0'>📚 {cl}</button></a>"
    h += f"<a href='/changer-mon-mdp-prof/{eid}/{uid}'><button style='padding:18px; width:100%; background:#333; color:white; border:none; border-radius:12px; font-size:19px; margin:10px 0'>⚙️ Parametres - Changer mon mot de passe</button></a><br><a href='/choisir-role/{eid}'><button style='padding:18px; width:90%; background:#666; color:white; border-radius:12px; font-size:19px'>Changer de Role</button></a></div>"
    return h
@app.route("/prof-classe/<int:eid>/<int:uid>")
def prof_classe(eid, uid):
    classe = request.args.get("classe", "")
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone(); eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?", (eid, classe)).fetchall(); c.close()
    h = f"<div class=b><h2>📚 {classe} - {safe(u,'prof_matiere','')}</h2><p>Prof : {u['prenom']} {u['nom']}</p><p>Tape sur un eleve pour mettre sa note :</p>"
    for el in eleves:
        h += f"<p><b>{el['nom']} {el['prenom']}</b> - Matricule : {safe(el,'matricule','-')} - <a href='/prof-note/{eid}/{uid}/{el['id']}'>Mettre Note</a></p>"
    if not eleves: h += "<p>Pas encore d'eleve dans cette classe.</p>"
    h += f"<a href=/dash-prof/{eid}/{uid}>Retour</a></div>"; return render_template_string(S + h)
@app.route("/prof-note/<int:eid>/<int:uid>/<int:eleve_id>", methods=["GET","POST"])
def prof_note(eid, uid, eleve_id):
    c = db(); u = c.execute("SELECT * FROM users WHERE id=?", (uid,)).fetchone(); el = c.execute("SELECT * FROM eleves WHERE id=?", (eleve_id,)).fetchone()
    if not u or not el: c.close(); return redirect("/")
    if request.method == "POST":
        type_note = request.form.get("type_note") or "cours"
        matiere = safe(u,"prof_matiere","") if safe(u,"prof_matiere","") and safe(u,"prof_matiere","") != "Toutes matieres" else (request.form.get("matiere") or "Francais")
        c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)", (eid, eleve_id, matiere, num(request.form.get("note")), type_note)); c.commit(); c.close()
        return redirect(f"/prof-classe/{eid}/{uid}?classe={el['classe']}")
    c.close()
    is_prim = est_primaire(el["classe"])
    sur = sur_quoi(el["classe"])
    if is_prim:
        form_matiere = "<label><b>Matiere Primaire (Pas d'Anglais) :</b></label><select name=matiere><option>Francais</option><option>Maths</option><option>Sciences</option><option>Histoire-Geo</option><option>Education Civique</option><option>Dessin</option><option>Chant</option><option>EPS</option><option>Langage</option><option>Graphisme</option><option>Eveil</option><option>Motricite</option></select><input type=hidden name=type_note value='cours'>"
    else:
        form_matiere = f"<p>Matiere : <b>{safe(u,'prof_matiere','')}</b></p><label><b>Type de note :</b></label><select name=type_note><option value='cours'>Note de Cours</option><option value='composition'>Composition</option></select>"
    return render_template_string(S + f"<div class=b><h2>Mettre Note - {el['nom']} {el['prenom']}</h2><p>Classe : {el['classe']} - Matricule : {safe(el,'matricule','-')} - Note sur {sur}</p><form method=POST>{form_matiere}<input name=note placeholder='Note sur {sur}' required><button>ENREGISTRER NOTE</button></form><a href=/prof-classe/{eid}/{uid}?classe={el['classe']}>Retour</a></div>")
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
    type_ecole = safe(e,"type_ecole","Mixte")
    lh = logo_html(e, 90)
    top_btns = ""
    if role in ["pdg","comptable"]: top_btns += f"<a href='/eleve/{eid}?role={role}'><button style='padding:18px; width:100%; background:#2e7d32; color:white; border:none; border-radius:14px; font-size:19px; font-weight:bold; margin:8px 0'>+ INSCRIRE UN ELEVE</button></a>"
    if role in ["pdg","directeur"]: top_btns += f"<a href='/profs/{eid}?role={role}'><button style='padding:18px; width:100%; background:#1976d2; color:white; border:none; border-radius:14px; font-size:19px; font-weight:bold; margin:8px 0'>+ INSCRIRE UN PROF</button></a>"
    dir_html = f"<div class='section' style='background:#e3f2fd'><h3>1 - DIRECTEUR</h3><p>Type : {type_ecole}</p><a href='/eleves/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Voir Eleves par Classe</button></a><a href='/profs/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Voir Profs par Classe</button></a><a href='/resultats/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Resultats</button></a><a href='/classement/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:#7b1fa2; color:white'>🏆 Classement 1er, 2eme...</button></a><a href='/bulletins/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Bulletins par Classe</button></a></div>" if role in ["pdg","directeur"] else ""
    compt_html = f"<div class='section' style='background:#e8f5e9'><h3>2 - COMPTABLE</h3><a href='/paiements/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:#2e7d32; color:white'>Gerer Paiements - Par Classe / Par Mois Oct-Juin</button></a><a href='/recus/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Recus par Classe</button></a><a href='/retards/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Retards ({retards})</button></a><a href='/eleve/{eid}?role={role}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>+ Inscrire un eleve</button></a></div>" if role in ["pdg","comptable"] else ""
    pdg_html = f"<div class='section' style='background:#fff3e0'><h3>3 - PDG / FONDATEUR</h3><a href='/changer-logo/{eid}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:#009688; color:white'>🖼️ Changer le Logo de l'ecole - Image</button></a><a href='/inscrire-directeur/{eid}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:#ef6c00; color:white'>+ Inscrire un Directeur</button></a><a href='/inscrire-comptable/{eid}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:#ef6c00; color:white'>+ Inscrire un Comptable</button></a><a href='/inscrire-prof/{eid}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:#7b1fa2; color:white'>+ Inscrire un Professeur</button></a><a href='/utilisateurs/{eid}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:#333; color:white'>👥 Utilisateurs - Reinitialiser Mot de Passe</button></a><a href='/demandes-paiement/{eid}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px; background:red; color:white'>💰 Demandes de Paiement - VALIDER</button></a><a href='/abonnement/{eid}'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Voir Abonnement</button></a><a href='/statistiques/{eid}?role=pdg'><button style='width:100%; padding:16px; margin:8px 0; font-size:18px'>Statistiques</button></a></div>" if role == "pdg" else ""
    parametres_btn = f"<a href='/parametres/{eid}/{role}'><button style='background:#333'>⚙️ Parametres - Changer mon mot de passe</button></a>"
    return f"<meta name='viewport' content='width=device-width, initial-scale=1'><div style='text-align:center; padding:15px; font-family:Arial; max-width:500px; margin:auto'><h1 style='color:#1a237e; font-size:32px'>🎓 KABA EDU</h1>{lh}<h2 style='font-size:24px'>{e['nom']}</h2><p style='font-size:19px'>Bienvenue - Role : {role.upper()} - {type_ecole}</p><div style='display:flex; gap:10px'><div style='background:#e3f2fd; padding:15px; border-radius:15px; flex:1'><h2>{nb_e}</h2><p>Eleves</p></div><div style='background:#fff3e0; padding:15px; border-radius:15px; flex:1'><h2>{nb_p}</h2><p>Profs</p></div><div style='background:#e8f5e9; padding:15px; border-radius:15px; flex:1'><h2>{total} GNF</h2><p>Recettes</p></div></div><br>{top_btns}{dir_html}{compt_html}{pdg_html}{parametres_btn}<a href='/choisir-role/{eid}'><button style='background:#666'>Changer de Role</button></a><a href='/logout'><button style='background:red'>Deconnexion</button></a></div>"
@app.route("/eleves/<int:eid>")
def eleves_liste(eid):
    role = request.args.get("role", "pdg"); classe_filtre = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if classe_filtre: rows = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?", (eid, classe_filtre + "%")).fetchall()
    else: rows = c.execute("SELECT * FROM eleves WHERE ecole=?", (eid,)).fetchall()
    c.close()
    groupes = {}
    for r in rows: groupes.setdefault(r["classe"] or "Sans classe", []).append(r)
    classes = classes_pour_ecole(ec)
    h = f"<div class=b><div style='text-align:center'>{logo_html(ec, 80)}<h2>Eleves par Classe - {ec['nom'] if ec else ''}</h2></div><p>Choisis une classe :</p><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes les classes</option>"
    for cl in classes:
        sel = "selected" if cl == classe_filtre else ""; h += f"<option {sel}>{cl}</option>"
    h += f"</select><input type=hidden name=role value={role}></form>"
    if classe_filtre: h += f"<a href='/imprimer-liste/{eid}?role={role}&classe={classe_filtre}'><button style='background:#1976d2'>⬇️ TELECHARGER LA LISTE DE {classe_filtre} EN UN COUP</button></a>"
    for titre_section, liste_classes in [("🧒 MATERNELLE + PRIMAIRE", PRIMAIRE), ("🎓 COLLEGE / LYCEE", COLLEGE_LYCEE)]:
        if ec and safe(ec,"type_ecole","Mixte") == "Primaire" and titre_section.startswith("🎓"): continue
        if ec and safe(ec,"type_ecole","Mixte") == "College-Lycee" and titre_section.startswith("🧒"): continue
        sec = [k for k in sorted(groupes.keys()) if classe_base(k) in liste_classes]
        if sec:
            h += f"<h2>{titre_section}</h2>"
            for cl in sec:
                h += f"<h3 class=classe>📚 {cl} - {len(groupes[cl])} eleves</h3>"
                for r in groupes[cl]: h += f"<p><b>{r['nom']} {r['prenom']}</b> - Matricule : <b>{safe(r,'matricule','-')}</b> - Paye: {r['paye']} / {r['total']} - <a href=/bulletin/{r['id']}>Bulletin</a></p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"; return render_template_string(S + h)
@app.route("/classement/<int:eid>")
def classement(eid):
    role = request.args.get("role", "pdg"); classe = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?", (eid, classe + "%")).fetchall() if classe else []
    resultats = []
    for el in eleves:
        moy = moyenne_eleve(c, el["id"], el["classe"])
        resultats.append((el, moy))
    resultats.sort(key=lambda x: x[1], reverse=True)
    c.close()
    classes = classes_pour_ecole(ec)
    h = f"<div class=b><div style='text-align:center'>{logo_html(ec, 90)}<h2>🏆 Classement par Classe</h2><h3>{ec['nom'] if ec else ''}</h3><p>IRE : {safe(ec,'ire','-')} / DSEE : {safe(ec,'dsee','-')} / TEL : {ec['tel'] if ec else ''}</p></div><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>-- Choisir une classe --</option>"
    for cl in classes:
        sel = "selected" if cl == classe else ""; h += f"<option {sel}>{cl}</option>"
    h += f"</select><input type=hidden name=role value={role}></form>"
    if classe:
        sur = sur_quoi(classe)
        h += f"<h3 class=classe>📚 {classe}</h3>"
        if not resultats: h += "<p>Pas encore de notes pour cette classe.</p>"
        for i, (el, moy) in enumerate(resultats, start=1):
            medaille = "🥇" if i==1 else "🥈" if i==2 else "🥉" if i==3 else f"{i}eme"
            h += f"<p><b>{medaille} - {el['nom']} {el['prenom']}</b> - Matricule : {safe(el,'matricule','-')} - {moy} / {sur}</p>"
        h += "<button onclick='window.print()' style='background:#2e7d32'>⬇️ TELECHARGER LA FEUILLE DES RESULTATS AVEC LOGO</button><p style='color:grey; font-size:14px'>Quand tu cliques, choisis 'Enregistrer en PDF' - ca se telecharge dans ton telephone.</p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"; return render_template_string(S + h)
@app.route("/paiements/<int:eid>", methods=["GET","POST"])
def paiements(eid):
    role = request.args.get("role", "pdg"); today = str(date.today()); mois_annee = today[:7]; c = db()
    classe_filtre = request.args.get("classe", "")
    if request.method == "POST":
        eleve_id = num(request.form.get("eleve")); montant = num(request.form.get("montant")); mois_choisi = request.form.get("mois") or "Octobre"
        if eleve_id and montant:
            c.execute("UPDATE eleves SET paye = paye + ? WHERE id=? AND ecole=?", (montant, eleve_id, eid)); c.execute("INSERT INTO paiements(ecole,eleve,montant,date) VALUES(?,?,?,?)", (eid, eleve_id, montant, today)); c.execute("INSERT INTO paiements_mois(ecole,eleve,mois,montant,date) VALUES(?,?,?,?,?)", (eid, eleve_id, mois_choisi, montant, today)); c.commit()
    if classe_filtre: rows = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?", (eid, classe_filtre + "%")).fetchall()
    else: rows = c.execute("SELECT * FROM eleves WHERE ecole=?", (eid,)).fetchall()
    total_paye = c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] or 0
    total_du = c.execute("SELECT SUM(total) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] or 0
    recette_jour = c.execute("SELECT SUM(montant) FROM paiements WHERE ecole=? AND date=?", (eid, today)).fetchone()[0] or 0
    recette_mois = c.execute("SELECT SUM(montant) FROM paiements WHERE ecole=? AND date LIKE ?", (eid, mois_annee + "%")).fetchone()[0] or 0
    ec0 = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    classes_dispo = classes_pour_ecole(ec0)
    opts_mois = "".join([f"<option>{m}</option>" for m in MOIS_ANNEE])
    opt = "".join([f"<option value={r['id']}>{r['nom']} {r['prenom']} - {safe(r,'matricule','')} - {r['classe']}</option>" for r in rows])
    h_classes = f"<div class=b><div style='text-align:center'>{logo_html(ec0, 80)}<h2>💰 Gerer Paiements - Choisis d'abord une Classe</h2><h3>{ec0['nom'] if ec0 else ''}</h3></div><p>Annee scolaire : <b>Octobre a Juin</b></p><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>-- Toutes les classes --</option>"
    for cl in classes_dispo:
        sel = "selected" if cl == classe_filtre else ""; h_classes += f"<option {sel}>{cl}</option>"
    h_classes += f"</select><input type=hidden name=role value={role}></form>"
    if classe_filtre: h_classes += f"<h3 class=classe>📚 {classe_filtre} - {len(rows)} eleves</h3>"
    else: h_classes += "<p>Choisis une classe en haut, par exemple <b>Petite Section</b> si c'est Maternelle, ou <b>1ere Annee</b> si c'est Primaire.</p>"
    h = h_classes + f"<div class=b><h2>Argent de mon ecole - Paiement par Mois</h2><div style='background:#e8f5e9; padding:12px; border-radius:10px'><p><b>💰 Recette du jour ({today}) : {recette_jour} GNF</b><br><b>📅 Recette du mois : {recette_mois} GNF</b><br><b>Total paye : {total_paye} GNF</b><br><b>Total du : {total_du} GNF</b></p></div><form method=POST><select name=eleve>{opt}</select><label><b>Quel mois il a paye ?</b></label><select name=mois>{opts_mois}</select><input name=montant placeholder='Montant paye pour ce mois' required><button>ENREGISTRER PAIEMENT DU MOIS</button></form>"
    groupes = {}
    for r in rows: groupes.setdefault(r["classe"] or "Sans classe", []).append(r)
    for cl in sorted(groupes.keys()):
        h += f"<h3 class=classe>{cl}</h3>"
        for r in groupes[cl]:
            lignes_mois = ""
            for m in MOIS_ANNEE:
                somme = c.execute("SELECT SUM(montant) FROM paiements_mois WHERE eleve=? AND mois=?", (r['id'], m)).fetchone()[0] or 0
                couleur = "green" if somme > 0 else "red"
                lignes_mois += f"<span style='color:{couleur}'>{m[:3]}:{somme} | </span>"
            h += f"<div style='border:1px solid #ccc; padding:10px; margin:8px 0; border-radius:10px'><p><b>{r['nom']} {r['prenom']}</b> - Matricule : {safe(r,'matricule','-')} - Paye {r['paye']} / {r['total']}</p><p style='font-size:15px'>{lignes_mois}</p></div>"
    c.close()
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"; return render_template_string(S + h)
@app.route("/eleve/<int:eid>", methods=["GET","POST"])
def eleve(eid):
    role = request.args.get("role", "pdg")
    c0 = db(); e0 = c0.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); c0.close()
    classes = classes_pour_ecole(e0)
    opts = "".join([f"<option>{x}</option>" for x in classes])
    if request.method == "POST":
        classe_full = (request.form.get("classe") or "") + (request.form.get("salle") or "")
        c = db(); ec0 = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); mat = gen_matricule(c, eid, ec0["nom"] if ec0 else "ECOLE")
        try: c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye,matricule) VALUES(?,?,?,?,?,?,?,?,?)", (eid, request.form.get("nom") or "", request.form.get("prenom") or "", classe_full, request.form.get("parent") or "", request.form.get("tel") or "", num(request.form.get("total")), num(request.form.get("paye")), mat))
        except: c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye) VALUES(?,?,?,?,?,?,?,?)", (eid, request.form.get("nom") or "", request.form.get("prenom") or "", classe_full, request.form.get("parent") or "", request.form.get("tel") or "", num(request.form.get("total")), num(request.form.get("paye"))))
        c.commit(); c.close(); return redirect(f"/eleves/{eid}?role={role}&classe={request.form.get('classe') or ''}")
    return render_template_string(S + f"<div class=b><h2>Inscrire un eleve par Classe</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><select name=classe required>{opts}</select><label><b>Salle / Serie :</b></label><select name=salle><option value=''>Pas de salle - Une seule classe (pour les petites ecoles)</option><option value=' A1'>Salle A1 (Maternelle, Primaire, College 7eme-10eme)</option><option value=' A2'>Salle A2</option><option value=' A3'>Salle A3</option><option value=' A4'>Salle A4</option><option value=' A5'>Salle A5</option><option value=' SL'>Serie SL - Serie Litteraire (11eme, 12eme, Terminale)</option><option value=' SS'>Serie SS - Serie Scientifique (11eme, 12eme, Terminale)</option></select><input name=parent placeholder='Parent' required><input name=tel placeholder='Telephone' required><input name=total placeholder='Frais total'><input name=paye placeholder='Frais paye'><button>ENREGISTRER DANS SA CLASSE</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/profs/<int:eid>", methods=["GET","POST"])
def profs(eid):
    role = request.args.get("role", "pdg"); c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    profs_list = c.execute("SELECT * FROM profs WHERE ecole=?", (eid,)).fetchall(); c.close()
    h = f"<div class=b><div style='text-align:center'>{logo_html(ec, 80)}<h2>Professeurs par Classe - {ec['nom'] if ec else ''}</h2></div><a class=btn href=/inscrire-prof/{eid}>+ INSCRIRE UN PROF</a>"
    groupes = {}
    for p in profs_list: groupes.setdefault(safe(p,"classe","Sans classe") or "Sans classe", []).append(p)
    for cl in sorted(groupes.keys()):
        h += f"<h3 class=classe>📚 {cl}</h3>"
        for p in groupes[cl]: h += f"<p><b>{p['nom']} {safe(p,'prenom','')}</b> - {safe(p,'matiere','')} - [{safe(p,'cycle','')}] - <a href='/supprimer-prof/{p['id']}/{eid}' style='color:red; font-weight:bold'>❌ SUPPRIMER / REMPLACER</a></p>"
    if not profs_list: h += "<p>Pas encore de prof. Demande au PDG d'inscrire un prof.</p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"; return render_template_string(S + h)
@app.route("/supprimer-prof/<int:pid>/<int:eid>")
def supprimer_prof(pid, eid):
    c = db(); p = c.execute("SELECT * FROM profs WHERE id=?", (pid,)).fetchone()
    if p:
        c.execute("DELETE FROM profs WHERE id=?", (pid,))
        c.execute("DELETE FROM users WHERE ecole=? AND role='prof' AND nom=?", (eid, p["nom"]))
        c.commit()
    c.close()
    return redirect(f"/profs/{eid}?role=pdg")
@app.route("/resultats/<int:eid>", methods=["GET","POST"])
def resultats(eid):
    role = request.args.get("role", "pdg"); c = db(); ev = c.execute("SELECT * FROM eleves WHERE ecole=?", (eid,)).fetchall()
    ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    if request.method == "POST":
        c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)", (eid, num(request.form.get("eleve")), request.form.get("matiere") or "", num(request.form.get("note")), request.form.get("type_note") or "cours")); c.commit()
    ns = c.execute("SELECT notes.*, eleves.nom, eleves.prenom FROM notes JOIN eleves ON notes.eleve=eleves.id WHERE notes.ecole=?", (eid,)).fetchall(); c.close()
    opt = "".join([f"<option value={e['id']}>{e['nom']} {e['prenom']} - {safe(e,'matricule','')} - {e['classe']}</option>" for e in ev])
    h = f"<div class=b><div style='text-align:center'>{logo_html(ec, 90)}<h2>Feuille des Resultats - {ec['nom'] if ec else ''}</h2><p>IRE : {safe(ec,'ire','-')} / DSEE : {safe(ec,'dsee','-')} / TEL : {ec['tel'] if ec else ''}</p></div><p>Pour College / Lycee, choisis Cours ou Composition. Pour Primaire, laisse Cours. Primaire : Pas d'Anglais.</p><form method=POST><select name=eleve>{opt}</select><input name=matiere placeholder='Matiere' required><select name=type_note><option value='cours'>Note de Cours</option><option value='composition'>Composition</option></select><input name=note placeholder='Note sur 10 (Primaire) ou 20 (College)'><button>ENREGISTRER NOTE</button></form><button onclick='window.print()' style='background:#2e7d32'>⬇️ TELECHARGER LA FEUILLE DES RESULTATS AVEC LOGO</button><table><tr><th>Eleve</th><th>Matiere</th><th>Type</th><th>Note</th></tr>"
    for n in ns: h += f"<tr><td>{n['nom']} {n['prenom']}</td><td>{n['matiere']}</td><td>{safe(n,'type_note','cours')}</td><td>{n['note']}</td></tr>"
    h += f"</table><a href=/dash/{eid}?role={role}>Retour</a></div>"; return render_template_string(S + h)
def bulletin_html(c, el, ec, semestre="1ER SEMESTRE"):
    lignes, total_coef, total_cours, total_compo, total_moy, moy_gen = calcul_bulletin(c, el["id"], el["classe"])
    rang, total_eleves = rang_eleve(c, el["ecole"], el["id"], el["classe"])
    sur = sur_quoi(el["classe"])
    lh = logo_html(ec, 90)
    rows_html = ""
    for i,(m,coef,mc,mp,moy) in enumerate(lignes, start=1):
        rows_html += f"<tr><td>{i}</td><td>{m}</td><td>{coef}</td><td>{mc:.2f}</td><td>{mp:.2f}</td><td>{moy:.2f}</td></tr>"
    annee = f"{date.today().year-1}-{date.today().year}" if date.today().month < 10 else f"{date.today().year}-{date.today().year+1}"
    return f"<div style='border:1px solid #000; padding:12px; margin-bottom:20px; font-family:Arial; background:#fff'><div style='text-align:center'>{lh}<p style='margin:2px; font-size:13px'>REPUBLIQUE DE GUINEE<br>TRAVAIL - JUSTICE - SOLIDARITE<br>MINISTERE DE L'ENSEIGNEMENT PRE-UNIVERSITAIRE</p><p style='margin:2px; font-size:13px'>MENA / IRE/DPE : {safe(ec,'ire','-')} / DSEE : {safe(ec,'dsee','-')} / TEL : {ec['tel'] if ec else ''}</p><h3 style='margin:4px; font-size:20px'>{ec['nom'] if ec else ''}</h3><p style='margin:2px; font-size:13px'>ANNEE SCOLAIRE : {annee}</p><h3 style='margin:4px; background:#eee; padding:6px'>BULLETIN DE NOTES DU {semestre}</h3></div><p style='font-size:15px'><b>Matricule :</b> {safe(el,'matricule','-')} &nbsp; <b>Prenom :</b> {el['prenom']} &nbsp; <b>Nom :</b> {el['nom']} &nbsp; <b>Classe :</b> {el['classe']}</p><p style='font-size:15px'>Le {str(date.today())}</p><table style='width:100%;border-collapse:collapse;font-size:14px'><tr><th style='border:1px solid #000;padding:6px'>N°</th><th style='border:1px solid #000;padding:6px'>Matieres</th><th style='border:1px solid #000;padding:6px'>Coef</th><th style='border:1px solid #000;padding:6px'>Note cours</th><th style='border:1px solid #000;padding:6px'>Note compo</th><th style='border:1px solid #000;padding:6px'>Moyenne</th></tr>{rows_html}<tr><td style='border:1px solid #000;padding:6px'></td><td style='border:1px solid #000;padding:6px'><b>TOTAL</b></td><td style='border:1px solid #000;padding:6px'><b>{total_coef}</b></td><td style='border:1px solid #000;padding:6px'><b>{total_cours:.2f}</b></td><td style='border:1px solid #000;padding:6px'><b>{total_compo:.2f}</b></td><td style='border:1px solid #000;padding:6px'><b>{total_moy:.2f}</b></td></tr></table><div style='border:1px solid #000; padding:10px; margin-top:10px'><h3 style='text-align:center; margin:4px'>RESULTATS DU {semestre}</h3><p style='font-size:16px'><b>MOYENNE GENERALE :</b> {moy_gen:.2f} / {sur} &nbsp;&nbsp; <b>RANG :</b> {rang}eme / {total_eleves} &nbsp;&nbsp; <b>MENTION :</b> {mention(moy_gen)}</p></div><br><div style='display:flex; justify-content:space-between; font-size:15px'><div>LE DIRECTEUR DES ETUDES<br><br><br>Signature + Cachet</div><div>LE PROFESSEUR PRINCIPAL<br><br><br>Signature</div></div></div>"
@app.route("/bulletin/<int:eid>")
def bulletin(eid):
    c = db(); el = c.execute("SELECT * FROM eleves WHERE id=?", (eid,)).fetchone()
    if not el: c.close(); return redirect("/liste")
    ec = c.execute("SELECT * FROM ecoles WHERE id=?", (el["ecole"],)).fetchone()
    semestre = request.args.get("semestre", "1ER SEMESTRE")
    html_b = bulletin_html(c, el, ec, semestre)
    c.close()
    return render_template_string(S + f"<div class=b><div style='text-align:center; margin-bottom:10px'><a href='/bulletin/{eid}?semestre=1ER SEMESTRE'><button style='background:#1976d2'>1ER SEMESTRE</button></a><a href='/bulletin/{eid}?semestre=2EME SEMESTRE'><button style='background:#ef6c00'>2EME SEMESTRE</button></a></div>{html_b}<button onclick='window.print()' style='background:#2e7d32'>⬇️ TELECHARGER LE BULLETIN AVEC LOGO</button><br><a href=/dash/{el['ecole']}>Retour</a></div>")
@app.route("/bulletins/<int:eid>")
def bulletins_par_classe(eid):
    role = request.args.get("role", "pdg"); classe = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?", (eid, classe + "%")).fetchall() if classe else []; c.close()
    classes = classes_pour_ecole(ec)
    h = f"<div class=b><div style='text-align:center'>{logo_html(ec, 80)}<h2>Bulletins par Classe - {ec['nom'] if ec else ''}</h2></div><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>-- Choisir une classe --</option>"
    for cl in classes:
        sel = "selected" if cl == classe else ""; h += f"<option {sel}>{cl}</option>"
    h += f"</select><input type=hidden name=role value={role}></form>"
    if classe:
        h += f"<h3 class=classe>📚 {classe} - {len(eleves)} eleves</h3>"
        h += f"<a href='/imprimer-bulletins/{eid}?role={role}&classe={classe}'><button style='background:#2e7d32'>⬇️ TELECHARGER TOUS LES BULLETINS DE {classe} EN UN COUP AVEC LOGO</button></a>"
        for el in eleves: h += f"<p>{el['nom']} {el['prenom']} - Matricule : {safe(el,'matricule','-')} - <a href=/bulletin/{el['id']}>Voir Bulletin</a></p>"
    h += f"<a href=/dash/{eid}?role={role}>Retour</a></div>"; return render_template_string(S + h)
@app.route("/imprimer-bulletins/<int:eid>")
def imprimer_bulletins(eid):
    role = request.args.get("role", "pdg"); classe = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?", (eid, classe + "%")).fetchall() if classe else []
    html = f"<meta name='viewport' content='width=device-width, initial-scale=1'><style>body{{font-family:Arial;padding:10px}}@media print{{.no-print{{display:none}}}}.page{{page-break-after:always}}</style><div class='no-print' style='text-align:center'><button onclick='window.print()' style='padding:18px; background:#2e7d32; color:white; border:none; border-radius:12px; font-size:19px; font-weight:bold; width:100%'>⬇️ TELECHARGER TOUS LES BULLETINS - {classe} AVEC LOGO</button><p>Quand ça s'ouvre, choisis 'Enregistrer en PDF'</p><a href='/bulletins/{eid}?role={role}&classe={classe}'>Retour</a></div>"
    if not eleves: html += "<p>Pas d'eleve dans cette classe.</p>"
    for el in eleves:
        html += f"<div class='page'>{bulletin_html(c, el, ec, '1ER SEMESTRE')}</div>"
    c.close()
    return html
@app.route("/imprimer-liste/<int:eid>")
def imprimer_liste(eid):
    role = request.args.get("role", "pdg"); classe = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone()
    eleves = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?", (eid, classe + "%")).fetchall() if classe else []
    lh = logo_html(ec, 90)
    html = f"<meta name='viewport' content='width=device-width, initial-scale=1'><style>body{{font-family:Arial;padding:12px}}table{{width:100%;border-collapse:collapse}}td,th{{border:1px solid #000;padding:10px;font-size:18px}}@media print{{.no-print{{display:none}}}}</style><div class='no-print' style='text-align:center'><button onclick='window.print()' style='padding:18px; background:#1976d2; color:white; border:none; border-radius:12px; font-size:19px; font-weight:bold; width:100%'>⬇️ TELECHARGER LA LISTE - {classe} AVEC LOGO</button><p>Quand ça s'ouvre, choisis 'Enregistrer en PDF'</p><a href='/eleves/{eid}?role={role}&classe={classe}'>Retour</a></div><div style='text-align:center'>{lh}<h2 style='text-align:center'>LISTE DES ELEVES</h2><h3 style='text-align:center'>{ec['nom'] if ec else ''} - Classe : {classe}</h3></div><p>Nombre d'eleves : <b>{len(eleves)}</b></p><table><tr><th>N°</th><th>Matricule</th><th>Nom</th><th>Prenom</th><th>Parent</th><th>Telephone</th><th>Paye / Total</th></tr>"
    for i, el in enumerate(eleves, start=1):
        html += f"<tr><td>{i}</td><td>{safe(el,'matricule','-')}</td><td>{el['nom']}</td><td>{el['prenom']}</td><td>{el['parent']}</td><td>{el['tel']}</td><td>{el['paye']} / {el['total']} GNF</td></tr>"
    html += "</table><br><p>Signature Directeur : ....................</p>"
    c.close()
    return html
@app.route("/recus/<int:eid>")
def recus2(eid):
    role = request.args.get("role", "pdg"); classe_filtre = request.args.get("classe", "")
    c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); rows = c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ? AND paye>0", (eid, classe_filtre + "%")).fetchall() if classe_filtre else c.execute("SELECT * FROM eleves WHERE ecole=? AND paye>0", (eid,)).fetchall(); c.close()
    html = f"<div class=b><div style='text-align:center'>{logo_html(ec, 80)}<h2>Recus par Classe - {ec['nom'] if ec else ''}</h2></div><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes les classes</option>"
    for cl in CLASSES:
        sel = "selected" if cl == classe_filtre else ""; html += f"<option {sel}>{cl}</option>"
    html += f"</select><input type=hidden name=role value={role}></form>"
    groupes = {}
    for r in rows: groupes.setdefault(r["classe"] or "Sans classe", []).append(r)
    for cl in sorted(groupes.keys()):
        html += f"<h3 class=classe>📚 {cl} - {len(groupes[cl])} recus</h3>"
        for r in groupes[cl]: html += f"<div style='border:1px solid #ccc; padding:10px; margin:10px; border-radius:10px'>{logo_html(ec, 40)} Recu - {r['nom']} {r['prenom']} - Matricule : {safe(r,'matricule','-')} - {r['classe']} - Paye: {r['paye']} GNF / {r['total']} GNF</div>"
    html += f"<br><a href='/dash/{eid}?role={role}'>Retour</a></div>"; return render_template_string(S + html)
@app.route("/retards/<int:eid>")
def retards2(eid):
    role = request.args.get("role", "pdg"); c = db(); ec = c.execute("SELECT * FROM ecoles WHERE id=?", (eid,)).fetchone(); rows = c.execute("SELECT * FROM eleves WHERE ecole=?", (eid,)).fetchall(); c.close()
    html = f"<div class=b><div style='text-align:center'>{logo_html(ec, 80)}<h2>Retards par Classe - {ec['nom'] if ec else ''}</h2></div>"; groupes = {}
    for e in rows:
        reste = (e["total"] or 0) - (e["paye"] or 0)
        if reste > 0: groupes.setdefault(e["classe"] or "Sans classe", []).append((e, reste))
    for cl in sorted(groupes.keys()):
        html += f"<h3 class=classe>📚 {cl}</h3>"
        for e, reste in groupes[cl]: html += f"<div style='border:1px solid orange; padding:10px; margin:10px; border-radius:10px'>{e['nom']} {e['prenom']} - Matricule : {safe(e,'matricule','-')} - {e['classe']} - Reste: {reste} GNF</div>"
    html += f"<br><a href='/dash/{eid}?role={role}'>Retour</a></div>"; return render_template_string(S + html)
@app.route("/statistiques/<int:eid>")
def statistiques2(eid):
    c = db(); nb_e = c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0]; nb_p = c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?", (eid,)).fetchone()[0]; total = c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?", (eid,)).fetchone()[0] or 0; c.close()
    return f"<div class=b><h2>Statistiques</h2><p>Eleves: {nb_e}</p><p>Profs: {nb_p}</p><p>Total: {total} GNF</p><a href='/dash/{eid}?role=pdg'>Retour</a></div>"
@app.route("/supprimer_ecole/<int:eid>", methods=["GET","POST"])
def supprimer_ecole(eid):
    if request.method == "POST":
        code = request.form.get("code") or ""
        if code == "PDG271108":
            c = db(); c.execute("DELETE FROM ecoles WHERE id=?", (eid,)); c.execute("DELETE FROM eleves WHERE ecole=?", (eid,)); c.execute("DELETE FROM profs WHERE ecole=?", (eid,)); c.execute("DELETE FROM notes WHERE ecole=?", (eid,)); c.commit(); c.close(); return redirect("/liste")
        else: return render_template_string(S + "<div class=b><h2>Code faux !</h2><a href=/liste>Retour</a></div>")
    return render_template_string(S + "<div class=b><h2>Supprimer cette ecole ?</h2><form method=POST><input type=password name=code placeholder='CODE FONDATEUR' required><button>SUPPRIMER DEFINITIVEMENT</button></form><a href=/liste>Annuler</a></div>")
@app.route("/abonnement")
def abonnement():
    return render_template_string(S + """
    <div class=b style='text-align:center'>
        <h2>Payer Abonnement KABA EDU</h2>
        <p>Choisissez la taille de votre ecole</p>

        <div style='border:2px solid #2ecc71;border-radius:15px;padding:20px;margin:15px 0'>
            <h3>🏫 PETITE ECOLE</h3>
            <p>1 seul cycle<br>Maternelle OU Primaire OU College</p>
            <h2>150.000 GNF / mois</h2>
            <p>ou <b>1.200.000 GNF / annee</b></p>
            <a class=btn style='background:#2ecc71' href='/payer?formule=petite-mois'>Payer 150.000 GNF</a>
            <a class=btn style='background:#2ecc71' href='/payer?formule=petite-annee'>Payer l'annee 1.200.000 GNF</a>
        </div>

        <div style='border:3px solid #0b2a6b;border-radius:15px;padding:20px;margin:15px 0'>
            <p><b>⭐ LE PLUS CHOISI</b></p>
            <h3>🏫🏫 ECOLE MOYENNE</h3>
            <p>2 cycles<br>Primaire + College par exemple</p>
            <h2>250.000 GNF / mois</h2>
            <p>ou <b>2.000.000 GNF / annee</b></p>
            <a class=btn href='/payer?formule=moyenne-mois'>Payer 250.000 GNF</a>
            <a class=btn href='/payer?formule=moyenne-annee'>Payer l'annee 2.000.000 GNF</a>
        </div>

        <div style='border:2px solid #f1c40f;background:#fff8e1;border-radius:15px;padding:20px;margin:15px 0'>
            <h3>🎓 GRANDE ECOLE</h3>
            <p>Primaire + College + Lycee SS / SE / SM</p>
            <h2>350.000 GNF / mois</h2>
            <p>ou <b>2.800.000 GNF / annee</b></p>
            <a class=btn style='background:#e67e22' href='/payer?formule=grande-mois'>Payer 350.000 GNF</a>
            <a class=btn style='background:#e67e22' href='/payer?formule=grande-annee'>Payer l'annee 2.800.000 GNF</a>
        </div>

        <p>Paiement par Orange Money : <b>623 96 27 90</b></p>
        <a href=/>Retour</a>
    </div>
    """)

@app.route("/payer")
def payer():
    formules = {
        "petite-mois": ("Petite Ecole - 1 mois", "150.000 GNF"),
        "petite-annee": ("Petite Ecole - Annee", "1.200.000 GNF"),
        "moyenne-mois": ("Ecole Moyenne - 1 mois", "250.000 GNF"),
        "moyenne-annee": ("Ecole Moyenne - Annee", "2.000.000 GNF"),
        "grande-mois": ("Grande Ecole - 1 mois", "350.000 GNF"),
        "grande-annee": ("Grande Ecole - Annee", "2.800.000 GNF"),
    }
    nom, prix = formules.get(request.args.get("formule", "moyenne-mois"), formules["moyenne-mois"])
    return render_template_string(S + f"""
    <div class=b style='text-align:center'>
        <h2>Payer KABA EDU</h2>
        <h3>{nom}</h3>
        <h1 style='color:#0b2a6b'>{prix}</h1>
        <p>Envoyez par <b>Orange Money</b> au numero :</p>
        <h1 style='color:#e67e22'>623 96 27 90</h1>
        <p>Apres le paiement, envoyez la capture d'ecran<br>sur WhatsApp au meme numero.</p>
        <p>Votre abonnement sera active apres verification.</p>
        <a href=/abonnement>Retour aux formules</a>
    </div>
    """)
@app.route("/demandes-paiement/<int:eid>")
def demandes_paiement(eid):
    c = db(); rows = c.execute("SELECT demandes_paiement.*, ecoles.tel as tel_ecole, ecoles.directeur as nom_directeur FROM demandes_paiement LEFT JOIN ecoles ON demandes_paiement.ecole = ecoles.id WHERE demandes_paiement.statut='en_attente' ORDER BY demandes_paiement.id DESC").fetchall(); c.close()
    h = "<div style='padding:15px; font-family:Arial; max-width:600px; margin:auto'><h2>Demandes de Paiement - TOI SEUL PDG</h2><p style='font-size:19px'>Vérifie sur ton Orange Money 623 96 27 90 si l'argent est arrivé avant de valider !</p>"
    if not rows: h += "<p>Aucune demande pour le moment.</p>"
    for r in rows:
        h += f"<div style='border:2px solid orange; padding:15px; border-radius:12px; margin:10px 0'><p style='font-size:18px'><b>Ecole :</b> {r['nom_ecole']}<br><b>Directeur :</b> {r['nom_directeur']}<br><b>📞 Numéro de l'école :</b> {r['tel_ecole']}<br><b>📞 Numéro qui a envoyé :</b> {r['tel_envoyeur']}<br><b>Montant :</b> {r['montant']} GNF<br><b>Code :</b> {r['code']}<br><b>Date :</b> {r['date']}</p><a href='/valider-paiement/{r['id']}/{eid}'><button style='padding:16px; background:green; color:white; border:none; border-radius:10px; width:48%; font-size:18px'>✅ VALIDER</button></a> <a href='/refuser-paiement/{r['id']}/{eid}'><button style='padding:16px; background:red; color:white; border:none; border-radius:10px; width:48%; font-size:18px'>❌ REFUSER</button></a><br><br><a href='tel:{r['tel_envoyeur']}'><button style='padding:16px; background:#1976d2; color:white; border:none; border-radius:10px; width:100%; font-size:18px'>📞 APPELER RAPIDEMENT</button></a></div>"
    h += f"<a href='/dash/{eid}?role=pdg'>Retour</a></div>"; return h
@app.route("/valider-paiement/<int:did>/<int:eid>")
def valider_paiement(did, eid):
    c = db(); c.execute("UPDATE demandes_paiement SET statut='valide' WHERE id=?", (did,)); c.commit(); c.close()
    return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>✅ Validé !</h2><p>L'école peut continuer.</p><a href='/demandes-paiement/{eid}'>Retour</a></div>"
@app.route("/refuser-paiement/<int:did>/<int:eid>")
def refuser_paiement(did, eid):
    c = db(); c.execute("UPDATE demandes_paiement SET statut='refuse' WHERE id=?", (did,)); c.commit(); c.close()
    return f"<div style='text-align:center; padding:30px; font-family:Arial'><h2>❌ Refusé</h2><a href='/demandes-paiement/{eid}'>Retour</a></div>"
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))