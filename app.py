import os, random, base64, sqlite3
from flask import Flask, request, redirect, render_template_string
from datetime import date
app=Flask(__name__);app.secret_key="mon-ecole-secret-123"
def db():
 c=sqlite3.connect("ecole.db");c.row_factory=sqlite3.Row;return c
def init():
 c=db()
 c.execute("CREATE TABLE IF NOT EXISTS ecoles(id INTEGER PRIMARY KEY,nom TEXT,directeur TEXT,tel TEXT,ville TEXT,mdp TEXT,type_ecole TEXT DEFAULT 'Mixte',email TEXT DEFAULT '',logo TEXT DEFAULT '',ire TEXT DEFAULT '',dsee TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS eleves(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,classe TEXT,parent TEXT,tel TEXT,total INTEGER,paye INTEGER,matricule TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS profs(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,matiere TEXT,tel TEXT,classe TEXT,cycle TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,matiere TEXT,note REAL,type_note TEXT DEFAULT 'cours')")
 c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,tel TEXT,role TEXT,identifiant TEXT,mdp TEXT,prof_classe TEXT DEFAULT '',prof_matiere TEXT DEFAULT '',prof_cycle TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS paiements(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS paiements_mois(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,mois TEXT,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS demandes_paiement(id INTEGER PRIMARY KEY,ecole INTEGER,nom_ecole TEXT,montant INTEGER,code TEXT,tel_envoyeur TEXT,statut TEXT,date TEXT)")
 for s in ["ALTER TABLE eleves ADD COLUMN matricule TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN type_ecole TEXT DEFAULT 'Mixte'","ALTER TABLE ecoles ADD COLUMN email TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN logo TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN ire TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN dsee TEXT DEFAULT ''","ALTER TABLE notes ADD COLUMN type_note TEXT DEFAULT 'cours'","ALTER TABLE users ADD COLUMN prof_classe TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_matiere TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN prenom TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN tel TEXT DEFAULT ''"]:
  try:c.execute(s)
  except:pass
 c.commit();c.close()
init()
S="<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{font-family:Arial;padding:12px;background:#f5f5f5;font-size:18px;margin:0}.b{background:#fff;padding:20px;border-radius:14px;max-width:600px;margin:auto}input,select,textarea{width:100%;padding:16px;margin:8px 0;border:1px solid #ccc;border-radius:10px;font-size:18px;box-sizing:border-box}button,.btn{display:block;width:100%;padding:18px;margin:10px 0;background:#1a73e8;color:#fff;border:none;border-radius:12px;text-align:center;text-decoration:none;font-size:19px;font-weight:bold;box-sizing:border-box}table{width:100%;border-collapse:collapse}td,th{border:1px solid #ddd;padding:10px}h3.classe{background:#1a73e8;color:#fff;padding:14px;border-radius:10px}.section{border-radius:15px;padding:16px;margin:12px 0}</style>"
def num(v):
 try:return int(float(str(v or 0).replace(" ","")))
 except:return 0
def gen_identifiant(nom):
 b="".join(x for x in (nom or "USER").upper() if x.isalpha())[:6] or "USER";return f"{b}-{random.randint(1000,9999)}"
def gen_matricule(c,eid,nom):
 b="".join(x for x in (nom or "ECOLE").upper() if x.isalpha())[:4] or "ECOLE";n=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0]+1;return f"{b}-{date.today().year}-{n:03d}"
def safe(r,k,d=""):
 try:return r[k] if k in r.keys() and r[k] is not None else d
 except:return d
def logo_data_url():
 f=request.files.get("logo_file")
 if f and f.filename:
  try:
   data=f.read()[:500000];ext="png" if ".png" in f.filename.lower() else "webp" if ".webp" in f.filename.lower() else "jpeg";return f"data:image/{ext};base64,"+base64.b64encode(data).decode()
  except:return ""
 return ""
def logo_html(ec,z=80):return f"<img src='{safe(ec,'logo','')}' style='width:{z}px;height:{z}px;object-fit:contain;border-radius:10px'>" if ec and safe(ec,'logo','') else ""
PRIMAIRE=["Petite Section","Moyenne Section","Grande Section","1ere Annee","2eme Annee","3eme Annee","4eme Annee","5eme Annee","6eme Annee"]
COLLEGE_LYCEE=["7eme","8eme","9eme","10eme","11eme","12eme","Terminale"];CLASSES=PRIMAIRE+COLLEGE_LYCEE
MOIS_ANNEE=["Octobre","Novembre","Decembre","Janvier","Fevrier","Mars","Avril","Mai","Juin"]
def classe_base(cl):
 if not cl:return ""
 for s in [" A1"," A2"," A3"," A4"," A5"," SL"," SS"," A"," B"," C"," D"]:
  if cl.endswith(s):return cl[:-len(s)]
 return cl
def classes_pour_ecole(e):
 t=safe(e,"type_ecole","Mixte") or "Mixte";return PRIMAIRE if t=="Primaire" else COLLEGE_LYCEE if t=="College-Lycee" else CLASSES
def est_primaire(cl):return classe_base(cl) in PRIMAIRE
def sur_quoi(cl):return "10" if est_primaire(cl) else "20"
def coef_matiere(m):return 2 if (m or "").lower() in ["maths","math","dictee","dictée"] else 1
def mention(m):return "Excellent" if m>=16 else "Tres Bien" if m>=14 else "Bien" if m>=12 else "Assez Bien" if m>=10 else "Passable" if m>=8 else "Insuffisant"
def calcul_bulletin(c,elid,cl):
 mats={}
 for n in c.execute("SELECT * FROM notes WHERE eleve=?",(elid,)).fetchall():mats.setdefault(n["matiere"],[]).append(n)
 lignes=[];tc=tco=tcp=tm=0
 for m,ns in mats.items():
  cours=[x["note"] for x in ns if safe(x,"type_note","cours")=="cours"];compo=[x["note"] for x in ns if safe(x,"type_note","")=="composition"]
  mc=round(sum(cours)/len(cours),2) if cours else 0;mp=round(sum(compo)/len(compo),2) if compo else 0;moy=round((mc+mp)/2,2) if cours and compo else mc if cours else mp;cf=coef_matiere(m);tc+=cf;tco+=mc;tcp+=mp;tm+=moy*cf;lignes.append((m,cf,mc,mp,moy))
 return lignes,tc,tco,tcp,tm,round(tm/tc,2) if tc else 0
def moyenne_eleve(c,i,cl):return calcul_bulletin(c,i,cl)[5]
def rang_eleve(c,eid,elid,cl):
 sc=sorted([(e["id"],calcul_bulletin(c,e["id"],e["classe"])[5]) for e in c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?",(eid,cl)).fetchall()],key=lambda x:x[1],reverse=True)
 for i,(x,_) in enumerate(sc,1):
  if x==elid:return i,len(sc)
 return 0,len(sc)
@app.errorhandler(404)
def nf(e):return redirect("/")
@app.route("/")
def home():return "<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:25px;font-family:Arial;max-width:500px;margin:auto'><h1 style='color:#1a237e;font-size:38px'>🎓 KABA EDU</h1><p>L'ecole connectee</p><h2>Bienvenue sur KABA EDU</h2><p>Gerez vos eleves, enseignants et finances.</p><a href='/inscrire-ecole'><button style='padding:20px;background:#2e7d32;color:white;border:none;border-radius:14px;font-size:20px;font-weight:bold;width:100%;margin:8px 0'>Commencer Gratuitement</button></a><a href='/liste'><button style='padding:20px;background:#1976d2;color:white;border:none;border-radius:14px;font-size:20px;font-weight:bold;width:100%'>Se Connecter</button></a><p>© 2026 KABA EDU</p></div>"
@app.route("/inscrire-ecole",methods=["GET","POST"])
def inscrire_ecole():
 if request.method=="POST":
  c=db();cur=c.execute("INSERT INTO ecoles(nom,directeur,tel,ville,mdp,type_ecole,email,logo,ire,dsee) VALUES(?,?,?,?,?,?,?,?,?,?)",(request.form.get("nom") or "",request.form.get("directeur") or "",request.form.get("tel") or "",request.form.get("ville") or "",request.form.get("mdp") or "1234",request.form.get("type_ecole") or "Mixte",request.form.get("email") or "",logo_data_url(),request.form.get("ire") or "",request.form.get("dsee") or ""));eid=cur.lastrowid;c.commit();c.close();return redirect(f"/connexion/{eid}")
 return render_template_string(S+"<div class=b><h2>Creer mon ecole</h2><form method=POST enctype='multipart/form-data'><input name=nom placeholder='Nom ecole' required><input name=directeur placeholder='Directeur' required><input name=tel placeholder='Telephone' required><input name=ville placeholder='Ville'><input name=email placeholder='Email'><label><b>🖼️ Logo image :</b></label><input type=file name=logo_file accept='image/*'><input name=ire placeholder='IRE/DPE'><input name=dsee placeholder='DSEE'><select name=type_ecole><option value='Primaire'>Primaire seulement</option><option value='College-Lycee'>College/Lycee seulement</option><option value='Mixte' selected>Mixte</option></select><input type=password name=mdp placeholder='Mot de passe' required><button>CREER MON ECOLE</button></form><a href=/>Retour</a></div>")
@app.route("/changer-logo/<int:eid>",methods=["GET","POST"])
def changer_logo(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if not e:c.close();return redirect("/liste")
 if request.method=="POST":
  logo=logo_data_url()
  if logo:c.execute("UPDATE ecoles SET logo=? WHERE id=?",(logo,eid));c.commit()
  c.close();return redirect(f"/dash/{eid}?role=pdg")
 c.close();return render_template_string(S+f"<div class=b><h2>Changer logo {e['nom']}</h2>{logo_html(e,100)}<form method=POST enctype='multipart/form-data'><input type=file name=logo_file accept='image/*' required><button>CHANGER</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/liste")
def liste():
 c=db();rows=c.execute("SELECT * FROM ecoles").fetchall();c.close();h="<div class=b><h2>Mes Ecoles</h2>"
 for r in rows:h+=f"<p>{logo_html(r,60)} <b>{r['nom']}</b> {safe(r,'type_ecole','')}</p><a class=btn href=/connexion/{r['id']}>ENTRER</a><a class=btn style='background:#e53935' href=/supprimer_ecole/{r['id']}>SUPPRIMER</a><hr>"
 return render_template_string(S+h+"<a class=btn style='background:#2e7d32' href=/inscrire-ecole>NOUVELLE ECOLE</a><a href=/>Retour</a></div>")
@app.route("/logout")
def logout():return redirect("/")
@app.route("/connexion/<int:eid>",methods=["GET","POST"])
def connexion(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if not e:c.close();return redirect("/liste")
 msg=""
 if request.method=="POST":
  if (request.form.get("mdp") or "")==(e["mdp"] or "1234"):c.close();return redirect(f"/choisir-role/{eid}")
  msg="<p style='color:red'>Mot de passe faux</p>"
 lh=logo_html(e,90);c.close();return render_template_string(S+f"<div class=b><h2>{lh}<br>{e['nom']}</h2>{msg}<form method=POST><input type=password name=mdp required><button>ENTRER</button></form><a href=/oublie-mdp-ecole/{eid}>Mot de passe oublie ?</a><br><a href=/liste>Retour</a></div>")
@app.route("/oublie-mdp-ecole/<int:eid>",methods=["GET","POST"])
def oublie(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if not e:c.close();return redirect("/liste")
 msg=""
 if request.method=="POST":
  if request.form.get("code")!="PDG271108":msg="<p style='color:red'>Code faux, appelle 623 96 27 90</p>"
  elif len(request.form.get("mdp1") or "")<4 or request.form.get("mdp1")!=request.form.get("mdp2"):msg="<p style='color:red'>Verifie mot de passe</p>"
  else:c.execute("UPDATE ecoles SET mdp=? WHERE id=?",(request.form.get("mdp1"),eid));c.commit();c.close();return redirect(f"/connexion/{eid}")
 c.close();return render_template_string(S+f"<div class=b><h2>Mot de passe oublie {e['nom']}</h2>{msg}<form method=POST><input name=code placeholder='Code Fondateur' required><input type=password name=mdp1 placeholder='Nouveau' required><input type=password name=mdp2 placeholder='Confirmer' required><button>REINITIALISER</button></form><a href=/connexion/{eid}>Retour</a></div>")
 @app.route("/parametres/<int:eid>/<role>",methods=["GET","POST"])
def parametres(eid,role):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  ancien=request.form.get("ancien") or "";p1=request.form.get("mdp1") or "";p2=request.form.get("mdp2") or ""
  if role=="pdg":
   if ancien!=(e["mdp"] or "1234") or len(p1)<4 or p1!=p2:msg="<p style='color:red'>Erreur</p>"
   else:c.execute("UPDATE ecoles SET mdp=? WHERE id=?",(p1,eid));c.commit();c.close();return f"<div style='text-align:center;padding:30px;font-family:Arial'><h2>✅ Change</h2><a href='/dash/{eid}?role=pdg'>Retour</a></div>"
  else:
   u=c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?",(eid,role,(request.form.get("identifiant") or "").strip().upper())).fetchone()
   if not u or ancien!=(u["mdp"] or "") or len(p1)<4 or p1!=p2:msg="<p style='color:red'>Erreur</p>"
   else:c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,u["id"]));c.commit();c.close();return f"<div style='text-align:center;padding:30px'><h2>✅ Change</h2><a href='/dash/{eid}?role={role}'>Retour</a></div>"
 c.close();ident="" if role=="pdg" else "<input name=identifiant placeholder='Identifiant' required>"
 return render_template_string(S+f"<div class=b><h2>⚙️ Parametres {role.upper()}</h2>{msg}<form method=POST>{ident}<input type=password name=ancien placeholder='Ancien' required><input type=password name=mdp1 placeholder='Nouveau' required><input type=password name=mdp2 placeholder='Confirmer' required><button>CHANGER</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/choisir-role/<int:eid>")
def choisir(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close()
 if not e:return redirect("/liste")
 return f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1>{logo_html(e,80)}<h2>{e['nom']}</h2><p>Qui es-tu ?</p>"+"".join([f"<a href='/login-role/{eid}/{r}'><button style='padding:20px;width:100%;background:{col};color:white;border:none;border-radius:14px;font-size:20px;font-weight:bold;margin:10px 0'>{t}</button></a>" for r,t,col in [("directeur","👨‍🏫 DIRECTEUR","#1976d2"),("comptable","🧮 COMPTABLE","#2e7d32"),("prof","📚 PROFESSEUR","#7b1fa2"),("pdg","💼 PDG / FONDATEUR","#ef6c00")]])+"<a href='/liste'>Retour</a></div>"
@app.route("/login-role/<int:eid>/<role>",methods=["GET","POST"])
def login_role(eid,role):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  mdp=request.form.get("mdp") or ""
  if role=="pdg":
   if mdp==(e["mdp"] or "1234"):c.close();return redirect(f"/dash/{eid}?role=pdg")
   msg="<p style='color:red'>Faux</p>"
  else:
   u=c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?",(eid,role,(request.form.get("identifiant") or "").strip().upper())).fetchone()
   if not u:msg=f"<p style='color:red'>Pas encore de {role}</p>"
   elif not u["mdp"]:c.close();return redirect(f"/creer-mdp/{u['id']}")
   elif u["mdp"]==mdp:c.close();return redirect(f"/dash-prof/{eid}/{u['id']}") if role=="prof" else redirect(f"/dash/{eid}?role={role}")
   else:msg="<p style='color:red'>Faux</p>"
 c.close();ident="" if role=="pdg" else "<input name=identifiant placeholder='Identifiant' required>"
 return render_template_string(S+f"<div class=b><h2>{role.upper()}</h2>{msg}<p>{e['nom']}</p><form method=POST>{ident}<input type=password name=mdp required><button>ENTRER</button></form><a href=/choisir-role/{eid}>Retour</a></div>")
def inscrire_user(eid,role):
 if request.method=="POST":
  c=db();cur=c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp) VALUES(?,?,?,?,?,?,?)",(eid,request.form.get("nom") or "",request.form.get("prenom") or "",request.form.get("tel") or "",role,gen_identifiant(request.form.get("nom")),""));uid=cur.lastrowid;c.commit();c.close();return redirect(f"/identifiant-cree/{uid}")
 return render_template_string(S+f"<div class=b><h2>Inscrire {role}</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><input name=tel placeholder='Telephone' required><button>CREER</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/inscrire-directeur/<int:eid>",methods=["GET","POST"])
def idir(eid):return inscrire_user(eid,"directeur")
@app.route("/inscrire-comptable/<int:eid>",methods=["GET","POST"])
def icomp(eid):return inscrire_user(eid,"comptable")
@app.route("/inscrire-prof/<int:eid>",methods=["GET","POST"])
def iprof(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close();opts="".join(f"<option>{x}</option>" for x in classes_pour_ecole(e))
 if request.method=="POST":
  nom=request.form.get("nom") or "";prenom=request.form.get("prenom") or "";tel=request.form.get("tel") or "";cycle=request.form.get("cycle") or "College";classe=(request.form.get("classe") or "")+(request.form.get("salle") or "");matiere="Toutes matieres" if cycle in ["Maternelle","Primaire"] else request.form.get("matiere") or ""
  c=db();cur=c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp,prof_classe,prof_matiere,prof_cycle) VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,nom,prenom,tel,"prof",gen_identifiant(nom),"",classe,matiere,cycle));uid=cur.lastrowid
  try:c.execute("INSERT INTO profs(ecole,nom,prenom,matiere,tel,classe,cycle) VALUES(?,?,?,?,?,?,?)",(eid,nom,prenom,matiere,tel,classe,cycle))
  except:c.execute("INSERT INTO profs(ecole,nom,matiere,classe) VALUES(?,?,?,?)",(eid,nom,matiere,classe))
  c.commit();c.close();return redirect(f"/identifiant-cree/{uid}")
 return render_template_string(S+f"<div class=b><h2>Inscrire Professeur</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><input name=tel placeholder='Telephone' required><select name=cycle><option>Maternelle</option><option>Primaire</option><option>College</option><option>Lycee</option></select><select name=classe>{opts}</select><select name=salle><option value=''>Pas de salle</option><option value=' A1'>A1</option><option value=' A2'>A2</option><option value=' A3'>A3</option><option value=' A4'>A4</option><option value=' A5'>A5</option><option value=' SL'>SL Litteraire</option><option value=' SS'>SS Scientifique</option></select><select name=matiere><option>Toutes matieres</option><option>Francais</option><option>Maths</option><option>Anglais</option><option>Histoire-Geo</option><option>Physique</option><option>Chimie</option><option>Biologie</option><option>Economie</option><option>Philosophie</option></select><button>CREER PROF</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/identifiant-cree/<int:uid>")
def ident_cree(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();c.close()
 if not u:return redirect("/")
 extra=f"<p>{safe(u,'prof_classe','')} - {safe(u,'prof_matiere','')}</p>" if u["role"]=="prof" else ""
 return render_template_string(S+f"<div class=b><h2>✅ {u['role'].upper()} cree</h2><p>{u['nom']} {u['prenom']}</p>{extra}<h1 style='color:#1976d2;text-align:center'>{u['identifiant']}</h1><a class=btn href=/creer-mdp/{u['id']}>CREER MOT DE PASSE</a><a href=/dash/{u['ecole']}?role=pdg>Retour</a></div>")
@app.route("/creer-mdp/<int:uid>",methods=["GET","POST"])
def creer_mdp(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();msg=""
 if request.method=="POST":
  p1=request.form.get("mdp1") or ""
  if len(p1)<4 or p1!=request.form.get("mdp2"):msg="<p style='color:red'>Erreur</p>"
  else:c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,uid));c.commit();c.close();return redirect(f"/login-role/{u['ecole']}/{u['role']}")
 c.close();return render_template_string(S+f"<div class=b><h2>Bonjour {u['prenom']}</h2><p>{u['identifiant']}</p>{msg}<form method=POST><input type=password name=mdp1 required><input type=password name=mdp2 required><button>TERMINER</button></form></div>")
@app.route("/utilisateurs/<int:eid>")
def utilisateurs(eid):
 c=db();rows=c.execute("SELECT * FROM users WHERE ecole=?",(eid,)).fetchall();c.close();h="<div class=b><h2>👥 Utilisateurs</h2>"
 for u in rows:h+=f"<p><b>{u['nom']} {u['prenom']}</b> {u['role']} <b>{u['identifiant']}</b></p><a class=btn style='background:#e53935' href='/reset-mdp/{u['id']}'>REINITIALISER</a><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/reset-mdp/<int:uid>",methods=["GET","POST"])
def reset_mdp(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();msg=""
 if request.method=="POST":
  p1=request.form.get("mdp1") or ""
  if len(p1)<4 or p1!=request.form.get("mdp2"):msg="<p style='color:red'>Erreur</p>"
  else:c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,uid));c.commit();c.close();return f"<div style='text-align:center;padding:30px'><h2>✅ Change</h2><a href='/utilisateurs/{u['ecole']}'>Retour</a></div>"
 c.close();return render_template_string(S+f"<div class=b><h2>Reset {u['prenom']}</h2>{msg}<form method=POST><input type=password name=mdp1 required><input type=password name=mdp2 required><button>CHANGER</button></form></div>")
