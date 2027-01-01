import os, random, base64, sqlite3, re
from flask import Flask, request, redirect, render_template_string
from datetime import date
app=Flask(__name__);app.secret_key="mon-ecole-secret-123"
def db():
 c=sqlite3.connect("ecole.db");c.row_factory=sqlite3.Row;return c
def init():
 c=db()
 c.execute("CREATE TABLE IF NOT EXISTS ecoles(id INTEGER PRIMARY KEY,nom TEXT,directeur TEXT,tel TEXT,ville TEXT,mdp TEXT,type_ecole TEXT DEFAULT 'Mixte',email TEXT DEFAULT '',logo TEXT DEFAULT '',ire TEXT DEFAULT '',dsee TEXT DEFAULT '',pdg_identifiant TEXT DEFAULT '',code_ecole TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS eleves(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,classe TEXT,parent TEXT,tel TEXT,total INTEGER,paye INTEGER,matricule TEXT DEFAULT '',mdp TEXT DEFAULT '1234')")
 c.execute("CREATE TABLE IF NOT EXISTS profs(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,matiere TEXT,tel TEXT,classe TEXT,cycle TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,matiere TEXT,note REAL,type_note TEXT DEFAULT 'cours')")
 c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,tel TEXT,role TEXT,identifiant TEXT,mdp TEXT,prof_classe TEXT DEFAULT '',prof_matiere TEXT DEFAULT '',prof_cycle TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS abonnements(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS abonnements_mois(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,mois TEXT,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS demandes_paiement(id INTEGER PRIMARY KEY,ecole INTEGER,nom_ecole TEXT,montant INTEGER,code TEXT,tel_envoyeur TEXT,statut TEXT,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS archives(id INTEGER PRIMARY KEY,ecole INTEGER,annee TEXT,titre TEXT,contenu TEXT,date TEXT)")
 for s in ["ALTER TABLE eleves ADD COLUMN matricule TEXT DEFAULT ''","ALTER TABLE eleves ADD COLUMN mdp TEXT DEFAULT '1234'","ALTER TABLE ecoles ADD COLUMN type_ecole TEXT DEFAULT 'Mixte'","ALTER TABLE ecoles ADD COLUMN email TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN logo TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN ire TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN dsee TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN pdg_identifiant TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN code_ecole TEXT DEFAULT ''","ALTER TABLE notes ADD COLUMN type_note TEXT DEFAULT 'cours'","ALTER TABLE users ADD COLUMN prof_classe TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_matiere TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN prenom TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN tel TEXT DEFAULT ''"]:
  try:c.execute(s)
  except:pass
 c.commit();c.close()
init()
S="<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{font-family:Arial;padding:12px;background:#f5f5f5;font-size:18px;margin:0}.b{background:#fff;padding:20px;border-radius:14px;max-width:600px;margin:auto}input,select,textarea{width:100%;padding:16px;margin:8px 0;border:2px solid #999;border-radius:10px;font-size:18px;box-sizing:border-box;color:#000;background:#fff}input::placeholder,textarea::placeholder{color:#333;opacity:1;font-weight:bold}label{font-weight:bold;display:block;margin-top:10px}button,.btn{display:block;width:100%;padding:18px;margin:10px 0;background:#1a73e8;color:#fff;border:none;border-radius:12px;text-align:center;text-decoration:none;font-size:19px;font-weight:bold;box-sizing:border-box}table{width:100%;border-collapse:collapse}td,th{border:1px solid #ddd;padding:10px}h3.classe{background:#1a73e8;color:#fff;padding:14px;border-radius:10px}@media print{.barre{display:none}}</style>"
def num(v):
 try:return int(float(str(v or 0).replace(" ","")))
 except:return 0
def gen_identifiant(nom):
 b="".join(x for x in (nom or "USER").upper() if x.isalpha())[:6] or "USER";return f"{b}-{random.randint(1000,9999)}"
def gen_pdg(nom):
 b="".join(x for x in (nom or "ECOLE").upper() if x.isalpha())[:6] or "ECOLE";return f"PDG-{b}-{random.randint(1000,9999)}"
def gen_matricule(c,eid,nom):
 b="".join(x for x in (nom or "ECOLE").upper() if x.isalpha())[:4] or "ECOLE";n=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0]+1;return f"{b}-{date.today().year}-{n:03d}"
def safe(r,k,d=""):
 try:return r[k] if r and k in r.keys() and r[k] is not None else d
 except:return d
def code_ecole_de(e):return safe(e,"code_ecole","") or (e["mdp"] if e else "1234") or "1234"
def logo_data_url():
 f=request.files.get("logo_file")
 if f and f.filename:
  try:
   data=f.read()[:500000];ext="png" if ".png" in f.filename.lower() else "webp" if ".webp" in f.filename.lower() else "jpeg";return f"data:image/{ext};base64,"+base64.b64encode(data).decode()
  except:return ""
 return ""
def logo_html(ec,z=80):return f"<img src='{safe(ec,'logo','')}' style='width:{z}px;height:{z}px;object-fit:contain;border-radius:10px'>" if ec and safe(ec,'logo','') else ""
PRIMAIRE=["Petite Section","Moyenne Section","Grande Section","1ere Annee","2eme Annee","3eme Annee","4eme Annee","5eme Annee","6eme Annee"]
COLLEGE=["7eme","8eme","9eme","10eme"];LYCEE=["11eme","12eme","Terminale"];CLASSES=PRIMAIRE+COLLEGE+LYCEE
MOIS_ANNEE=["Octobre","Novembre","Decembre","Janvier","Fevrier","Mars","Avril","Mai","Juin"]
SALLE="<option value=''>Pas de salle</option><option value=' A1'>A1</option><option value=' A2'>A2</option><option value=' A3'>A3</option><option value=' SE'>SE</option><option value=' SM'>SM</option><option value=' SS'>SS</option>"
MATIERES="<option>Toutes matieres</option><option>Francais</option><option>Maths</option><option>Physique</option><option>Chimie</option><option>Biologie</option><option>Geologie</option><option>Philosophie</option><option>Anglais</option><option>Economie</option><option>Histoire</option><option>Geographie</option><option>ECM</option><option>EPS</option>"
TITRES={"directeur_primaire":"Directeur du Primaire","directeur_college":"Directeur du College","principal":"Principal","censeur":"Censeur","proviseur":"Proviseur","directeur":"Directeur","comptable":"Comptable","prof":"Professeur","pdg":"PDG / Fondateur"}
CHEFS=["directeur_primaire","directeur_college","principal","censeur","proviseur","directeur"]
def chefs_pour_ecole(e):
 t=safe(e,"type_ecole","Mixte") or "Mixte"
 if t=="Primaire":return ["directeur_primaire"]
 if t=="Primaire-College":return ["directeur_primaire","directeur_college","principal"]
 return ["directeur_primaire","directeur_college","censeur","proviseur"]
def classes_pour_ecole(e):
 t=safe(e,"type_ecole","Mixte") or "Mixte"
 if t=="Primaire":return PRIMAIRE
 if t=="Primaire-College":return PRIMAIRE+COLLEGE
 return CLASSES
def scope_classes(e,role):
 if role=="directeur_primaire":return PRIMAIRE
 if role in ["directeur_college","principal"]:return COLLEGE
 if role=="censeur":return LYCEE
 if role=="proviseur":return COLLEGE+LYCEE
 return classes_pour_ecole(e)
def classe_base(cl):
 if not cl:return ""
 for s in [" A1"," A2"," A3"," SE"," SM"," SS"," A"," B"]:
  if cl.endswith(s):return cl[:-len(s)]
 return cl
def dans_scope(cl,classes):return classe_base(cl) in classes
def est_primaire(cl):return classe_base(cl) in PRIMAIRE
def sur_quoi(cl):return "10" if est_primaire(cl) else "20"
def matieres_classe(cl):
 b=classe_base(cl)
 if b in ["Petite Section","Moyenne Section","Grande Section"]:return ["Logico Maths","Langage","Ecriture","Coloriage","Recitation/Chant","Exercice Sensoriel","Devoir"]
 if b in ["1ere Annee","2eme Annee"]:return ["Lecture","Langage","Exercice Sensoriel","Calcul","Recitation/Chant","Dessin","Ecriture"]
 if b in ["3eme Annee","4eme Annee"]:return ["Lecture","Langage","Calcul","Recitation/Chant","Dessin","Ecriture","Geographie","Histoire","Science d'Observation","Redaction","Dictee"]
 if b in ["5eme Annee","6eme Annee"]:return ["Lecture","Langage","Calcul","Recitation/Chant","Dessin","Ecriture","Geographie","Histoire","Science d'Observation","Redaction","Dictee","ECM","EPS"]
 if b in COLLEGE:return ["Francais","Maths","Physique","Chimie","Biologie","Histoire","Geographie","Anglais","ECM","EPS"]
 if (cl or "").endswith(" SS"):return ["Francais","Philosophie","Histoire","Geographie","Anglais","Maths","Economie","EPS"]
 return ["Maths","Physique","Chimie","Biologie","Geologie","Francais","Philosophie","Anglais","Economie","EPS"]
COEF={"SE":{"maths":3,"physique":3,"chimie":3,"biologie":4,"geologie":1,"francais":3,"philosophie":2,"anglais":2,"economie":2},"SM":{"maths":4,"physique":3,"chimie":3,"biologie":3,"geologie":1,"francais":3,"philosophie":2,"anglais":2,"economie":2},"SS":{"francais":4,"philosophie":3,"anglais":3,"maths":2,"histoire":2,"geographie":2,"economie":2}}
def coef_matiere(m,cl=""):
 mat=(m or "").lower().strip().replace("é","e").replace("è","e")
 if mat=="math":mat="maths"
 for serie in ["SE","SM","SS"]:
  if (cl or "").endswith(" "+serie) and classe_base(cl) in LYCEE:return COEF[serie].get(mat,1)
 return 2 if mat in ["maths","calcul","dictee"] else 1
def mention(m):return "Excellent" if m>=16 else "Tres Bien" if m>=14 else "Bien" if m>=12 else "Assez Bien" if m>=10 else "Passable" if m>=8 else "Insuffisant"
def calcul_bulletin(c,elid,cl):
 mats={}
 for n in c.execute("SELECT * FROM notes WHERE eleve=?",(elid,)).fetchall():mats.setdefault(n["matiere"],[]).append(n)
 lignes=[];tc=tco=tcp=tm=0
 for m,ns in mats.items():
  cours=[x["note"] for x in ns if safe(x,"type_note","cours")=="cours"];compo=[x["note"] for x in ns if safe(x,"type_note","")=="composition"]
  mc=round(sum(cours)/len(cours),2) if cours else 0;mp=round(sum(compo)/len(compo),2) if compo else 0;moy=round((mc+mp)/2,2) if cours and compo else mc if cours else mp;cf=coef_matiere(m,cl);tc+=cf;tco+=mc;tcp+=mp;tm+=moy*cf;lignes.append((m,cf,mc,mp,moy))
 return lignes,tc,tco,tcp,tm,round(tm/tc,2) if tc else 0
def moyenne_eleve(c,i,cl):return calcul_bulletin(c,i,cl)[5]
def rang_eleve(c,eid,elid,cl):
 sc=sorted([(e["id"],calcul_bulletin(c,e["id"],e["classe"])[5]) for e in c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?",(eid,cl)).fetchall()],key=lambda x:x[1],reverse=True)
 for i,(x,_) in enumerate(sc,1):
  if x==elid:return i,len(sc)
 return 0,len(sc)
@app.after_request
def barre_haut(r):
 try:
  if "text/html" not in r.content_type:return r
  h=r.get_data(as_text=True);m=re.search(r"/(?:dash|dash-prof|eleves|eleves-masse|profs|resultats|classement|bulletins|abonnements|recus|retards|eleve|utilisateurs|parametres|choisir-role|login-role|inscrire-prof|inscrire-comptable|inscrire-role|statistiques|abonnement|changer-logo|identifiant-pdg|archives)/(\d+)",request.path)
  if m:
   eid=m.group(1);h=f"<div class='barre' style='position:sticky;top:0;z-index:999;background:#122350;padding:10px;display:flex;gap:10px;font-family:Arial'><a href='javascript:history.back()' style='flex:1;background:#0096a0;color:#fff;padding:14px;border-radius:12px;text-align:center;font-weight:bold;text-decoration:none'>&lt; Retour</a><a href='/choisir-role/{eid}' style='flex:2;background:#0096a0;color:#fff;padding:14px;border-radius:12px;text-align:center;font-weight:bold;text-decoration:none'>Changer d'utilisateur</a><a href='/cloturer/{eid}' style='flex:2;background:#c0392b;color:#fff;padding:14px;border-radius:12px;text-align:center;font-weight:bold;text-decoration:none'>Clôturer l'année</a></div>"+h

  r.set_data(h)
 except:pass
 return r
@app.errorhandler(404)
def nf(e):return f"<div style='text-align:center;padding:30px'><h2>Page introuvable</h2><p>{request.path}</p><a href='/liste'>Retour</a></div>",404
@app.route("/")
def home():return "<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:25px;font-family:Arial;max-width:500px;margin:auto'><h1 style='color:#1a237e;font-size:38px'>🎓 KABA EDU</h1><p>L'ecole connectee</p><h2>Bienvenue sur KABA EDU</h2><a href='/inscrire-ecole'><button style='padding:20px;background:#2e7d32;color:#fff;border:none;border-radius:14px;font-size:20px;font-weight:bold;width:100%;margin:8px 0'>Commencer Gratuitement</button></a><a href='/liste'><button style='padding:20px;background:#1976d2;color:#fff;border:none;border-radius:14px;font-size:20px;font-weight:bold;width:100%'>Se Connecter - Ecole</button></a></div>"
@app.route("/inscrire-ecole",methods=["GET","POST"])
def inscrire_ecole():
 if request.method=="POST":
  ident=(request.form.get("pdg_identifiant") or "").strip().upper() or gen_pdg(request.form.get("nom"));c=db();cur=c.execute("INSERT INTO ecoles(nom,directeur,tel,ville,mdp,type_ecole,email,logo,ire,dsee,pdg_identifiant,code_ecole) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(request.form.get("nom") or "",request.form.get("directeur") or "",request.form.get("tel") or "",request.form.get("ville") or "",request.form.get("mdp") or "1234",request.form.get("type_ecole") or "Mixte",request.form.get("email") or "",logo_data_url(),request.form.get("ire") or "",request.form.get("dsee") or "",ident,request.form.get("code_ecole") or "1234"));eid=cur.lastrowid;c.commit();c.close();return redirect(f"/identifiant-pdg/{eid}")
 return render_template_string(S+"<div class=b><h2>Creer mon ecole</h2><form method=POST enctype='multipart/form-data'><label>Nom ecole</label><input name=nom placeholder='Nom ecole' required><label>Fondateur / PDG</label><input name=directeur placeholder='Fondateur / PDG' required><label>Identifiant PDG</label><input name=pdg_identifiant placeholder='ex PDG-KABA' required><label>Mot de passe PRIVE Fondateur</label><input type=password name=mdp placeholder='Mot de passe PRIVE' required><label>Code ecole personnel</label><input name=code_ecole placeholder='Code ecole' required><label>Telephone</label><input name=tel placeholder='Telephone' required><label>Ville</label><input name=ville placeholder='Ville'><label>Email</label><input name=email placeholder='Email'><label>Logo</label><input type=file name=logo_file accept='image/*'><label>IRE/DPE</label><input name=ire placeholder='IRE/DPE'><label>DSEE</label><input name=dsee placeholder='DSEE'><label>Type ecole</label><select name=type_ecole><option value='Primaire'>Primaire</option><option value='Primaire-College'>Primaire + College</option><option value='Mixte' selected>Primaire + College + Lycee</option></select><button>CREER MON ECOLE</button></form></div>")
@app.route("/identifiant-pdg/<int:eid>",methods=["GET","POST"])
def ident_pdg(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if not e:c.close();return redirect("/")
 if request.method=="POST":
  ident=(request.form.get("pdg_identifiant") or "").strip().upper();mdp=request.form.get("mdp") or "";code=request.form.get("code_ecole") or code_ecole_de(e)
  if request.form.get("ancien")!=(e["mdp"] or "1234"):msg="<p style='color:red'>Ancien mot de passe prive faux</p>"
  elif not ident or (mdp and (len(mdp)<4 or mdp!=request.form.get("mdp2"))):msg="<p style='color:red'>Erreur</p>"
  else:c.execute("UPDATE ecoles SET pdg_identifiant=?,mdp=?,code_ecole=? WHERE id=?",(ident,mdp or e["mdp"],code,eid));c.commit();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg="<p style='color:green'>✅ Enregistre</p>"
 if not safe(e,"pdg_identifiant",""):c.execute("UPDATE ecoles SET pdg_identifiant=? WHERE id=?",(gen_pdg(e["nom"]),eid));c.commit();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 c.close();return render_template_string(S+f"<div class=b><h2>💼 Compte Fondateur PRIVE</h2><p>{e['directeur']} - {e['nom']}</p><h1 style='text-align:center;color:#ef6c00'>{safe(e,'pdg_identifiant','')}</h1><p>Code ecole personnel : <b>{code_ecole_de(e)}</b></p>{msg}<form method=POST><label>Identifiant PDG</label><input name=pdg_identifiant value='{safe(e,'pdg_identifiant','')}' required><label>Code ecole</label><input name=code_ecole value='{code_ecole_de(e)}'><label>Ancien mot de passe PRIVE</label><input type=password name=ancien required><label>Nouveau prive (vide=garder)</label><input type=password name=mdp><label>Confirmer nouveau prive</label><input type=password name=mdp2><button>ENREGISTRER</button></form><a class=btn href=/connexion/{eid}>ENTRER</a><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/changer-logo/<int:eid>",methods=["GET","POST"])
def changer_logo(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":
  logo=logo_data_url()
  if logo:c.execute("UPDATE ecoles SET logo=? WHERE id=?",(logo,eid));c.commit()
  c.close();return redirect(f"/dash/{eid}?role=pdg")
 c.close();return render_template_string(S+f"<div class=b><h2>Logo</h2>{logo_html(e,100)}<form method=POST enctype='multipart/form-data'><label>Choisir logo</label><input type=file name=logo_file accept='image/*' required><button>CHANGER</button></form></div>")
@app.route("/liste")
def liste():
 c=db();rows=c.execute("SELECT * FROM ecoles").fetchall();c.close();h="<div class=b><h2>Mes Ecoles</h2>"
 for r in rows:h+=f"<p>{logo_html(r,60)} <b>{r['nom']}</b></p><a class=btn href=/connexion/{r['id']}>ENTRER</a><a class=btn style='background:#e53935' href=/supprimer_ecole/{r['id']}>SUPPRIMER</a><hr>"
 return render_template_string(S+h+"<a class=btn style='background:#2e7d32' href=/inscrire-ecole>NOUVELLE ECOLE</a></div>")
@app.route("/logout")
def logout():return redirect("/")
@app.route("/connexion/<int:eid>",methods=["GET","POST"])
def connexion(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if not e:c.close();return redirect("/liste")
 if request.method=="POST":
  if (request.form.get("mdp") or "")==code_ecole_de(e):c.close();return redirect(f"/choisir-role/{eid}")
  msg="<p style='color:red'>Code ecole faux</p>"
 lh=logo_html(e,90);c.close();return render_template_string(S+f"<div class=b><h2>{lh}<br>{e['nom']}</h2>{msg}<form method=POST><label>Code de l'ecole</label><input type=password name=mdp placeholder='Code de l ecole' required><button>ENTRER</button></form><a class=btn style='background:#ef6c00' href=/oublie-mdp-ecole/{eid}>Mot de passe oublie ?</a><a href=/liste>Retour</a></div>")
@app.route("/oublie-mdp-ecole/<int:eid>",methods=["GET","POST"])
def oublie(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  if request.form.get("code")!="PDG271108":msg="<p style='color:red'>Code faux, appelle le PDG : 623 96 27 90</p>"
  elif len(request.form.get("mdp1") or "")<4 or request.form.get("mdp1")!=request.form.get("mdp2"):msg="<p style='color:red'>Erreur</p>"
  elif request.form.get("quoi")=="ecole":c.execute("UPDATE ecoles SET code_ecole=? WHERE id=?",(request.form.get("mdp1"),eid));c.commit();c.close();return redirect(f"/connexion/{eid}")
  else:c.execute("UPDATE ecoles SET mdp=? WHERE id=?",(request.form.get("mdp1"),eid));c.commit();c.close();return redirect(f"/connexion/{eid}")
 c.close();return render_template_string(S+f"<div class=b><h2>Mot de passe oublie</h2><p>{e['nom'] if e else ''}</p><p>Appelle le PDG au <b>623 96 27 90</b></p>{msg}<form method=POST><label>Quoi changer</label><select name=quoi><option value='pdg'>Mot de passe PRIVE Fondateur</option><option value='ecole'>Code ecole personnel</option></select><label>Code donne par le PDG</label><input name=code required><label>Nouveau</label><input type=password name=mdp1 required><label>Confirmer</label><input type=password name=mdp2 required><button>REINITIALISER</button></form><a href=/connexion/{eid}>Retour</a></div>")
@app.route("/parametres/<int:eid>/<role>",methods=["GET","POST"])
def parametres(eid,role):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  p1=request.form.get("mdp1") or ""
  if role=="pdg" and request.form.get("ancien")==(e["mdp"] or "1234"):
   ident=(request.form.get("pdg_identifiant") or "").strip().upper() or safe(e,"pdg_identifiant","");code=request.form.get("code_ecole") or code_ecole_de(e)
   if p1 and (len(p1)<4 or p1!=request.form.get("mdp2")):msg="<p style='color:red'>Erreur</p>"
   else:c.execute("UPDATE ecoles SET pdg_identifiant=?,mdp=?,code_ecole=? WHERE id=?",(ident,p1 or e["mdp"],code,eid));c.commit();c.close();return redirect(f"/identifiant-pdg/{eid}")
  u=c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?",(eid,role,(request.form.get("identifiant") or "").strip().upper())).fetchone() if role!="pdg" else None
  if u and request.form.get("ancien")==(u["mdp"] or "") and len(p1)>=4 and p1==request.form.get("mdp2"):c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,u["id"]));c.commit();c.close();return redirect(f"/dash/{eid}?role={role}")
  if not msg:msg="<p style='color:red'>Erreur</p>"
 c.close()
 if role=="pdg":return render_template_string(S+f"<div class=b><h2>⚙️ Parametres Fondateur</h2><p>Identifiant : <b>{safe(e,'pdg_identifiant','')}</b><br>Code ecole : <b>{code_ecole_de(e)}</b></p>{msg}<form method=POST><label>Identifiant PDG</label><input name=pdg_identifiant value='{safe(e,'pdg_identifiant','')}'><label>Code ecole personnel</label><input name=code_ecole value='{code_ecole_de(e)}'><label>Ancien mot de passe PRIVE</label><input type=password name=ancien required><label>Nouveau prive (vide=garder)</label><input type=password name=mdp1><label>Confirmer</label><input type=password name=mdp2><button>CHANGER</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
 return render_template_string(S+f"<div class=b><h2>Parametres {TITRES.get(role,role)}</h2>{msg}<form method=POST><label>Identifiant</label><input name=identifiant required><label>Ancien mot de passe</label><input type=password name=ancien required><label>Nouveau mot de passe</label><input type=password name=mdp1 required><label>Confirmer</label><input type=password name=mdp2 required><button>CHANGER</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/choisir-role/<int:eid>")
def choisir(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close()
 if not e:return redirect("/liste")
 roles=[(r,"👨‍🏫 "+TITRES[r].upper(),"#1976d2") for r in chefs_pour_ecole(e)]+[("comptable","🧮 COMPTABLE","#2e7d32"),("prof","📚 PROFESSEUR","#7b1fa2"),("pdg","💼 PDG / FONDATEUR","#ef6c00")]
 return f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1>{logo_html(e,80)}<h2>{e['nom']}</h2><p>Qui es-tu ?</p>"+"".join(f"<a href='/login-role/{eid}/{r}'><button style='padding:20px;width:100%;background:{col};color:#fff;border:none;border-radius:14px;font-size:20px;font-weight:bold;margin:10px 0'>{t}</button></a>" for r,t,col in roles)+"</div>"
@app.route("/login-role/<int:eid>/<role>",methods=["GET","POST"])
def login_role(eid,role):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  ident=(request.form.get("identifiant") or "").strip().upper()
  if role=="pdg":
   vrai=safe(e,"pdg_identifiant","")
   if vrai and ident==vrai.upper() and (request.form.get("mdp") or "")==(e["mdp"] or "1234"):c.close();return redirect(f"/dash/{eid}?role=pdg")
  u=c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?",(eid,role,ident)).fetchone() if role!="pdg" else None
  if u and not u["mdp"]:c.close();return redirect(f"/creer-mdp/{u['id']}")
  if u and u["mdp"]==(request.form.get("mdp") or ""):c.close();return redirect(f"/dash-prof/{eid}/{u['id']}") if role=="prof" else redirect(f"/dash/{eid}?role={role}")
  msg="<p style='color:red'>Identifiant ou mot de passe faux</p>"
 c.close();titre="FONDATEUR - mot de passe prive" if role=="pdg" else TITRES.get(role,role).upper();return render_template_string(S+f"<div class=b><h2>{titre}</h2>{msg}<form method=POST><label>Identifiant</label><input name=identifiant placeholder='Identifiant' required><label>Mot de passe</label><input type=password name=mdp placeholder='Mot de passe' required><button>ENTRER</button></form><a class=btn style='background:#ef6c00' href=/oublie-mdp-ecole/{eid}>Mot de passe oublie ?</a><a href=/choisir-role/{eid}>Retour</a></div>")
def inscrire_user(eid,role):
 if request.method=="POST":
  c=db();cur=c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp) VALUES(?,?,?,?,?,?,?)",(eid,request.form.get("nom") or "",request.form.get("prenom") or "",request.form.get("tel") or "",role,gen_identifiant(request.form.get("nom")),""));uid=cur.lastrowid;c.commit();c.close();return redirect(f"/identifiant-cree/{uid}")
 return render_template_string(S+f"<div class=b><h2>Inscrire {TITRES.get(role,role)}</h2><form method=POST><label>Nom</label><input name=nom placeholder='Nom' required><label>Prenom</label><input name=prenom placeholder='Prenom' required><label>Telephone</label><input name=tel placeholder='Telephone' required><button>CREER</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/inscrire-role/<int:eid>/<role>",methods=["GET","POST"])
def irole(eid,role):return inscrire_user(eid,role)
@app.route("/inscrire-directeur/<int:eid>",methods=["GET","POST"])
def idir(eid):return inscrire_user(eid,"directeur_primaire")
@app.route("/inscrire-comptable/<int:eid>",methods=["GET","POST"])
def icomp(eid):return inscrire_user(eid,"comptable")
@app.route("/inscrire-prof/<int:eid>",methods=["GET","POST"])
def iprof(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close();opts="".join(f"<option>{x}</option>" for x in classes_pour_ecole(e))
 if request.method=="POST":
  nom=request.form.get("nom") or "";cycle=request.form.get("cycle") or "College";classe=(request.form.get("classe") or "")+(request.form.get("salle") or "");mat="Toutes matieres" if cycle in ["Maternelle","Primaire"] else request.form.get("matiere") or ""
  c=db();cur=c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp,prof_classe,prof_matiere,prof_cycle) VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,nom,request.form.get("prenom") or "",request.form.get("tel") or "","prof",gen_identifiant(nom),"",classe,mat,cycle));uid=cur.lastrowid;c.execute("INSERT INTO profs(ecole,nom,prenom,matiere,tel,classe,cycle) VALUES(?,?,?,?,?,?,?)",(eid,nom,request.form.get("prenom") or "",mat,request.form.get("tel") or "",classe,cycle));c.commit();c.close();return redirect(f"/identifiant-cree/{uid}")
 return render_template_string(S+f"<div class=b><h2>Inscrire Professeur</h2><form method=POST><label>Nom</label><input name=nom placeholder='Nom' required><label>Prenom</label><input name=prenom placeholder='Prenom' required><label>Telephone</label><input name=tel placeholder='Telephone' required><label>Cycle</label><select name=cycle id=cyc onchange=majMat()><option>Primaire</option><option>College</option><option>Lycee</option></select><label>Classe</label><select name=classe>{opts}</select><label>Salle / Serie</label><select name=salle>{SALLE}</select><label>Matiere (college/lycee)</label><select name=matiere id=mat><option>Toutes les matieres</option>{''.join('<option>'+m+'</option>' for m in dict.fromkeys([m for v in MATIERES.values() for m in v]))}</select><script>var allMat=document.getElementById('mat').innerHTML;function majMat(){{var c=document.getElementById('cyc').value;var m=document.getElementById('mat');m.innerHTML=(c=='Primaire')?'<option>Toutes les matieres</option>':allMat.replace('<option>Toutes les matieres</option>','');}}majMat();</script><button>CREER</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/identifiant-cree/<int:uid>")
def ident_cree(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();c.close();return render_template_string(S+f"<div class=b><h2>✅ {u['nom']} {u['prenom']}</h2><p>{TITRES.get(u['role'],u['role'])}</p><h1 style='text-align:center'>{u['identifiant']}</h1><a class=btn href=/creer-mdp/{uid}>CREER MOT DE PASSE</a></div>")
@app.route("/creer-mdp/<int:uid>",methods=["GET","POST"])
def creer_mdp(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();msg=""
 if request.method=="POST":
  p1=request.form.get("mdp1") or ""
  if len(p1)>=4 and p1==request.form.get("mdp2"):c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,uid));c.commit();c.close();return redirect(f"/login-role/{u['ecole']}/{u['role']}")
  msg="<p style='color:red'>Erreur</p>"
 c.close();return render_template_string(S+f"<div class=b><h2>{u['identifiant']}</h2>{msg}<form method=POST><label>Mot de passe</label><input type=password name=mdp1 required><label>Confirmer</label><input type=password name=mdp2 required><button>TERMINER</button></form></div>")
@app.route("/cloturer/<int:eid>",methods=["GET","POST"])
def cloturer(eid):
    if "user" not in session:return redirect("/login")
    if request.method=="POST":
        annee=request.form.get("annee","").strip() or "Sans année"
        c=db();contenu=""
        tables=[r[0] for r in c.execute("SELECT name FROM sqlite_master WHERE type='table'")]
        for t in tables:
            if t in ("ecoles","users","archives","abonnements","abonnements_mois","sqlite_sequence"):continue
            cols=[d[1] for d in c.execute(f"PRAGMA table_info({t})")]
            if "ecole" not in cols:continue
            rows=c.execute(f"SELECT * FROM {t} WHERE ecole=?",(eid,)).fetchall()
            contenu+=f"\n=== {t.upper()} ({len(rows)}) ===\n"+" | ".join(cols)+"\n"
            for r in rows:contenu+=" | ".join(str(x) for x in r)+"\n"
            c.execute(f"DELETE FROM {t} WHERE ecole=?",(eid,))
        c.execute("INSERT INTO archives(ecole,annee,titre,contenu)VALUES(?,?,?,?)",(eid,annee,"Clôture de l'année",contenu))
        c.commit();c.close();return redirect(f"/archives/{eid}")
    h=f"""<div style='font-family:Arial;max-width:500px;margin:40px auto;text-align:center;padding:20px'>
    <h2 style='color:#c0392b'>⚠️ Clôturer l'année ?</h2>
    <p>Élèves, profs, notes et paiements vont <b>partir dans Archives</b>.<br>Les listes seront vides pour la nouvelle année.</p>
    <form method='post'>
    <input name='annee' placeholder='Année ex: 2026-2027' required style='padding:12px;font-size:16px;text-align:center'><br><br>
    <button style='background:#c0392b;color:white;padding:14px;border:0;border-radius:10px;width:100%'>Oui, clôturer et archiver</button></form>
    <br><a href='/dashboard/{eid}'>Annuler</a></div>"""
    return h
@app.route("/dash/<int:eid>")
def dash(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if not e:c.close();return redirect("/liste")
 cls=scope_classes(e,role);els=[x for x in c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall() if dans_scope(x["classe"],cls)];nb=len(els);att=sum(num(x["total"])-num(x["paye"]) for x in els);nbp=c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?",(eid,)).fetchone()[0];c.close();titre=TITRES.get(role,role)
 h=f"<div class=b><h2>{logo_html(e,70)}<br>{e['nom']}</h2><p><b>{titre}</b> - {safe(e,'type_ecole','Mixte')}<br>Eleves : {nb} | Profs : {nbp}<br>Reste a payer : {att} FG</p>"
 if role!="comptable": h=h.split("<br>Eleves")[0]+"</p>"
 if role=="comptable":h+=f"<a class=btn href=/abonnements/{eid}?role=comptable>💰 Paiements</a><a class=btn href=/recus/{eid}?role=comptable>🧾 Recus</a><a class=btn href=/retards/{eid}?role=comptable>⚠️ Retards</a><a class=btn href=/eleves/{eid}?role=comptable>👨‍🎓 Eleves</a><a class=btn style='background:#ef6c00' href=/eleves-masse/{eid}?role=comptable>➕ Inscrire beaucoup d'eleves</a>"
 elif role in ("directeur_primaire","directeur_college","censeur","proviseur"):
  h+=f"<a class=btn href=/profs/{eid}?role={role}>Profs</a><a class=btn href=/resultats/{eid}?role={role}>Notes</a><a class=btn href=/classement/{eid}?role={role}>Classement</a><a class=btn href=/bulletins/{eid}?role={role}>Bulletins</a><a class=btn href=/archives/{eid}?role={role}>Archives</a>"
 else:
  h+=f"<a class=btn href=/archives/{eid}?role={role}>🗄️ Archives</a>"
  if role=="pdg":
   for r in chefs_pour_ecole(e):h+=f"<a class=btn style='background:#1976d2' href=/inscrire-role/{eid}/{r}>➕ {TITRES[r]}</a>"
   h+=f"<a class=btn style='background:#2e7d32' href=/inscrire-comptable/{eid}>➕ Comptable</a><a class=btn style='background:#7b1fa2' href=/inscrire-prof/{eid}>➕ Professeur</a><a class=btn href=/utilisateurs/{eid}?role=pdg>👥 Utilisateurs</a><a class=btn href=/statistiques/{eid}?role=pdg>📊 Statistiques</a><a class=btn href=/abonnement/{eid}>💳 Abonnement</a><a class=btn href=/changer-logo/{eid}>🖼️ Logo</a><a class=btn href=/identifiant-pdg/{eid}>💼 Mon compte Fondateur</a>"
 h+=f"<a class=btn style='background:#555' href=/parametres/{eid}/{role}>⚙️ Parametres</a><a href=/choisir-role/{eid}>Retour</a></div>";return render_template_string(S+h)
@app.route("/eleves/<int:eid>",methods=["GET","POST"])
def eleves(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role)
 if request.method=="POST":
  cl=(request.form.get("classe") or "")+(request.form.get("salle") or "");mat=gen_matricule(c,eid,e["nom"]);c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye,matricule,mdp) VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,request.form.get("nom") or "",request.form.get("prenom") or "",cl,request.form.get("parent") or "",request.form.get("tel") or "",num(request.form.get("total")),num(request.form.get("paye")),mat,"1234"));c.commit()
 rows=[x for x in c.execute("SELECT * FROM eleves WHERE ecole=? ORDER BY classe,nom",(eid,)).fetchall() if dans_scope(x["classe"],cls)];c.close();opts="".join(f"<option>{x}</option>" for x in cls);h=f"<div class=b><h2>Eleves - {TITRES.get(role,role)}</h2><a class=btn style='background:#ef6c00' href=/eleves-masse/{eid}?role={role}>➕ INSCRIRE BEAUCOUP D'ELEVES</a>"
 h+=f"<form method=POST><label>Nom</label><input name=nom placeholder='Nom' required><label>Prenom</label><input name=prenom placeholder='Prenom' required><label>Classe</label><select name=classe>{opts}</select><label>Salle / Serie</label><select name=salle>{SALLE}</select><label>Parent</label><input name=parent placeholder='Parent'><label>Telephone parent</label><input name=tel placeholder='Telephone parent'><label>Scolarite totale</label><input name=total placeholder='Scolarite totale' type=number><label>Deja paye</label><input name=paye placeholder='Deja paye' type=number><button>AJOUTER ELEVE</button></form><hr>"
 cur=""
 for x in rows:
  if x["classe"]!=cur:cur=x["classe"];h+=f"<h3 class=classe>{cur}</h3>"
  h+=f"<p><b>{x['nom']} {x['prenom']}</b><br>{safe(x,'matricule','')} | Reste : {num(x['total'])-num(x['paye'])} FG<br><a href=/eleve/{x['id']}?role={role}>Voir</a> | <a href=/bulletin/{x['id']}?role={role}>Bulletin</a>"
  if role in ["pdg"]+CHEFS:h+=f" | <a style='color:red' href=/supprimer-eleve/{x['id']}?role={role}>Supprimer</a>"
  h+="</p><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/eleves-masse/<int:eid>",methods=["GET","POST"])
def eleves_masse(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role);msg=""
 if request.method=="POST":
  cl=(request.form.get("classe") or "")+(request.form.get("salle") or "");total=num(request.form.get("total"));n=0
  for ligne in (request.form.get("liste") or "").splitlines():
   ligne=ligne.strip()
   if not ligne:continue
   p=[x.strip() for x in ligne.replace(";",",").replace("\t",",").split(",")]
   if len(p)>=2:nom,prenom=p[0],p[1];parent=p[2] if len(p)>2 else "";tel=p[3] if len(p)>3 else ""
   else:
    mots=ligne.split();nom=mots[0];prenom=" ".join(mots[1:]);parent="";tel=""
   mat=gen_matricule(c,eid,e["nom"]);c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye,matricule,mdp) VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,nom,prenom,cl,parent,tel,total,0,mat,"1234"));c.commit();n+=1
  msg=f"<p style='color:green'>✅ {n} eleves inscrits en {cl}</p>"
 c.close();opts="".join(f"<option>{x}</option>" for x in cls)
 return render_template_string(S+f"<div class=b><h2>Inscrire beaucoup d'eleves</h2>{msg}<form method=POST><label>Classe</label><select name=classe>{opts}</select><label>Salle / Serie</label><select name=salle>{SALLE}</select><label>Scolarite totale pour tous</label><input name=total type=number placeholder='ex 500000'><label>Liste des noms - un eleve par ligne</label><p>Exemple :<br>KABA Mohamed<br>DIALLO Aissatou<br>BAH Mamadou</p><textarea name=liste rows='12' placeholder='KABA Mohamed&#10;DIALLO Aissatou&#10;BAH Mamadou'></textarea><button>INSCRIRE TOUS</button></form><a href=/eleves/{eid}?role={role}>Retour eleves</a></div>")