@app.route("/changer-mon-mdp-prof/<int:eid>/<int:uid>",methods=["GET","POST"])
def changer_prof(eid,uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();msg=""
 if request.method=="POST":
  p1=request.form.get("mdp1") or ""
  if request.form.get("ancien")!=(u["mdp"] or "") or len(p1)<4 or p1!=request.form.get("mdp2"):msg="<p style='color:red'>Erreur</p>"
  else:c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,uid));c.commit();c.close();return f"<div style='text-align:center;padding:30px'><h2>✅ Change</h2><a href='/dash-prof/{eid}/{uid}'>Retour</a></div>"
 c.close();return render_template_string(S+f"<div class=b><h2>Parametres Prof</h2>{msg}<form method=POST><input type=password name=ancien placeholder='Ancien' required><input type=password name=mdp1 placeholder='Nouveau' required><input type=password name=mdp2 placeholder='Confirmer' required><button>CHANGER</button></form><a href=/dash-prof/{eid}/{uid}>Retour</a></div>")
@app.route("/dash-prof/<int:eid>/<int:uid>")
def dash_prof(eid,uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();classes=[]
 if safe(u,"prof_classe",""):classes.append(safe(u,"prof_classe",""))
 for p in c.execute("SELECT * FROM profs WHERE ecole=? AND nom=?",(eid,u["nom"])).fetchall():
  if safe(p,"classe","") not in classes and safe(p,"classe",""):classes.append(safe(p,"classe",""))
 c.close();h=f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:15px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1><h2>Bonjour Prof {u['prenom']} {u['nom']}</h2><p>{safe(u,'prof_matiere','')} - {safe(u,'prof_cycle','')}</p>"
 for cl in classes:h+=f"<a href='/prof-classe/{eid}/{uid}?classe={cl}'><button style='padding:20px;width:100%;background:#7b1fa2;color:white;border:none;border-radius:14px;font-size:20px;font-weight:bold;margin:10px 0'>📚 {cl}</button></a>"
 return h+f"<a class=btn style='background:#333' href='/changer-mon-mdp-prof/{eid}/{uid}'>⚙️ Parametres</a><a href='/choisir-role/{eid}'>Changer de Role</a></div>"
@app.route("/prof-classe/<int:eid>/<int:uid>")
def prof_classe(eid,uid):
 cl=request.args.get("classe","");c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?",(eid,cl)).fetchall();c.close();h=f"<div class=b><h2>{cl} - {safe(u,'prof_matiere','')}</h2>"
 for el in els:h+=f"<p><b>{el['nom']} {el['prenom']}</b> {safe(el,'matricule','')} <a href='/prof-note/{eid}/{uid}/{el['id']}'>Mettre Note</a></p>"
 return render_template_string(S+h+f"<a href=/dash-prof/{eid}/{uid}>Retour</a></div>")
@app.route("/prof-note/<int:eid>/<int:uid>/<int:eleve_id>",methods=["GET","POST"])
def prof_note(eid,uid,eleve_id):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();el=c.execute("SELECT * FROM eleves WHERE id=?",(eleve_id,)).fetchone()
 if request.method=="POST":
  mat=safe(u,"prof_matiere","") if safe(u,"prof_matiere","") not in ["","Toutes matieres"] else request.form.get("matiere") or "Francais"
  c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,eleve_id,mat,num(request.form.get("note")),request.form.get("type_note") or "cours"));c.commit();c.close();return redirect(f"/prof-classe/{eid}/{uid}?classe={el['classe']}")
 c.close();sur=sur_quoi(el["classe"])
 form="<select name=matiere><option>Francais</option><option>Maths</option><option>Sciences</option><option>Histoire-Geo</option><option>Education Civique</option><option>Dessin</option><option>Chant</option><option>EPS</option><option>Langage</option></select><input type=hidden name=type_note value='cours'>" if est_primaire(el["classe"]) else f"<p>{safe(u,'prof_matiere','')}</p><select name=type_note><option value='cours'>Cours</option><option value='composition'>Composition</option></select>"
 return render_template_string(S+f"<div class=b><h2>Note {el['nom']} {el['prenom']}</h2><p>{el['classe']} /{sur}</p><form method=POST>{form}<input name=note required><button>ENREGISTRER</button></form><a href=/prof-classe/{eid}/{uid}?classe={el['classe']}>Retour</a></div>")