@app.route("/eleve/<int:elid>")
def eleve(elid):
 role=request.args.get("role","pdg");c=db();x=c.execute("SELECT * FROM eleves WHERE id=?",(elid,)).fetchone()
 if not x:c.close();return redirect("/liste")
 notes=c.execute("SELECT * FROM notes WHERE eleve=?",(elid,)).fetchall();pays=c.execute("SELECT * FROM abonnements_mois WHERE eleve=?",(elid,)).fetchall();moy=moyenne_eleve(c,elid,x["classe"]);rg,tot=rang_eleve(c,x["ecole"],elid,x["classe"]);c.close()
 h=f"<div class=b><h2>{x['nom']} {x['prenom']}</h2><p>Classe : {x['classe']}<br>Matricule : {safe(x,'matricule','')}<br>Parent : {x['parent']} {x['tel']}<br>Scolarite : {x['total']} | Paye : {x['paye']} | Reste : {num(x['total'])-num(x['paye'])} FG<br>Moyenne : <b>{moy}/{sur_quoi(x['classe'])}</b> Rang : {rg}/{tot}</p><h3>Notes</h3>"
 for n in notes:h+=f"<p>{n['matiere']} ({safe(n,'type_note','cours')}) : {n['note']}/{sur_quoi(x['classe'])}</p>"
 h+="<h3>Paiements par mois</h3>"
 for p in pays:h+=f"<p>{p['mois']} : {p['montant']} FG le {p['date']}</p>"
 return render_template_string(S+h+f"<a class=btn href=/bulletin/{elid}?role={role}>BULLETIN</a><a href=/eleves/{x['ecole']}?role={role}>Retour</a></div>")