@app.route("/dash/<int:eid>")
def dash(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if not e:c.close();return redirect("/")
 nb_e=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0];nb_p=c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?",(eid,)).fetchone()[0];total=c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0] or 0;ret=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=? AND (total-paye)>0",(eid,)).fetchone()[0];c.close()
 def btn(url,txt,col="#1a73e8"):return f"<a href='{url}'><button style='width:100%;padding:16px;margin:8px 0;font-size:18px;background:{col};color:white;border:none;border-radius:12px'>{txt}</button></a>"
 h=f"<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{{font-family:Arial}}button{{font-weight:bold}}</style><div style='text-align:center;padding:15px;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1>{logo_html(e,90)}<h2>{e['nom']}</h2><p>{role.upper()} - {safe(e,'type_ecole','Mixte')}</p><p><b>{nb_e}</b> Eleves | <b>{nb_p}</b> Profs | <b>{total} GNF</b></p>"
 if role in ["pdg","comptable"]:h+=btn(f"/eleve/{eid}?role={role}","+ INSCRIRE UN ELEVE","#2e7d32")
 if role in ["pdg","directeur"]:h+=btn(f"/profs/{eid}?role={role}","+ INSCRIRE UN PROF")
 if role in ["pdg","directeur"]:h+=f"<div style='background:#e3f2fd;padding:15px;border-radius:15px'><h3>1 - DIRECTEUR</h3>"+btn(f"/eleves/{eid}?role={role}","Voir Eleves par Classe")+btn(f"/profs/{eid}?role={role}","Voir Profs par Classe")+btn(f"/resultats/{eid}?role={role}","Resultats")+btn(f"/classement/{eid}?role={role}","🏆 Classement","#7b1fa2")+btn(f"/bulletins/{eid}?role={role}","Bulletins par Classe")+"</div>"
 if role in ["pdg","comptable"]:h+=f"<div style='background:#e8f5e9;padding:15px;border-radius:15px'><h3>2 - COMPTABLE</h3>"+btn(f"/paiements/{eid}?role={role}","Gerer Paiements Oct-Juin","#2e7d32")+btn(f"/recus/{eid}?role={role}","Recus par Classe")+btn(f"/retards/{eid}?role={role}",f"Retards ({ret})")+btn(f"/eleve/{eid}?role={role}","+ Inscrire un eleve")+"</div>"
 if role=="pdg":h+=f"<div style='background:#fff3e0;padding:15px;border-radius:15px'><h3>3 - PDG</h3>"+btn(f"/changer-logo/{eid}","🖼️ Changer le Logo","#009688")+btn(f"/inscrire-directeur/{eid}","+ Directeur","#ef6c00")+btn(f"/inscrire-comptable/{eid}","+ Comptable","#ef6c00")+btn(f"/inscrire-prof/{eid}","+ Professeur","#7b1fa2")+btn(f"/utilisateurs/{eid}","👥 Utilisateurs","#333")+btn(f"/demandes-paiement/{eid}","💰 Demandes de Paiement - VALIDER","red")+btn(f"/abonnement/{eid}","Voir Abonnement")+btn(f"/statistiques/{eid}?role=pdg","Statistiques")+"</div>"
 return h+btn(f"/parametres/{eid}/{role}","⚙️ Parametres","#333")+btn(f"/choisir-role/{eid}","Changer de Role","#666")+btn("/logout","Deconnexion","red")+"</div>"