@app.route("/supprimer-eleve/<int:elid>")
def sup_el(elid):
 role=request.args.get("role","pdg");c=db();x=c.execute("SELECT * FROM eleves WHERE id=?",(elid,)).fetchone();eid=x["ecole"] if x else 0;c.execute("DELETE FROM notes WHERE eleve=?",(elid,));c.execute("DELETE FROM abonnements_mois WHERE eleve=?",(elid,));c.execute("DELETE FROM eleves WHERE id=?",(elid,));c.commit();c.close();return redirect(f"/eleves/{eid}?role={role}")
@app.route("/profs/<int:eid>",methods=["GET","POST"])
def profs(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role)
 if request.method=="POST" and role in ["pdg"]+CHEFS:
  cl=(request.form.get("classe") or "")+(request.form.get("salle") or "");c.execute("INSERT INTO profs(ecole,nom,prenom,matiere,tel,classe,cycle) VALUES(?,?,?,?,?,?,?)",(eid,request.form.get("nom") or "",request.form.get("prenom") or "",request.form.get("matiere") or "",request.form.get("tel") or "",cl,request.form.get("cycle") or ""));c.commit()
 rows=[x for x in c.execute("SELECT * FROM profs WHERE ecole=? ORDER BY classe,nom",(eid,)).fetchall() if dans_scope(x["classe"],cls) or not x["classe"]];c.close();opts="".join(f"<option>{x}</option>" for x in cls);h="<div class=b><h2>Profs</h2>"
 if role in ["pdg"]+CHEFS:h+=f"<form method=POST><label>Nom</label><input name=nom placeholder='Nom' required><label>Prenom</label><input name=prenom placeholder='Prenom'><label>Telephone</label><input name=tel placeholder='Telephone'><label>Cycle</label><select name=cycle id=cyc onchange=majMat()><option>Primaire</option><option>College</option><option>Lycee</option></select><label>Classe</label><select name=classe>{opts}</select><label>Salle / Serie</label><select name=salle>{SALLE}</select><label>Matiere</label><select name=matiere id=mat><option>Toutes les matieres</option>{''.join('<option>'+m+'</option>' for m in dict.fromkeys([m for v in MATIERES.values() for m in v]))}</select><button>AJOUTER PROF</button></form><hr>"
 for x in rows:h+=f"<p><b>{x['nom']} {safe(x,'prenom','')}</b><br>{safe(x,'cycle','')} - {x['classe']} - {x['matiere']}<br>{safe(x,'tel','')} <a style='color:red' href=/supprimer-prof/{x['id']}?role={role}>Supprimer</a></p><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/supprimer-prof/<int:pid>")