@app.route("/eleves/<int:eid>")
def eleves_liste(eid):
 role=request.args.get("role","pdg");filtre=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,filtre+"%")).fetchall() if filtre else c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();groupes={}
 for r in rows:groupes.setdefault(r["classe"] or "Sans classe",[]).append(r)
 h=f"<div class=b><div style='text-align:center'>{logo_html(ec,80)}<h2>Eleves par Classe {ec['nom'] if ec else ''}</h2></div><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes</option>"+"".join(f"<option {'selected' if cl==filtre else ''}>{cl}</option>" for cl in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form>"
 if filtre:h+=f"<a class=btn href='/imprimer-liste/{eid}?role={role}&classe={filtre}'>⬇️ LISTE {filtre}</a>"
 for cl in sorted(groupes):
  h+=f"<h3 class=classe>📚 {cl} - {len(groupes[cl])}</h3>"
  for r in groupes[cl]:h+=f"<p><b>{r['nom']} {r['prenom']}</b> {safe(r,'matricule','-')} Paye {r['paye']}/{r['total']} <a href=/bulletin/{r['id']}>Bulletin</a></p>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/classement/<int:eid>")
def classement(eid):
 role=request.args.get("role","pdg");cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall() if cl else [];res=sorted([(el,moyenne_eleve(c,el["id"],el["classe"])) for el in els],key=lambda x:x[1],reverse=True);c.close()
 h=f"<div class=b><div style='text-align:center'>{logo_html(ec,90)}<h2>🏆 Classement</h2><h3>{ec['nom'] if ec else ''}</h3><p>IRE {safe(ec,'ire','-')} DSEE {safe(ec,'dsee','-')}</p></div><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Choisir classe</option>"+"".join(f"<option {'selected' if x==cl else ''}>{x}</option>" for x in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form>"
 if cl:
  h+=f"<h3 class=classe>{cl}</h3>"
  for i,(el,moy) in enumerate(res,1):h+=f"<p><b>{'🥇' if i==1 else '🥈' if i==2 else '🥉' if i==3 else str(i)+'eme'} {el['nom']} {el['prenom']}</b> {safe(el,'matricule','-')} {moy}/{sur_quoi(cl)}</p>"
  h+="<button onclick='window.print()' style='background:#2e7d32'>⬇️ TELECHARGER RESULTATS AVEC LOGO</button>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/paiements/<int:eid>",methods=["GET","POST"])
def paiements(eid):
 role=request.args.get("role","pdg");today=str(date.today());filtre=request.args.get("classe","");c=db()
 if request.method=="POST":
  elid=num(request.form.get("eleve"));mont=num(request.form.get("montant"))
  if elid and mont:c.execute("UPDATE eleves SET paye=paye+? WHERE id=? AND ecole=?",(mont,elid,eid));c.execute("INSERT INTO paiements(ecole,eleve,montant,date) VALUES(?,?,?,?)",(eid,elid,mont,today));c.execute("INSERT INTO paiements_mois(ecole,eleve,mois,montant,date) VALUES(?,?,?,?,?)",(eid,elid,request.form.get("mois") or "Octobre",mont,today));c.commit()
 rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,filtre+"%")).fetchall() if filtre else c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall()
 ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();tp=c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0] or 0;td=c.execute("SELECT SUM(total) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0] or 0;rj=c.execute("SELECT SUM(montant) FROM paiements WHERE ecole=? AND date=?",(eid,today)).fetchone()[0] or 0;rm=c.execute("SELECT SUM(montant) FROM paiements WHERE ecole=? AND date LIKE ?",(eid,today[:7]+"%")).fetchone()[0] or 0
 h=f"<div class=b><div style='text-align:center'>{logo_html(ec,80)}<h2>💰 Paiements par Classe / Mois</h2></div><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes</option>"+"".join(f"<option {'selected' if x==filtre else ''}>{x}</option>" for x in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form><p>Jour {rj} | Mois {rm} | Paye {tp} | Du {td} GNF</p><form method=POST><select name=eleve>"+"".join(f"<option value={r['id']}>{r['nom']} {r['prenom']} {r['classe']}</option>" for r in rows)+"</select><select name=mois>"+"".join(f"<option>{m}</option>" for m in MOIS_ANNEE)+"</select><input name=montant placeholder='Montant' required><button>ENREGISTRER</button></form>"
 groupes={}
 for r in rows:groupes.setdefault(r["classe"],[]).append(r)
 for cl in sorted(groupes):
  h+=f"<h3 class=classe>{cl}</h3>"
  for r in groupes[cl]:
   mois="".join(f"<span style='color:{'green' if (c.execute('SELECT SUM(montant) FROM paiements_mois WHERE eleve=? AND mois=?',(r['id'],m)).fetchone()[0] or 0)>0 else 'red'}'>{m[:3]}:{c.execute('SELECT SUM(montant) FROM paiements_mois WHERE eleve=? AND mois=?',(r['id'],m)).fetchone()[0] or 0} | </span>" for m in MOIS_ANNEE)
   h+=f"<p><b>{r['nom']} {r['prenom']}</b> {r['paye']}/{r['total']}<br>{mois}</p><hr>"
 c.close();return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/eleve/<int:eid>",methods=["GET","POST"])
def eleve(eid):
 role=request.args.get("role","pdg");c=db();e0=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close();opts="".join(f"<option>{x}</option>" for x in classes_pour_ecole(e0))
 if request.method=="POST":
  cl=(request.form.get("classe") or "")+(request.form.get("salle") or "");c=db();mat=gen_matricule(c,eid,e0["nom"] if e0 else "ECOLE");c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye,matricule) VALUES(?,?,?,?,?,?,?,?,?)",(eid,request.form.get("nom") or "",request.form.get("prenom") or "",cl,request.form.get("parent") or "",request.form.get("tel") or "",num(request.form.get("total")),num(request.form.get("paye")),mat));c.commit();c.close();return redirect(f"/eleves/{eid}?role={role}&classe={request.form.get('classe') or ''}")
 return render_template_string(S+f"<div class=b><h2>Inscrire eleve</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><select name=classe>{opts}</select><select name=salle><option value=''>Pas de salle</option><option value=' A1'>A1</option><option value=' A2'>A2</option><option value=' A3'>A3</option><option value=' A4'>A4</option><option value=' A5'>A5</option><option value=' SL'>SL</option><option value=' SS'>SS</option></select><input name=parent placeholder='Parent' required><input name=tel placeholder='Telephone' required><input name=total placeholder='Frais total'><input name=paye placeholder='Paye'><button>ENREGISTRER</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/profs/<int:eid>")
def profs(eid):
 role=request.args.get("role","pdg");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM profs WHERE ecole=?",(eid,)).fetchall();c.close();h=f"<div class=b>{logo_html(ec,80)}<h2>Profs par Classe</h2><a class=btn href=/inscrire-prof/{eid}>+ PROF</a>";g={}
 for p in rows:g.setdefault(safe(p,"classe","Sans classe") or "Sans classe",[]).append(p)
 for cl in sorted(g):
  h+=f"<h3 class=classe>{cl}</h3>"
  for p in g[cl]:h+=f"<p><b>{p['nom']} {safe(p,'prenom','')}</b> {safe(p,'matiere','')} <a style='color:red' href='/supprimer-prof/{p['id']}/{eid}'>SUPPRIMER</a></p>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/supprimer-prof/<int:pid>/<int:eid>")