def sup_prof(pid):
 role=request.args.get("role","pdg");c=db();x=c.execute("SELECT * FROM profs WHERE id=?",(pid,)).fetchone();eid=x["ecole"] if x else 0;c.execute("DELETE FROM profs WHERE id=?",(pid,));c.commit();c.close();return redirect(f"/profs/{eid}?role={role}")
def form_note(eid,cls,classe_sel="",prof=None):
 c=db();els=[x for x in c.execute("SELECT * FROM eleves WHERE ecole=? ORDER BY classe,nom",(eid,)).fetchall() if dans_scope(x["classe"],cls) and (not classe_sel or x["classe"]==classe_sel)];c.close()
 if not classe_sel and els:classe_sel=els[0]["classe"]
 mats=matieres_classe(classe_sel)
 if prof and safe(prof,"prof_matiere","") not in ["","Toutes matieres"] and not est_primaire(classe_sel):mats=[safe(prof,"prof_matiere","")]
 opts="".join(f"<option value='{x['id']}'>{x['nom']} {x['prenom']} - {x['classe']}</option>" for x in els);mopts="".join(f"<option>{m}</option>" for m in mats)
 return f"<form method=POST><label>Eleve</label><select name=eleve>{opts}</select><label>Matiere</label><select name=matiere>{mopts}</select><label>Type</label><select name=type_note><option value='cours'>Note de cours</option><option value='composition'>Composition</option></select><label>Note /{sur_quoi(classe_sel)}</label><input name=note type=number step='0.25' min='0' max='{sur_quoi(classe_sel)}' placeholder='Note /{sur_quoi(classe_sel)}' required><button>ENREGISTRER NOTE</button></form>"
@app.route("/resultats/<int:eid>",methods=["GET","POST"])
def resultats(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role)
 if request.method=="POST":
  el=c.execute("SELECT * FROM eleves WHERE id=?",(request.form.get("eleve"),)).fetchone()
  if el:c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,el["id"],request.form.get("matiere") or "",float(request.form.get("note") or 0),request.form.get("type_note") or "cours"));c.commit()
 classes=sorted(set(x["classe"] for x in c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall() if dans_scope(x["classe"],cls)));sel=request.args.get("classe","") or (classes[0] if classes else "");c.close();copts="".join(f"<option {'selected' if x==sel else ''}>{x}</option>" for x in classes)
 return render_template_string(S+f"<div class=b><h2>Notes - {TITRES.get(role,role)}</h2><form method=GET><input type=hidden name=role value='{role}'><label>Classe</label><select name=classe>{copts}</select><button>CHOISIR CLASSE</button></form><p>Matieres de <b>{sel}</b> :</p>"+form_note(eid,cls,sel)+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/dash-prof/<int:eid>/<int:uid>",methods=["GET","POST"])
def dash_prof(eid,uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if not u:c.close();return redirect(f"/choisir-role/{eid}")
 cl=safe(u,"prof_classe","")
 if request.method=="POST":
  el=c.execute("SELECT * FROM eleves WHERE id=?",(request.form.get("eleve"),)).fetchone()
  if el:c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,el["id"],request.form.get("matiere") or "",float(request.form.get("note") or 0),request.form.get("type_note") or "cours"));c.commit()
 els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=? ORDER BY nom",(eid,cl)).fetchall();c.close();h=f"<div class=b><h2>{logo_html(e,60)}<br>{e['nom']}</h2><p>Professeur : <b>{u['nom']} {u['prenom']}</b><br>{safe(u,'prof_cycle','')} - Classe : {cl}<br>Matiere : {safe(u,'prof_matiere','')}</p><h3>Mettre une note</h3>"+form_note(eid,[classe_base(cl)],cl,u)+"<h3>Mes eleves</h3>"
 for x in els:h+=f"<p><b>{x['nom']} {x['prenom']}</b> <a href=/eleve/{x['id']}?role=prof>Voir</a></p><hr>"
 return render_template_string(S+h+f"<a href=/choisir-role/{eid}>Retour</a></div>")