def sup_prof(pid,eid):
 c=db();p=c.execute("SELECT * FROM profs WHERE id=?",(pid,)).fetchone()
 if p:c.execute("DELETE FROM profs WHERE id=?",(pid,));c.execute("DELETE FROM users WHERE ecole=? AND role='prof' AND nom=?",(eid,p["nom"]));c.commit()
 c.close();return redirect(f"/profs/{eid}?role=pdg")
@app.route("/resultats/<int:eid>",methods=["GET","POST"])
def resultats(eid):
 role=request.args.get("role","pdg");c=db();ev=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,num(request.form.get("eleve")),request.form.get("matiere") or "",num(request.form.get("note")),request.form.get("type_note") or "cours"));c.commit()
 ns=c.execute("SELECT notes.*,eleves.nom,eleves.prenom FROM notes JOIN eleves ON notes.eleve=eleves.id WHERE notes.ecole=?",(eid,)).fetchall();c.close()
 h=f"<div class=b><div style='text-align:center'>{logo_html(ec,90)}<h2>Resultats {ec['nom'] if ec else ''}</h2></div><form method=POST><select name=eleve>"+"".join(f"<option value={e['id']}>{e['nom']} {e['prenom']} {e['classe']}</option>" for e in ev)+"</select><input name=matiere placeholder='Matiere' required><select name=type_note><option value='cours'>Cours</option><option value='composition'>Composition</option></select><input name=note placeholder='Note'><button>ENREGISTRER</button></form><button onclick='window.print()' style='background:#2e7d32'>⬇️ TELECHARGER AVEC LOGO</button><table><tr><th>Eleve</th><th>Matiere</th><th>Type</th><th>Note</th></tr>"+"".join(f"<tr><td>{n['nom']} {n['prenom']}</td><td>{n['matiere']}</td><td>{safe(n,'type_note','cours')}</td><td>{n['note']}</td></tr>" for n in ns)+f"</table><a href=/dash/{eid}?role={role}>Retour</a></div>"
 return render_template_string(S+h)
def bulletin_html(c,el,ec,sem="1ER SEMESTRE"):
 lignes,tc,tco,tcp,tm,mg=calcul_bulletin(c,el["id"],el["classe"]);rang,tot=rang_eleve(c,el["ecole"],el["id"],el["classe"]);annee=f"{date.today().year-1}-{date.today().year}" if date.today().month<10 else f"{date.today().year}-{date.today().year+1}"
 rows="".join(f"<tr><td>{i}</td><td>{m}</td><td>{cf}</td><td>{mc:.2f}</td><td>{mp:.2f}</td><td>{moy:.2f}</td></tr>" for i,(m,cf,mc,mp,moy) in enumerate(lignes,1))
 return f"<div style='border:1px solid #000;padding:12px;margin-bottom:20px;background:#fff'><div style='text-align:center'>{logo_html(ec,90)}<p>REPUBLIQUE DE GUINEE<br>TRAVAIL - JUSTICE - SOLIDARITE</p><p>IRE/DPE {safe(ec,'ire','-')} DSEE {safe(ec,'dsee','-')} TEL {ec['tel'] if ec else ''}</p><h3>{ec['nom'] if ec else ''}</h3><p>{annee}</p><h3 style='background:#eee;padding:6px'>BULLETIN {sem}</h3></div><p><b>Matricule</b> {safe(el,'matricule','-')} <b>{el['prenom']} {el['nom']}</b> {el['classe']}</p><table><tr><th>N°</th><th>Matieres</th><th>Coef</th><th>Cours</th><th>Compo</th><th>Moyenne</th></tr>{rows}<tr><td></td><td><b>TOTAL</b></td><td><b>{tc}</b></td><td><b>{tco:.2f}</b></td><td><b>{tcp:.2f}</b></td><td><b>{tm:.2f}</b></td></tr></table><p><b>MOYENNE {mg:.2f}/{sur_quoi(el['classe'])} RANG {rang}/{tot} MENTION {mention(mg)}</b></p><p>Directeur des Etudes ______ Prof Principal ______</p></div>"
@app.route("/bulletin/<int:eid>")
def bulletin(eid):
 c=db();el=c.execute("SELECT * FROM eleves WHERE id=?",(eid,)).fetchone()
 if not el:c.close();return redirect("/liste")
 ec=c.execute("SELECT * FROM ecoles WHERE id=?",(el["ecole"],)).fetchone();sem=request.args.get("semestre","1ER SEMESTRE");html=bulletin_html(c,el,ec,sem);c.close()
 return render_template_string(S+f"<div class=b><a class=btn href='/bulletin/{eid}?semestre=1ER SEMESTRE'>1ER SEMESTRE</a><a class=btn style='background:#ef6c00' href='/bulletin/{eid}?semestre=2EME SEMESTRE'>2EME SEMESTRE</a>{html}<button onclick='window.print()' style='background:#2e7d32'>⬇️ TELECHARGER BULLETIN</button><a href=/dash/{el['ecole']}>Retour</a></div>")
@app.route("/bulletins/<int:eid>")
def bulletins(eid):
 role=request.args.get("role","pdg");cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall() if cl else [];c.close()
 h=f"<div class=b>{logo_html(ec,80)}<h2>Bulletins par Classe</h2><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Choisir</option>"+"".join(f"<option {'selected' if x==cl else ''}>{x}</option>" for x in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form>"
 if cl:h+=f"<h3 class=classe>{cl} {len(els)}</h3><a class=btn style='background:#2e7d32' href='/imprimer-bulletins/{eid}?role={role}&classe={cl}'>⬇️ TOUS LES BULLETINS</a>"+"".join(f"<p>{el['nom']} {el['prenom']} <a href=/bulletin/{el['id']}>Bulletin</a></p>" for el in els)
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/imprimer-bulletins/<int:eid>")
def imp_bulletins(eid):
 cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall() if cl else []
 html=f"<meta name='viewport' content='width=device-width,initial-scale=1'><style>@media print{{.no-print{{display:none}}}}.page{{page-break-after:always}}</style><div class='no-print'><button onclick='window.print()' style='width:100%;padding:18px;background:#2e7d32;color:white'>⬇️ TOUS LES BULLETINS {cl}</button></div>"+"".join(f"<div class='page'>{bulletin_html(c,el,ec)}</div>" for el in els);c.close();return html
@app.route("/imprimer-liste/<int:eid>")
def imp_liste(eid):
 cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall() if cl else [];c.close()
 return f"<meta name='viewport' content='width=device-width,initial-scale=1'><style>table{{width:100%;border-collapse:collapse}}td,th{{border:1px solid #000;padding:10px}}@media print{{.no-print{{display:none}}}}</style><div class='no-print'><button onclick='window.print()' style='width:100%;padding:18px;background:#1976d2;color:white'>⬇️ LISTE {cl}</button></div><div style='text-align:center'>{logo_html(ec,90)}<h2>LISTE DES ELEVES</h2><h3>{ec['nom'] if ec else ''} {cl}</h3></div><table><tr><th>N°</th><th>Matricule</th><th>Nom</th><th>Prenom</th><th>Parent</th><th>Tel</th><th>Paye/Total</th></tr>"+"".join(f"<tr><td>{i}</td><td>{safe(el,'matricule','-')}</td><td>{el['nom']}</td><td>{el['prenom']}</td><td>{el['parent']}</td><td>{el['tel']}</td><td>{el['paye']}/{el['total']}</td></tr>" for i,el in enumerate(els,1))+"</table>"
@app.route("/recus/<int:eid>")
def recus(eid):
 role=request.args.get("role","pdg");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND paye>0",(eid,)).fetchall();c.close();h=f"<div class=b>{logo_html(ec,80)}<h2>Recus</h2>"
 for r in rows:h+=f"<p>{logo_html(ec,40)} {r['nom']} {r['prenom']} {r['classe']} Paye {r['paye']}/{r['total']} GNF</p><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/retards/<int:eid>")
def retards(eid):
 role=request.args.get("role","pdg");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();h=f"<div class=b>{logo_html(ec,80)}<h2>Retards</h2>"
 for e in rows:
  reste=(e["total"] or 0)-(e["paye"] or 0)
  if reste>0:h+=f"<p>{e['nom']} {e['prenom']} {e['classe']} Reste {reste} GNF</p><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/statistiques/<int:eid>")