@app.route("/classement/<int:eid>")
def classement(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role);classes=sorted(set(x["classe"] for x in c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall() if dans_scope(x["classe"],cls)));sel=request.args.get("classe","") or (classes[0] if classes else "");els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?",(eid,sel)).fetchall();sc=sorted([(x,moyenne_eleve(c,x["id"],sel)) for x in els],key=lambda y:y[1],reverse=True);c.close();copts="".join(f"<option {'selected' if x==sel else ''}>{x}</option>" for x in classes);h=f"<div class=b><h2>Classement {sel}</h2><form method=GET><input type=hidden name=role value='{role}'><label>Classe</label><select name=classe>{copts}</select><button>VOIR</button></form>"
 for i,(x,m) in enumerate(sc,1):h+=f"<p>{i}. <b>{x['nom']} {x['prenom']}</b> : {m}/{sur_quoi(sel)}</p>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/bulletins/<int:eid>")
def bulletins(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role);rows=[x for x in c.execute("SELECT * FROM eleves WHERE ecole=? ORDER BY classe,nom",(eid,)).fetchall() if dans_scope(x["classe"],cls)];c.close();h="<div class=b><h2>Bulletins</h2>";cur=""
 for x in rows:
  if x["classe"]!=cur:cur=x["classe"];h+=f"<h3 class=classe>{cur} <a class=btn href='/bulletins_classe/{eid}/{cur}?role={role}'>TELECHARGER CLASSE</a></h3>"
  h+=f"<p><b>{x['nom']} {x['prenom']}</b> <a class=btn href=/telecharger/{x['id']}?role={role}>BULLETIN</a></p>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/bulletin/<int:elid>")