def stats(eid):
 c=db();nb=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0];np=c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?",(eid,)).fetchone()[0];tot=c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0] or 0;c.close()
 return render_template_string(S+f"<div class=b><h2>Statistiques</h2><p>Eleves {nb}</p><p>Profs {np}</p><p>Total {tot} GNF</p><a href='/dash/{eid}?role=pdg'>Retour</a></div>")
@app.route("/supprimer_ecole/<int:eid>",methods=["GET","POST"])
def sup_ecole(eid):
 if request.method=="POST":
  if request.form.get("code")=="PDG271108":
   c=db()
   for t in ["ecoles","eleves","profs","notes"]:c.execute(f"DELETE FROM {t} WHERE {'id' if t=='ecoles' else 'ecole'}=?",(eid,))
   c.commit();c.close();return redirect("/liste")
  return render_template_string(S+"<div class=b><h2>Code faux</h2><a href=/liste>Retour</a></div>")
 return render_template_string(S+"<div class=b><h2>Supprimer ecole ?</h2><form method=POST><input type=password name=code placeholder='CODE FONDATEUR' required><button>SUPPRIMER</button></form><a href=/liste>Annuler</a></div>")
@app.route("/abonnement/<int:eid>")
def abonnement(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close()
 def box(titre,desc,mois,annee,col):
  return f"<div style='border:2px solid {col};padding:20px;border-radius:15px;margin:10px'><h3>{titre}</h3><p>{desc}</p><h2>{mois} GNF / mois</h2><p>{annee} GNF / annee</p><a href='/payer/{eid}/{mois.replace('.','')}'><button style='padding:18px;width:100%;background:{col};color:white;border:none;border-radius:12px;font-size:19px;font-weight:bold;margin:5px 0'>PAYER {mois} GNF</button></a><a href='/payer/{eid}/{annee.replace('.','')}'><button style='padding:18px;width:100%;background:{col};color:white;border:none;border-radius:12px;font-size:19px;font-weight:bold;margin:5px 0'>PAYER L'ANNEE {annee} GNF</button></a></div>"
 return f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1><h2>Payer Abonnement</h2><p>Ecole : {e['nom'] if e else ''}</p>"+box("🏫 PETITE ECOLE","1 cycle","150.000","1.200.000","#2e7d32")+box("🏫🏫 ECOLE MOYENNE","2 cycles","250.000","2.000.000","#1976d2")+box("🎓 GRANDE ECOLE","Primaire + College + Lycee","350.000","2.800.000","#ef6c00")+f"<a href='/dash/{eid}?role=pdg'><button style='padding:18px;width:100%;background:#666;color:white;border:none;border-radius:12px;font-size:19px'>Retour a mon ecole</button></a></div>"
@app.route("/payer/<int:eid>/<int:montant>",methods=["GET","POST"])
def payer(eid,montant):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":
  c.execute("INSERT INTO demandes_paiement(ecole,nom_ecole,montant,code,tel_envoyeur,statut,date) VALUES(?,?,?,?,?,?,?)",(eid,e['nom'] if e else '',montant,request.form.get("code") or "",request.form.get("tel") or "",'en_attente',str(date.today())));c.commit();c.close();return f"<div style='text-align:center;padding:30px;font-family:Arial'><h2>✅ Demande envoyee</h2><a href='/dash/{eid}?role=pdg'>Retour a mon ecole</a></div>"
 c.close();return f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h2>Payer {montant} GNF</h2><div style='background:#fff3e0;padding:20px;border-radius:15px;text-align:left'><p>Orange Money <b style='font-size:22px'>623 96 27 90</b><br>KAIRABA KABA<br>{montant} GNF</p></div><form method=POST><input name=tel placeholder='Ton numero' required style='width:100%;padding:16px;margin:8px 0;box-sizing:border-box'><input name=code placeholder='Code Orange Money' required style='width:100%;padding:16px;margin:8px 0;box-sizing:border-box'><button style='padding:18px;width:100%;background:#2e7d32;color:white;border:none;border-radius:12px;font-size:19px;font-weight:bold'>J'AI PAYE</button></form><a href='/abonnement/{eid}'>Retour aux prix</a></div>"
@app.route("/demandes-paiement/<int:eid>")
def demandes(eid):
 c=db();rows=c.execute("SELECT demandes_paiement.*,ecoles.tel as tel_ecole,ecoles.directeur as nom_directeur FROM demandes_paiement LEFT JOIN ecoles ON demandes_paiement.ecole=ecoles.id WHERE demandes_paiement.statut='en_attente' ORDER BY demandes_paiement.id DESC").fetchall();c.close();h="<div style='padding:15px;font-family:Arial;max-width:600px;margin:auto'><h2>Demandes de Paiement PDG</h2><p>Verifie Orange Money 623 96 27 90 avant valider</p>"
 if not rows:h+="<p>Aucune demande</p>"
 for r in rows:h+=f"<div style='border:2px solid orange;padding:15px;border-radius:12px;margin:10px 0'><p><b>{r['nom_ecole']}</b><br>{r['nom_directeur']} {r['tel_ecole']}<br>Envoyeur {r['tel_envoyeur']}<br>{r['montant']} GNF Code {r['code']} {r['date']}</p><a href='/valider-paiement/{r['id']}/{eid}'><button style='padding:16px;background:green;color:white;width:48%'>✅ VALIDER</button></a> <a href='/refuser-paiement/{r['id']}/{eid}'><button style='padding:16px;background:red;color:white;width:48%'>❌ REFUSER</button></a><br><a href='tel:{r['tel_envoyeur']}'><button style='padding:16px;background:#1976d2;color:white;width:100%'>📞 APPELER</button></a></div>"
 return h+f"<a href='/dash/{eid}?role=pdg'>Retour</a></div>"
@app.route("/valider-paiement/<int:did>/<int:eid>")
def valider(did,eid):
 c=db();c.execute("UPDATE demandes_paiement SET statut='valide' WHERE id=?",(did,));c.commit();c.close();return f"<div style='text-align:center;padding:30px'><h2>✅ Valide</h2><a href='/demandes-paiement/{eid}'>Retour</a></div>"
@app.route("/refuser-paiement/<int:did>/<int:eid>")
def refuser(did,eid):
 c=db();c.execute("UPDATE demandes_paiement SET statut='refuse' WHERE id=?",(did,));c.commit();c.close();return f"<div style='text-align:center;padding:30px'><h2>❌ Refuse</h2><a href='/demandes-paiement/{eid}'>Retour</a></div>"
if __name__=="__main__":
 app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))