def bulletin(elid):
 role=request.args.get("role","pdg");c=db();x=c.execute("SELECT * FROM eleves WHERE id=?",(elid,)).fetchone()
 if not x:c.close();return redirect("/liste")
 e=c.execute("SELECT * FROM ecoles WHERE id=?",(x["ecole"],)).fetchone();lignes,tc,tco,tcp,tm,moy=calcul_bulletin(c,elid,x["classe"]);rg,tot=rang_eleve(c,x["ecole"],elid,x["classe"]);c.close();sq=sur_quoi(x["classe"])
 h=f"<div class=b><p style='text-align:center'>REPUBLIQUE DE GUINEE<br>Travail-Justice-Solidarite<br>{logo_html(e,70)}<br><b>{e['nom']}</b><br>IRE/DPE : {safe(e,'ire','')} | DSEE : {safe(e,'dsee','')}</p><h2 style='text-align:center'>BULLETIN DE NOTES</h2><p>Eleve : <b>{x['nom']} {x['prenom']}</b><br>Classe : {x['classe']} | Matricule : {safe(x,'matricule','')}</p><table><tr><th>Matiere</th><th>Coef</th><th>Cours /{sq}</th><th>Compo /{sq}</th><th>Moy /{sq}</th></tr>"
 for m,cf,mc,mp,mm in lignes:h+=f"<tr><td>{m}</td><td>{cf}</td><td>{mc}</td><td>{mp}</td><td>{mm}</td></tr>"
 h+=f"<tr><td><b>TOTAL</b></td><td><b>{tc}</b></td><td><b>{round(tco,2)}</b></td><td><b>{round(tcp,2)}</b></td><td><b>{round(tm,2)}</b></td></tr></table><p>Moyenne generale : <b>{moy}/{sq}</b><br>Rang : <b>{rg}/{tot}</b><br>Mention : <b>{mention(moy*2 if sq=='10' else moy)}</b></p><p>Signature Direction : __________</p><button class=barre onclick='window.print()'>IMPRIMER</button><a class=barre href=/bulletins/{x['ecole']}?role={role}>Retour</a></div>";return render_template_string(S+h)
@app.route("/bulletins_classe/<int:eid>/<classe>")
def bulletins_classe(eid,classe):
 role=request.args.get("role","pdg");c=db();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=? ORDER BY nom",(eid,classe)).fetchall();h="<button class=barre onclick='window.print()'>TELECHARGER PDF CLASSE</button>"
 for x in els:h+=bulletin(x["id"])+"<div style='page-break-after:always'></div>"
 return h
@app.route("/abonnements/<int:eid>",methods=["GET","POST"])
def abonnements(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role)
 if request.method=="POST":
  el=c.execute("SELECT * FROM eleves WHERE id=?",(request.form.get("eleve"),)).fetchone();mont=num(request.form.get("montant"))
  if el and mont>0:c.execute("INSERT INTO abonnements_mois(ecole,eleve,mois,montant,date) VALUES(?,?,?,?,?)",(eid,el["id"],request.form.get("mois") or "",mont,str(date.today())));c.execute("INSERT INTO abonnements(ecole,eleve,montant,date) VALUES(?,?,?,?)",(eid,el["id"],mont,str(date.today())));c.execute("UPDATE eleves SET paye=? WHERE id=?",(num(el["paye"])+mont,el["id"]));c.commit()
 els=[x for x in c.execute("SELECT * FROM eleves WHERE ecole=? ORDER BY classe,nom",(eid,)).fetchall() if dans_scope(x["classe"],cls)];pays=c.execute("SELECT * FROM abonnements_mois WHERE ecole=? ORDER BY id DESC LIMIT 30",(eid,)).fetchall();c.close()
 classes=sorted(set(
x["classe"] for x in els if x["classe"]));classe=request.args.get("classe","")
 if classe:els=[x for x in els if x["classe"]==classe]
 copts="".join(f"<option {'selected' if k==classe else ''}>{k}</option>" for k in classes);opts="".join(f"<option value='{x['id']}'>{x['nom']} {x['prenom']} - {x['classe']} (reste {num(x['total'])-num(x['paye'])})</option>" for x in els);mopts="".join(f"<option>{m}</option>" for m in MOIS_ANNEE)
 h=f"<div class=b><h2>Paiements</h2><form method=GET><input type=hidden name=role value={role}><label>Classe</label><select name=classe onchange='this.form.submit()'><option value=''>Choisir une classe</option>{copts}</select></form><form method=POST><label>Eleve</label><select name=eleve required><option value=''>Choisir un eleve</option>{opts}</select><label>Mois</label><select name=mois>{mopts}</select><label>Montant verse (GNF)</label><input name=montant type=number required><button>Enregistrer</button></form></div>"
 for p in pays:h+=f"<p>{p['mois']} : {p['montant']} FG le {p['date']}</p>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/recus/<int:eid>")
def recus(eid):
 role=request.args.get("role","pdg");c=db();rows=c.execute("SELECT p.*,e.nom,e.prenom,e.classe FROM abonnements_mois p JOIN eleves e ON e.id=p.eleve WHERE p.ecole=? ORDER BY p.id DESC",(eid,)).fetchall();c.close();h="<div class=b><h2>Recus</h2>"
 for p in rows:h+=f"<p>🧾 <b>{p['nom']} {p['prenom']}</b> {p['classe']}<br>{p['mois']} : {p['montant']} FG le {p['date']}</p><hr>"
 return render_template_string(S+h+f"<button onclick='window.print()'>IMPRIMER</button><a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/retards/<int:eid>")
def retards(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();cls=scope_classes(e,role);rows=[x for x in c.execute("SELECT * FROM eleves WHERE ecole=? ORDER BY classe,nom",(eid,)).fetchall() if dans_scope(x["classe"],cls) and num(x["total"])-num(x["paye"])>0];c.close();h="<div class=b><h2>Retards de paiement</h2>"
 for x in rows:h+=f"<p><b>{x['nom']} {x['prenom']}</b> {x['classe']}<br>Reste : {num(x['total'])-num(x['paye'])} FG | Parent : {x['tel']}</p><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/utilisateurs/<int:eid>")
def utilisateurs(eid):
 c=db();rows=c.execute("SELECT * FROM users WHERE ecole=? ORDER BY role,nom",(eid,)).fetchall();c.close();h="<div class=b><h2>Utilisateurs</h2>"
 for u in rows:h+=f"<p><b>{u['nom']} {u['prenom']}</b><br>{TITRES.get(u['role'],u['role'])} {safe(u,'prof_classe','')} {safe(u,'prof_matiere','')}<br>Identifiant : <b>{u['identifiant']}</b> <a style='color:red' href=/supprimer-user/{u['id']}>Supprimer</a></p><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/supprimer-user/<int:uid>")
def sup_user(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();eid=u["ecole"] if u else 0;c.execute("DELETE FROM users WHERE id=?",(uid,));c.commit();c.close();return redirect(f"/utilisateurs/{eid}")
@app.route("/statistiques/<int:eid>")
def stats(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();nbp=c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?",(eid,)).fetchone()[0];c.close();h=f"<div class=b><h2>Statistiques {e['nom']}</h2><p>Eleves : {len(els)}<br>Profs : {nbp}<br>Scolarite totale : {sum(num(x['total']) for x in els)} FG<br>Encaisse : {sum(num(x['paye']) for x in els)} FG<br>Reste : {sum(num(x['total'])-num(x['paye']) for x in els)} FG</p>"
 for cl in classes_pour_ecole(e):
  n=sum(1 for x in els if classe_base(x["classe"])==cl)
  if n:h+=f"<p>{cl} : {n} eleves</p>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route('/abonnement/<int:eid>',methods=['GET','POST'])
def abonnement(eid):
    import datetime as dt
    c=db(); ensure_cols(c)
    e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
    if not e: return redirect('/')
    prix={'Primaire':100000,'Primaire-College':200000,'Mixte':300000}.get(e['type_ecole'],100000)
    msg=''
    if request.method=='POST':
        duree=int(request.form.get('duree',1))
        montant=prix if duree==1 else prix*9
        c.execute("INSERT INTO abonnements(ecole_id,montant,numero,reference,statut,duree) VALUES(?,?,?,?,?,?)",(eid,montant,request.form['numero'],request.form['reference'],'en_attente',duree))
        c.commit(); msg='<p style="color:green"><b>Demande envoyee. En attente de confirmation du PDG.</b></p>'
    fin=e['date_fin'] or 'Pas encore active'
    body=f"""
    <h2>Abonnement - {e['nom']}</h2>
    <p>Cycle : <b>{e['type_ecole']}</b></p>
    <p style="font-size:22px">Prix : <b>{prix:,} GNF / mois</b></p>
    <p>Annee scolaire (9 mois) : <b>{prix*9:,} GNF</b></p>
    
    <p>Valable jusqu'au : <b>{fin}</b></p>
    {msg}
    <form method="post">
    <label><input type="radio" name="duree" value="1" checked> 1 mois - {prix:,} GNF</label><br>
    <label><input type="radio" name="duree" value="9"> 9 mois - {prix*9:,} GNF</label><br><br>
    <input name="numero" placeholder="Numero Orange Money" required><br><br>
    <input name="reference" placeholder="Reference du paiement" required><br><br>
    <button>Envoyer la demande</button>
    </form>
    """
    return page('Abonnement',body)

@app.route("/archives/<int:eid>",methods=["GET","POST"])
def archives(eid):
 role=request.args.get("role","pdg");c=db()
 if request.method=="POST":c.execute("INSERT INTO archives(ecole,annee,titre,contenu,date) VALUES(?,?,?,?,?)",(eid,request.form.get("annee") or "",request.form.get("titre") or "",request.form.get("contenu") or "",str(date.today())));c.commit()
 rows=c.execute("SELECT * FROM archives WHERE ecole=? ORDER BY id DESC",(eid,)).fetchall();c.close();h=f"<div class=b><h2>Archives</h2><form method=POST><label>Annee</label><input name=annee placeholder='ex 2025-2026'><label>Titre</label><input name=titre placeholder='Titre'><label>Contenu</label><input name=contenu placeholder='Contenu'><button>ARCHIVER</button></form>"
 for a in rows:h+=f"<p><b>{a['annee']} - {a['titre']}</b><br>{a['contenu']}<br>{a['date']}</p><hr>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/supprimer_ecole/<int:eid>",methods=["GET","POST"])
def sup_ecole(eid):
    if request.method=="GET":
        return """<div style='font-family:Arial;padding:30px;text-align:center'>
        <h2>⚠️ Supprimer cette école ?</h2>
        <p>Toutes les données seront perdues : élèves, profs, notes.</p>
        <form method='post'>
        <input type='password' name='code' placeholder='Code fondateur' required style='padding:12px;font-size:16px'><br><br>
        <button style='background:red;color:white;padding:12px 25px;border:0;border-radius:8px'>Supprimer définitivement</button>
        </form><br><a href='/liste'>Annuler</a></div>"""
    if request.form.get("code")!="PDG271108":
        return "❌ Code fondateur incorrect. <a href='/liste'>Retour</a>",403
    c=db()
    for t in ["eleves","profs","notes","users","abonnements","abonnements_mois","archives"]:c.execute(f"DELETE FROM {t} WHERE ecole=?",(eid,))
    c.execute("DELETE FROM ecoles WHERE id=?",(eid,));c.commit();c.close()
    return redirect("/liste")

# ADMIN_PDG
MOT_DE_PASSE_ADMIN='3110'
from flask import session
app.secret_key='ecole-pdg-secret-2026'
def page(titre,corps):
    return "<html><body style='font-family:Arial;padding:20px;max-width:800px;margin:auto'><h1>"+titre+"</h1>"+corps+"</body></html>"
def ensure_cols(c):
    for q in ["CREATE TABLE IF NOT EXISTS abonnements(id INTEGER PRIMARY KEY,ecole_id INTEGER,montant INTEGER,numero TEXT,reference TEXT,statut TEXT,duree INTEGER)","ALTER TABLE ecoles ADD COLUMN date_fin TEXT","ALTER TABLE abonnements ADD COLUMN duree INTEGER DEFAULT 1"]:
        try: c.execute(q); c.commit()
        except: pass
@app.before_request
def bloquer_expire():
    import datetime as dt
    if not request.view_args or 'eid' not in request.view_args: return
    if request.endpoint in ('abonnement','static'): return
    c=db(); ensure_cols(c)
    e=c.execute("SELECT date_fin FROM ecoles WHERE id=?",(request.view_args['eid'],)).fetchone()
    if e and e['date_fin'] and e['date_fin'] < dt.date.today().isoformat():
        return redirect(f"/abonnement/{request.view_args['eid']}")
@app.route('/admin-pdg',methods=['GET','POST'])
def admin_pdg():
    c=db(); ensure_cols(c)
    if request.method=='POST' and request.form.get('mdp')==MOT_DE_PASSE_ADMIN:
        session['admin_pdg']=True
    if not session.get('admin_pdg'):
        return page('Admin PDG','<h2>Admin PDG</h2><form method="post"><input type="password" name="mdp" placeholder="Mot de passe"><button>Entrer</button></form>')
    rows=c.execute("SELECT p.*,e.nom,e.type_ecole,e.date_fin FROM abonnements p JOIN ecoles e ON e.id=p.ecole_id ORDER BY p.id DESC").fetchall()
    h='<h2>Panneau PDG Fondateur</h2>'
    for p in rows:
        h+=f"<p><b>{p['nom']}</b> ({p['type_ecole']}) - {p['montant']:,} GNF - {p['duree'] or 1} mois - {p['numero']} - Ref: {p['reference']} - <b>{p['statut']}</b> - Fin: {p['date_fin'] or '-'}"
        if p['statut']!='confirme':
            h+=f' <form method="post" action="/admin-pdg/confirmer/{p["id"]}" style="display:inline"><button>Confirmer</button></form>'
        h+='</p>'
    return page('Admin PDG',h or '<p>Aucun paiement</p>')
@app.route('/admin-pdg/confirmer/<int:pid>',methods=['POST'])
def admin_confirmer(pid):
    import datetime as dt
    if not session.get('admin_pdg'): return redirect('/admin-pdg')
    c=db(); ensure_cols(c)
    p=c.execute("SELECT * FROM abonnements WHERE id=?",(pid,)).fetchone()
    if p and p['statut']!='confirme':
        e=c.execute("SELECT date_fin FROM ecoles WHERE id=?",(p['ecole_id'],)).fetchone()
        base=dt.date.today()
        if e['date_fin']:
            old=dt.date.fromisoformat(e['date_fin'])
            if old>base: base=old
        fin=base+dt.timedelta(days=30*(p['duree'] or 1))
        c.execute("UPDATE abonnements SET statut='confirme' WHERE id=?",(pid,))
        c.execute("UPDATE ecoles SET date_fin=? WHERE id=?",(fin.isoformat(),p['ecole_id']))
        c.commit()
    return redirect('/admin-pdg')

# === MATIERES PDG ===
MATIERES = {
 "Petite Section": ["Logico maths","Langage","Ecriture","Coloriage","Recitation/Chant","Exercice sensoriel","Devoir"],
 "Moyenne Section": ["Logico maths","Langage","Ecriture","Coloriage","Recitation/Chant","Exercice sensoriel","Devoir"],
 "Grande Section": ["Logico maths","Langage","Ecriture","Coloriage","Recitation/Chant","Exercice sensoriel","Devoir"],
 "1ere Annee": ["Lecture","Langage","Exercice sensoriel","Calcul","Recitation/Chant","Dessin","Ecriture"],
 "2eme Annee": ["Lecture","Langage","Exercice sensoriel","Calcul","Recitation/Chant","Dessin","Ecriture"],
 "3eme Annee": ["Lecture","Langage","Calcul","Recitation/Chant","Dessin","Ecriture","Geographie","Histoire","Science d'observation","Redaction","Dictee"],
 "4eme Annee": ["Lecture","Langage","Calcul","Recitation/Chant","Dessin","Ecriture","Geographie","Histoire","Science d'observation","Redaction","Dictee"],
 "5eme Annee": ["Lecture","Langage","Calcul","Recitation/Chant","Dessin","Ecriture","Geographie","Histoire","Science d'observation","Redaction","Dictee"],
 "6eme Annee": ["Lecture","Langage","Calcul","Recitation/Chant","Dessin","Ecriture","Geographie","Histoire","Science d'observation","Redaction","Dictee"],
}
def matieres_pour(classe):
    return MATIERES.get(classe, [])

@app.route('/matieres-pdg')
def matieres_pdg():
    h=""
    for classe,liste in MATIERES.items():
        h+="<h2>"+classe+"</h2><ol>"
        for m in liste:
            h+="<li>"+m+"</li>"
        h+="</ol>"
    return page("Matieres PDG",h)


# === REGLE PROFESSEURS PDG ===
CLASSES_UN_SEUL_PROF = ["Petite Section","Moyenne Section","Grande Section","1ere Annee","2eme Annee","3eme Annee","4eme Annee","5eme Annee","6eme Annee"]
def prof_choisit_matiere(classe):
    # Maternelle + Primaire : 1 seul prof, toutes les matieres, pas de choix
    # College + Lycee : chaque prof choisit sa matiere
    return classe not in CLASSES_UN_SEUL_PROF
def matieres_du_prof(classe, matiere_choisie=""):
    if classe in CLASSES_UN_SEUL_PROF:
        return matieres_pour(classe)
    return [matiere_choisie] if matiere_choisie else []

if __name__=="__main__":
    app.run(host="0.0.0.0",port=5000,debug=True)
