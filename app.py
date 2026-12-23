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
 c.execute("CREATE TABLE IF NOT EXISTS paiements(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS paiements_mois(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,mois TEXT,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS demandes_paiement(id INTEGER PRIMARY KEY,ecole INTEGER,nom_ecole TEXT,montant INTEGER,code TEXT,tel_envoyeur TEXT,statut TEXT,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS archives(id INTEGER PRIMARY KEY,ecole INTEGER,annee TEXT,titre TEXT,contenu TEXT,date TEXT)")
 for s in ["ALTER TABLE eleves ADD COLUMN matricule TEXT DEFAULT ''","ALTER TABLE eleves ADD COLUMN mdp TEXT DEFAULT '1234'","ALTER TABLE ecoles ADD COLUMN type_ecole TEXT DEFAULT 'Mixte'","ALTER TABLE ecoles ADD COLUMN email TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN logo TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN ire TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN dsee TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN pdg_identifiant TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN code_ecole TEXT DEFAULT ''","ALTER TABLE notes ADD COLUMN type_note TEXT DEFAULT 'cours'","ALTER TABLE users ADD COLUMN prof_classe TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_matiere TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN prenom TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN tel TEXT DEFAULT ''"]:
  try:c.execute(s)
  except:pass
 c.commit();c.close()
init()
S="<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{font-family:Arial;padding:12px;background:#f5f5f5;font-size:18px;margin:0}.b{background:#fff;padding:20px;border-radius:14px;max-width:600px;margin:auto}input,select,textarea{width:100%;padding:16px;margin:8px 0;border:1px solid #ccc;border-radius:10px;font-size:18px;box-sizing:border-box}button,.btn{display:block;width:100%;padding:18px;margin:10px 0;background:#1a73e8;color:#fff;border:none;border-radius:12px;text-align:center;text-decoration:none;font-size:19px;font-weight:bold;box-sizing:border-box}table{width:100%;border-collapse:collapse}td,th{border:1px solid #ddd;padding:10px}h3.classe{background:#1a73e8;color:#fff;padding:14px;border-radius:10px}@media print{.barre{display:none}}</style>"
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
COLLEGE_LYCEE=["7eme","8eme","9eme","10eme","11eme","12eme","Terminale"];CLASSES=PRIMAIRE+COLLEGE_LYCEE
MOIS_ANNEE=["Octobre","Novembre","Decembre","Janvier","Fevrier","Mars","Avril","Mai","Juin"]
SALLE="<option value=''>Pas de salle</option><option value=' A1'>A1</option><option value=' A2'>A2</option><option value=' A3'>A3</option><option value=' SE'>SE</option><option value=' SM'>SM</option><option value=' SS'>SS</option><option value=' SL'>SL</option>"
MATIERES="<option>Toutes matieres</option><option>Francais</option><option>Maths</option><option>Physique</option><option>Chimie</option><option>Biologie</option><option>Geologie</option><option>Philosophie</option><option>Anglais</option><option>Economie</option><option>Histoire</option><option>Geographie</option>"
def classe_base(cl):
 if not cl:return ""
 for s in [" A1"," A2"," A3"," SE"," SM"," SL"," SS"," A"," B"]:
  if cl.endswith(s):return cl[:-len(s)]
 return cl
def classes_pour_ecole(e):
 t=safe(e,"type_ecole","Mixte") or "Mixte"
 if t=="Primaire":return PRIMAIRE
 if t=="Primaire-College":return PRIMAIRE+["7eme","8eme","9eme","10eme"]
 return CLASSES
def est_primaire(cl):return classe_base(cl) in PRIMAIRE
def sur_quoi(cl):return "10" if est_primaire(cl) else "20"
COEF={"SE":{"maths":3,"physique":3,"chimie":3,"biologie":4,"geologie":1,"francais":3,"philosophie":2,"anglais":2,"economie":2},"SM":{"maths":4,"physique":3,"chimie":3,"biologie":3,"geologie":1,"francais":3,"philosophie":2,"anglais":2,"economie":2},"SS":{"francais":4,"philosophie":3,"anglais":3,"maths":2,"histoire":2,"geographie":2,"economie":2}}
def coef_matiere(m,cl=""):
 mat=(m or "").lower().strip().replace("é","e").replace("è","e")
 if mat=="math":mat="maths"
 if mat in ["geo","histoire-geo"]:mat="geographie"
 for serie in ["SE","SM","SS"]:
  if (cl or "").endswith(" "+serie) and classe_base(cl) in ["11eme","12eme","Terminale"]:return COEF[serie].get(mat,1)
 return 2 if mat in ["maths","dictee"] else 1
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
  h=r.get_data(as_text=True)
  m=re.search(r"/(?:dash|dash-prof|eleves|profs|resultats|classement|bulletins|paiements|recus|retards|eleve|utilisateurs|parametres|choisir-role|login-role|inscrire-prof|inscrire-directeur|inscrire-comptable|demandes-paiement|statistiques|abonnement|changer-logo|identifiant-pdg|prof-classe|prof-note|archives|archive)/(\d+)",request.path)
  if m:
   eid=m.group(1)
   barre=f"<div class='barre' style='position:sticky;top:0;z-index:999;background:#122350;padding:10px;display:flex;gap:10px;font-family:Arial'><a href='javascript:history.back()' style='flex:1;background:#0096a0;color:#fff;padding:14px;border-radius:12px;text-align:center;font-weight:bold;text-decoration:none'>&lt; Retour</a><a href='/choisir-role/{eid}' style='flex:2;background:#0096a0;color:#fff;padding:14px;border-radius:12px;text-align:center;font-weight:bold;text-decoration:none'>Changer d'utilisateur</a></div>"
   h=barre+h
  r.set_data(h)
 except:pass
 return r
@app.errorhandler(404)
def nf(e):return f"<div style='text-align:center;padding:30px'><h2>Page introuvable</h2><p>{request.path}</p><a href='/liste'>Retour</a></div>",404
@app.route("/archives/<int:eid>",methods=["GET","POST"])
def archives(eid):
 role=request.args.get("role","pdg");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST" and role in ["pdg","directeur"]:
  annee=request.form.get("annee") or "2025-2026";els=c.execute("SELECT * FROM eleves WHERE ecole=? ORDER BY classe,nom",(eid,)).fetchall();profs=c.execute("SELECT * FROM profs WHERE ecole=?",(eid,)).fetchall();tot=sum(el["paye"] or 0 for el in els)
  lignes=[f"ANNEE {annee}",f"ECOLE {ec['nom'] if ec else ''}",f"ELEVES {len(els)}",f"PROFS {len(profs)}",f"PAIEMENTS TOTAL {tot} GNF","","ELEVES:"]
  for el in els:lignes.append(f"{el['classe']} | {el['nom']} {el['prenom']} | {safe(el,'matricule','')} | Moyenne {moyenne_eleve(c,el['id'],el['classe'])}/{sur_quoi(el['classe'])} | Paye {el['paye']}/{el['total']} GNF")
  lignes.append("");lignes.append("PROFS:")
  for p in profs:lignes.append(f"{p['nom']} {safe(p,'prenom','')} | {safe(p,'matiere','')} | {safe(p,'classe','')}")
  c.execute("INSERT INTO archives(ecole,annee,titre,contenu,date) VALUES(?,?,?,?,?)",(eid,annee,f"Archive {annee} - {len(els)} eleves - {tot} GNF","\n".join(lignes),str(date.today())));c.commit()
 rows=c.execute("SELECT * FROM archives WHERE ecole=? ORDER BY id DESC",(eid,)).fetchall();c.close()
 h=f"<div class=b>{logo_html(ec,80)}<h2>📁 ARCHIVES</h2><p>{ec['nom'] if ec else ''} - {role.upper()}</p>"
 if role in ["pdg","directeur"]:h+="<form method=POST><input name=annee value='2025-2026' required><button style='background:#795548'>ARCHIVER L'ANNEE ACTUELLE</button></form><p>Ca garde eleves, moyennes, paiements et profs. Ca n'efface rien.</p>"
 if not rows:h+="<p>Aucune archive pour le moment.</p>"
 for a in rows:h+=f"<a class=btn style='background:#795548' href='/archive/{eid}/{a['id']}?role={role}'>📁 {a['titre']}<br>{a['date']}</a>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/archive/<int:eid>/<int:aid>")
def archive_detail(eid,aid):
 role=request.args.get("role","pdg");c=db();a=c.execute("SELECT * FROM archives WHERE id=? AND ecole=?",(aid,eid)).fetchone();c.close()
 if not a:return redirect(f"/archives/{eid}?role={role}")
 txt=a["contenu"] or ""
 if role=="comptable":txt="\n".join(x for x in txt.splitlines() if "GNF" in x or x.startswith("ANNEE") or x.startswith("ECOLE"))
 return render_template_string(S+f"<div class=b><h2>📁 {a['titre']}</h2><pre style='white-space:pre-wrap;font-family:Arial'>{txt}</pre><button onclick='window.print()'>TELECHARGER / IMPRIMER</button><a href=/archives/{eid}?role={role}>Retour Archives</a></div>")
@app.route("/abonnement")
@app.route("/abonnement/<int:eid>")
@app.route("/voir-abonnement/<int:eid>")
def abonnement(eid=None):
 eid=eid or 1;c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close()
 def box(t,d,mois,an,col):return f"<div style='border:2px solid {col};padding:20px;border-radius:15px;margin:10px'><h3>{t}</h3><p>{d}</p><h2>{mois} GNF / mois</h2><p>{an} GNF / annee</p><a href='/payer/{eid}/{mois.replace('.','')}'><button style='padding:18px;width:100%;background:{col};color:#fff;border:none;border-radius:12px;font-weight:bold;margin:5px 0'>PAYER {mois}</button></a><a href='/payer/{eid}/{an.replace('.','')}'><button style='padding:18px;width:100%;background:{col};color:#fff;border:none;border-radius:12px;font-weight:bold'>PAYER L'ANNEE {an}</button></a></div>"
 return f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1><h2>Payer Abonnement</h2><p>{e['nom'] if e else ''}</p>"+box("🏫 PETITE ECOLE","1 cycle","100.000","800.000","#2e7d32")+box("🏫🏫 ECOLE MOYENNE","2 cycles","200.000","1.600.000","#1976d2")+box("🎓 GRANDE ECOLE","Primaire+College+Lycee","300.000","2.400.000","#ef6c00")+f"<a href='/dash/{eid}?role=pdg'>Retour</a></div>"
@app.route("/payer/<int:eid>/<int:montant>",methods=["GET","POST"])
def payer(eid,montant):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":
  c.execute("INSERT INTO demandes_paiement(ecole,nom_ecole,montant,code,tel_envoyeur,statut,date) VALUES(?,?,?,?,?,?,?)",(eid,e['nom'] if e else '',montant,request.form.get("code") or "",request.form.get("tel") or "",'en_attente',str(date.today())));c.commit();c.close();return f"<div style='text-align:center;padding:30px'><h2>✅ Demande envoyee</h2><a href='/dash/{eid}?role=pdg'>Retour</a></div>"
 c.close();return render_template_string(S+f"<div class=b><h2>Payer {montant} GNF</h2><p>Orange Money <b>623 96 27 90</b> KAIRABA KABA</p><form method=POST><input name=tel placeholder='Ton numero' required><input name=code placeholder='Code Orange Money' required><button>J'AI PAYE</button></form><a href=/abonnement/{eid}>Retour prix</a></div>")
@app.route("/")
def home():return "<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:25px;font-family:Arial;max-width:500px;margin:auto'><h1 style='color:#1a237e;font-size:38px'>🎓 KABA EDU</h1><p>L'ecole connectee</p><h2>Bienvenue sur KABA EDU</h2><a href='/inscrire-ecole'><button style='padding:20px;background:#2e7d32;color:#fff;border:none;border-radius:14px;font-size:20px;font-weight:bold;width:100%;margin:8px 0'>Commencer Gratuitement</button></a><a href='/liste'><button style='padding:20px;background:#1976d2;color:#fff;border:none;border-radius:14px;font-size:20px;font-weight:bold;width:100%'>Se Connecter - Ecole</button></a></div>"
@app.route("/inscrire-ecole",methods=["GET","POST"])
def inscrire_ecole():
 if request.method=="POST":
  ident=(request.form.get("pdg_identifiant") or "").strip().upper() or gen_pdg(request.form.get("nom"));c=db();cur=c.execute("INSERT INTO ecoles(nom,directeur,tel,ville,mdp,type_ecole,email,logo,ire,dsee,pdg_identifiant,code_ecole) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(request.form.get("nom") or "",request.form.get("directeur") or "",request.form.get("tel") or "",request.form.get("ville") or "",request.form.get("mdp") or "1234",request.form.get("type_ecole") or "Mixte",request.form.get("email") or "",logo_data_url(),request.form.get("ire") or "",request.form.get("dsee") or "",ident,request.form.get("code_ecole") or "1234"));eid=cur.lastrowid;c.commit();c.close();return redirect(f"/identifiant-pdg/{eid}")
 return render_template_string(S+"<div class=b><h2>Creer mon ecole</h2><form method=POST enctype='multipart/form-data'><input name=nom placeholder='Nom ecole' required><input name=directeur placeholder='Fondateur / PDG' required><input name=pdg_identifiant placeholder='Identifiant PDG ex PDG-KABA' required><input type=password name=mdp placeholder='Mot de passe PRIVE du Fondateur' required><input name=code_ecole placeholder='Code ecole pour le personnel' required><input name=tel placeholder='Tel' required><input name=ville placeholder='Ville'><input name=email placeholder='Email'><input type=file name=logo_file accept='image/*'><input name=ire placeholder='IRE/DPE'><input name=dsee placeholder='DSEE'><select name=type_ecole><option value='Primaire'>Primaire</option><option value='Primaire-College'>Primaire/College</option><option value='Mixte' selected>Mixte</option></select><button>CREER MON ECOLE</button></form></div>")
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
 c.close();return render_template_string(S+f"<div class=b><h2>💼 Compte Fondateur PRIVE</h2><p>{e['directeur']} - {e['nom']}</p><h1 style='text-align:center;color:#ef6c00'>{safe(e,'pdg_identifiant','')}</h1><p>Code ecole personnel : <b>{code_ecole_de(e)}</b></p>{msg}<form method=POST><input name=pdg_identifiant value='{safe(e,'pdg_identifiant','')}' required><input name=code_ecole value='{code_ecole_de(e)}' placeholder='Code ecole'><input type=password name=ancien placeholder='Ancien mot de passe PRIVE' required><input type=password name=mdp placeholder='Nouveau prive (vide=garder)'><input type=password name=mdp2 placeholder='Confirmer nouveau prive'><button>ENREGISTRER</button></form><a class=btn href=/connexion/{eid}>ENTRER</a><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/changer-logo/<int:eid>",methods=["GET","POST"])
def changer_logo(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":
  logo=logo_data_url()
  if logo:c.execute("UPDATE ecoles SET logo=? WHERE id=?",(logo,eid));c.commit()
  c.close();return redirect(f"/dash/{eid}?role=pdg")
 c.close();return render_template_string(S+f"<div class=b><h2>Logo</h2>{logo_html(e,100)}<form method=POST enctype='multipart/form-data'><input type=file name=logo_file accept='image/*' required><button>CHANGER</button></form></div>")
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
 lh=logo_html(e,90);c.close();return render_template_string(S+f"<div class=b><h2>{lh}<br>{e['nom']}</h2>{msg}<form method=POST><input type=password name=mdp placeholder='Code de l ecole' required><button>ENTRER</button></form><a class=btn style='background:#ef6c00' href=/oublie-mdp-ecole/{eid}>Mot de passe oublie ?</a><a href=/liste>Retour</a></div>")
@app.route("/oublie-mdp-ecole/<int:eid>",methods=["GET","POST"])
def oublie(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  if request.form.get("code")!="PDG271108":msg="<p style='color:red'>Code faux, appelle le PDG : 623 96 27 90</p>"
  elif len(request.form.get("mdp1") or "")<4 or request.form.get("mdp1")!=request.form.get("mdp2"):msg="<p style='color:red'>Erreur</p>"
  elif request.form.get("quoi")=="ecole":c.execute("UPDATE ecoles SET code_ecole=? WHERE id=?",(request.form.get("mdp1"),eid));c.commit();c.close();return redirect(f"/connexion/{eid}")
  else:c.execute("UPDATE ecoles SET mdp=? WHERE id=?",(request.form.get("mdp1"),eid));c.commit();c.close();return redirect(f"/connexion/{eid}")
 c.close();return render_template_string(S+f"<div class=b><h2>Mot de passe oublie</h2><p>{e['nom'] if e else ''}</p><p>Appelle le PDG au <b>623 96 27 90</b> pour recevoir le code.</p>{msg}<form method=POST><select name=quoi><option value='pdg'>Mot de passe PRIVE Fondateur</option><option value='ecole'>Code ecole personnel</option></select><input name=code placeholder='Code donne par le PDG' required><input type=password name=mdp1 placeholder='Nouveau' required><input type=password name=mdp2 placeholder='Confirmer' required><button>REINITIALISER</button></form><a href=/connexion/{eid}>Retour</a></div>")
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
 if role=="pdg":return render_template_string(S+f"<div class=b><h2>⚙️ Parametres Fondateur PRIVE</h2><p>Identifiant : <b>{safe(e,'pdg_identifiant','')}</b><br>Code ecole : <b>{code_ecole_de(e)}</b></p>{msg}<form method=POST><input name=pdg_identifiant value='{safe(e,'pdg_identifiant','')}'><input name=code_ecole value='{code_ecole_de(e)}' placeholder='Code ecole personnel'><input type=password name=ancien placeholder='Ancien mot de passe PRIVE' required><input type=password name=mdp1 placeholder='Nouveau prive (vide=garder)'><input type=password name=mdp2 placeholder='Confirmer'><button>CHANGER</button></form><a href=/dash/{eid}?role=pdg>Retour</a></div>")
 return render_template_string(S+f"<div class=b><h2>Parametres {role}</h2>{msg}<form method=POST><input name=identifiant required><input type=password name=ancien required><input type=password name=mdp1 required><input type=password name=mdp2 required><button>CHANGER</button></form></div>")
@app.route("/choisir-role/<int:eid>")
def choisir(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close()
 if not e:return redirect("/liste")
 return f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1>{logo_html(e,80)}<h2>{e['nom']}</h2><p>Qui es-tu ?</p>"+"".join(f"<a href='/login-role/{eid}/{r}'><button style='padding:20px;width:100%;background:{col};color:#fff;border:none;border-radius:14px;font-size:20px;font-weight:bold;margin:10px 0'>{t}</button></a>" for r,t,col in [("directeur","👨‍🏫 DIRECTEUR","#1976d2"),("comptable","🧮 COMPTABLE","#2e7d32"),("prof","📚 PROFESSEUR","#7b1fa2"),("pdg","💼 PDG / FONDATEUR","#ef6c00")])+"</div>"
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
 c.close();titre="FONDATEUR - mot de passe prive" if role=="pdg" else role.upper();return render_template_string(S+f"<div class=b><h2>{titre}</h2>{msg}<form method=POST><input name=identifiant placeholder='Identifiant' required><input type=password name=mdp placeholder='Mot de passe' required><button>ENTRER</button></form><a class=btn style='background:#ef6c00' href=/oublie-mdp-ecole/{eid}>Mot de passe oublie ?</a><a href=/choisir-role/{eid}>Retour</a></div>")
def inscrire_user(eid,role):
 if request.method=="POST":
  c=db();cur=c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp) VALUES(?,?,?,?,?,?,?)",(eid,request.form.get("nom") or "",request.form.get("prenom") or "",request.form.get("tel") or "",role,gen_identifiant(request.form.get("nom")),""));uid=cur.lastrowid;c.commit();c.close();return redirect(f"/identifiant-cree/{uid}")
 return render_template_string(S+f"<div class=b><h2>Inscrire {role}</h2><form method=POST><input name=nom required><input name=prenom required><input name=tel required><button>CREER</button></form></div>")
@app.route("/inscrire-directeur/<int:eid>",methods=["GET","POST"])
def idir(eid):return inscrire_user(eid,"directeur")
@app.route("/inscrire-comptable/<int:eid>",methods=["GET","POST"])
def icomp(eid):return inscrire_user(eid,"comptable")
@app.route("/inscrire-prof/<int:eid>",methods=["GET","POST"])
def iprof(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close();opts="".join(f"<option>{x}</option>" for x in classes_pour_ecole(e))
 if request.method=="POST":
  nom=request.form.get("nom") or "";cycle=request.form.get("cycle") or "College";classe=(request.form.get("classe") or "")+(request.form.get("salle") or "");mat="Toutes matieres" if cycle in ["Maternelle","Primaire"] else request.form.get("matiere") or ""
  c=db();cur=c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp,prof_classe,prof_matiere,prof_cycle) VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,nom,request.form.get("prenom") or "",request.form.get("tel") or "","prof",gen_identifiant(nom),"",classe,mat,cycle));uid=cur.lastrowid;c.execute("INSERT INTO profs(ecole,nom,prenom,matiere,tel,classe,cycle) VALUES(?,?,?,?,?,?,?)",(eid,nom,request.form.get("prenom") or "",mat,request.form.get("tel") or "",classe,cycle));c.commit();c.close();return redirect(f"/identifiant-cree/{uid}")
 return render_template_string(S+f"<div class=b><h2>Professeur</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><input name=tel placeholder='Tel' required><select name=cycle><option>Maternelle</option><option>Primaire</option><option>College</option><option>Lycee</option></select><select name=classe>{opts}</select><select name=salle>{SALLE}</select><select name=matiere>{MATIERES}</select><button>CREER</button></form></div>")
@app.route("/identifiant-cree/<int:uid>")
def ident_cree(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();c.close();return render_template_string(S+f"<div class=b><h2>✅ {u['nom']} {u['prenom']}</h2><h1 style='text-align:center'>{u['identifiant']}</h1><a class=btn href=/creer-mdp/{uid}>CREER MOT DE PASSE</a></div>")
@app.route("/creer-mdp/<int:uid>",methods=["GET","POST"])
def creer_mdp(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();msg=""
 if request.method=="POST":
  p1=request.form.get("mdp1") or ""
  if len(p1)>=4 and p1==request.form.get("mdp2"):c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,uid));c.commit();c.close();return redirect(f"/login-role/{u['ecole']}/{u['role']}")
  msg="<p style='color:red'>Erreur</p>"
 c.close();return render_template_string(S+f"<div class=b><h2>{u['identifiant']}</h2>{msg}<form method=POST><input type=password name=mdp1 required><input type=password name=mdp2 required><button>TERMINER</button></form></div>")
@app.route("/utilisateurs/<int:eid>")
def utilisateurs(eid):
 c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM users WHERE ecole=?",(eid,)).fetchall();els=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();h=f"<div class=b><h2>Utilisateurs</h2><p><b>Fondateur</b> {safe(ec,'pdg_identifiant','')} - mot de passe prive</p><a class=btn href=/identifiant-pdg/{eid}>COMPTE FONDATEUR</a>"
 for u in rows:h+=f"<p><b>{u['nom']} {u['prenom']}</b> {u['role']} {u['identifiant']}</p><a class=btn style='background:red' href='/reset-mdp/{u['id']}'>REINITIALISER</a>"
 h+="<h3>Eleves</h3>"+"".join(f"<p><b>{el['nom']} {el['prenom']}</b> {safe(el,'matricule','')}</p>" for el in els)
 return render_template_string(S+h+f"<a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/reset-mdp/<int:uid>",methods=["GET","POST"])
def reset_mdp(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
 if request.method=="POST" and len(request.form.get("mdp1") or "")>=4 and request.form.get("mdp1")==request.form.get("mdp2"):c.execute("UPDATE users SET mdp=? WHERE id=?",(request.form.get("mdp1"),uid));c.commit();c.close();return redirect(f"/utilisateurs/{u['ecole']}")
 c.close();return render_template_string(S+f"<div class=b><h2>Reset {u['prenom']}</h2><form method=POST><input type=password name=mdp1 required><input type=password name=mdp2 required><button>CHANGER</button></form></div>")
@app.route("/changer-mon-mdp-prof/<int:eid>/<int:uid>",methods=["GET","POST"])
def changer_prof(eid,uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
 if request.method=="POST" and request.form.get("ancien")==(u["mdp"] or "") and len(request.form.get("mdp1") or "")>=4 and request.form.get("mdp1")==request.form.get("mdp2"):c.execute("UPDATE users SET mdp=? WHERE id=?",(request.form.get("mdp1"),uid));c.commit();c.close();return redirect(f"/dash-prof/{eid}/{uid}")
 c.close();return render_template_string(S+"<div class=b><h2>Parametres Prof</h2><form method=POST><input type=password name=ancien required><input type=password name=mdp1 required><input type=password name=mdp2 required><button>CHANGER</button></form></div>")
@app.route("/dash-prof/<int:eid>/<int:uid>")
def dash_prof(eid,uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();classes=[safe(u,"prof_classe","")] if safe(u,"prof_classe","") else []
 for p in c.execute("SELECT * FROM profs WHERE ecole=? AND nom=?",(eid,u["nom"])).fetchall():
  if safe(p,"classe","") not in classes and safe(p,"classe",""):classes.append(safe(p,"classe",""))
 c.close();h=f"<div style='text-align:center;padding:15px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1><h2>Prof {u['prenom']} {u['nom']}</h2><p>{u['identifiant']}</p>"
 for cl in classes:h+=f"<a href='/prof-classe/{eid}/{uid}?classe={cl}'><button style='padding:20px;width:100%;background:#7b1fa2;color:#fff;border:none;border-radius:14px;margin:10px 0'>{cl}</button></a>"
 return h+f"<a href='/changer-mon-mdp-prof/{eid}/{uid}'>Parametres</a></div>"
@app.route("/prof-classe/<int:eid>/<int:uid>")
def prof_classe(eid,uid):
 cl=request.args.get("classe","");c=db();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?",(eid,cl)).fetchall();c.close();h=f"<div class=b><h2>{cl}</h2>"
 for el in els:h+=f"<p><b>{el['nom']} {el['prenom']}</b> <a href='/prof-note/{eid}/{uid}/{el['id']}'>Note</a></p>"
 return render_template_string(S+h+f"<a href=/dash-prof/{eid}/{uid}>Retour</a></div>")
@app.route("/prof-note/<int:eid>/<int:uid>/<int:eleve_id>",methods=["GET","POST"])
def prof_note(eid,uid,eleve_id):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();el=c.execute("SELECT * FROM eleves WHERE id=?",(eleve_id,)).fetchone()
 if request.method=="POST":
  mat=safe(u,"prof_matiere","") if safe(u,"prof_matiere","") not in ["","Toutes matieres"] else request.form.get("matiere") or "Francais";c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,eleve_id,mat,float(request.form.get("note") or 0),request.form.get("type_note") or "cours"));c.commit();c.close();return redirect(f"/prof-classe/{eid}/{uid}?classe={el['classe']}")
 c.close();form=f"<select name=matiere>{MATIERES}</select>" if est_primaire(el["classe"]) else "<select name=type_note><option value='cours'>Cours</option><option value='composition'>Composition</option></select>"
 return render_template_string(S+f"<div class=b><h2>{el['nom']} /{sur_quoi(el['classe'])}</h2><form method=POST>{form}<input name=note required><button>ENREGISTRER</button></form></div>")
@app.route("/dash/<int:eid>")
def dash(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if not e:c.close();return redirect("/liste")
 nb=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0];np=c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?",(eid,)).fetchone()[0];tot=c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0] or 0;ret=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=? AND (total-paye)>0",(eid,)).fetchone()[0];c.close()
 def btn(u,t,col="#1a73e8"):return f"<a href='{u}'><button style='width:100%;padding:16px;margin:8px 0;background:{col};color:#fff;border:none;border-radius:12px;font-size:18px;font-weight:bold'>{t}</button></a>"
 h=f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:15px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1>{logo_html(e,90)}<h2>{e['nom']}</h2><p>Bienvenue - {role.upper()}</p><div style='display:flex;gap:10px'><div style='background:#e3f2fd;padding:15px;border-radius:15px;flex:1'><h2>{nb}</h2><p>Eleves</p></div><div style='background:#fff3e0;padding:15px;border-radius:15px;flex:1'><h2>{np}</h2><p>Profs</p></div><div style='background:#e8f5e9;padding:15px;border-radius:15px;flex:1'><h2>{tot} GNF</h2><p>Recettes</p></div></div>"
 if role in ["pdg","comptable"]:h+=btn(f"/eleve/{eid}?role={role}","+ INSCRIRE UN ELEVE","#2e7d32")
 if role in ["pdg","directeur"]:h+=btn(f"/inscrire-prof/{eid}","+ INSCRIRE UN PROF")
 if role in ["pdg","directeur"]:h+="<div style='background:#e3f2fd;padding:16px;border-radius:15px;margin:12px 0;text-align:left'><h3>1 - DIRECTEUR</h3>"+btn(f"/eleves/{eid}?role={role}","Voir Eleves par Classe")+btn(f"/profs/{eid}?role={role}","Voir Profs par Classe")+btn(f"/resultats/{eid}?role={role}","Resultats")+btn(f"/classement/{eid}?role={role}","🏆 Classement","#7b1fa2")+btn(f"/bulletins/{eid}?role={role}","Bulletins par Classe")+btn(f"/archives/{eid}?role={role}","📁 ARCHIVES","#795548")+"</div>"
 if role in ["pdg","comptable"]:h+="<div style='background:#e8f5e9;padding:16px;border-radius:15px;margin:12px 0;text-align:left'><h3>2 - COMPTABLE</h3>"+btn(f"/paiements/{eid}?role={role}","Gerer Paiements Oct-Juin","#2e7d32")+btn(f"/recus/{eid}?role={role}","Recus")+btn(f"/retards/{eid}?role={role}",f"Retards ({ret})")+btn(f"/eleve/{eid}?role={role}","+ Inscrire un eleve")+btn(f"/archives/{eid}?role={role}","📁 ARCHIVES Paiements","#795548")+"</div>"
 if role=="pdg":h+=f"<div style='background:#fff3e0;padding:16px;border-radius:15px;margin:12px 0;text-align:left'><h3>3 - PDG / FONDATEUR</h3><p>Identifiant PDG : <b>{safe(e,'pdg_identifiant','')}</b><br>Code ecole : <b>{code_ecole_de(e)}</b></p>"+btn(f"/archives/{eid}?role=pdg","📁 ARCHIVES","#795548")+btn(f"/identifiant-pdg/{eid}","💼 Compte Fondateur PRIVE","#ef6c00")+btn(f"/changer-logo/{eid}","🖼️ Changer Logo","#009688")+btn(f"/inscrire-directeur/{eid}","+ Directeur","#ef6c00")+btn(f"/inscrire-comptable/{eid}","+ Comptable","#ef6c00")+btn(f"/inscrire-prof/{eid}","+ Professeur","#7b1fa2")+btn(f"/utilisateurs/{eid}","👥 Utilisateurs","#333")+btn(f"/demandes-paiement/{eid}","💰 Demandes Paiement VALIDER","red")+btn(f"/abonnement/{eid}","Voir Abonnement")+btn(f"/statistiques/{eid}","Statistiques")+"</div>"
 return h+btn(f"/parametres/{eid}/{role}","⚙️ Parametres","#333")+btn(f"/choisir-role/{eid}","Changer d'utilisateur","#666")+btn("/logout","Deconnexion","red")+"</div>"
@app.route("/eleves/<int:eid>")
def eleves_liste(eid):
 role=request.args.get("role","pdg");f=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,f+"%")).fetchall() if f else c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();g={}
 for r in rows:g.setdefault(r["classe"],[]).append(r)
 h=f"<div class=b>{logo_html(ec,80)}<h2>Eleves par Classe</h2><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes</option>"+"".join(f"<option {'selected' if x==f else ''}>{x}</option>" for x in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form>"
 if f:h+=f"<a class=btn href='/imprimer-liste/{eid}?classe={f}'>LISTE {f}</a>"
 for cl in sorted(g):h+=f"<h3 class=classe>{cl}</h3>"+"".join(f"<p><b>{r['nom']} {r['prenom']}</b> {safe(r,'matricule','')} {r['paye']}/{r['total']} <a href=/bulletin/{r['id']}>Bulletin</a></p>" for r in g[cl])
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/imprimer-liste/<int:eid>")
def imprimer_liste(eid):
 cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall();c.close()
 return render_template_string(S+f"<div class=b>{logo_html(ec,80)}<h2>{ec['nom'] if ec else ''}</h2><h3>Liste {cl}</h3><table><tr><th>N</th><th>Nom</th><th>Matricule</th></tr>"+"".join(f"<tr><td>{i}</td><td>{r['nom']} {r['prenom']}</td><td>{safe(r,'matricule','')}</td></tr>" for i,r in enumerate(rows,1))+"</table><button onclick='window.print()'>TELECHARGER</button></div>")
@app.route("/classement/<int:eid>")
def classement(eid):
 role=request.args.get("role","pdg");cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall() if cl else [];res=sorted([(el,moyenne_eleve(c,el["id"],el["classe"])) for el in els],key=lambda x:x[1],reverse=True);c.close()
 h=f"<div class=b>{logo_html(ec,90)}<h2>🏆 Classement</h2><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Choisir</option>"+"".join(f"<option {'selected' if x==cl else ''}>{x}</option>" for x in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form>"
 for i,(el,moy) in enumerate(res,1):h+=f"<p><b>{i} {el['nom']} {el['prenom']}</b> {moy}/{sur_quoi(cl)}</p>"
 return render_template_string(S+h+"<button onclick='window.print()'>TELECHARGER</button>"+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/paiements/<int:eid>",methods=["GET","POST"])
def paiements(eid):
 role=request.args.get("role","pdg");f=request.args.get("classe","");c=db()
 if request.method=="POST":
  elid=num(request.form.get("eleve"));mont=num(request.form.get("montant"))
  if elid and mont:c.execute("UPDATE eleves SET paye=paye+? WHERE id=?",(mont,elid));c.execute("INSERT INTO paiements(ecole,eleve,montant,date) VALUES(?,?,?,?)",(eid,elid,mont,str(date.today())));c.execute("INSERT INTO paiements_mois(ecole,eleve,mois,montant,date) VALUES(?,?,?,?,?)",(eid,elid,request.form.get("mois"),mont,str(date.today())));c.commit()
 rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,f+"%")).fetchall() if f else c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 h=f"<div class=b>{logo_html(ec,80)}<h2>Paiements</h2><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Toutes</option>"+"".join(f"<option {'selected' if x==f else ''}>{x}</option>" for x in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form><form method=POST><select name=eleve>"+"".join(f"<option value={r['id']}>{r['nom']} {r['classe']}</option>" for r in rows)+"</select><select name=mois>"+"".join(f"<option>{m}</option>" for m in MOIS_ANNEE)+"</select><input name=montant required><button>ENREGISTRER</button></form>"
 for r in rows:h+=f"<p><b>{r['nom']}</b> {r['classe']} {r['paye']}/{r['total']}</p><hr>"
 c.close();return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/eleve/<int:eid>",methods=["GET","POST"])
def eleve(eid):
 role=request.args.get("role","pdg");c=db();e0=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close();opts="".join(f"<option>{x}</option>" for x in classes_pour_ecole(e0))
 if request.method=="POST":
  cl=(request.form.get("classe") or "")+(request.form.get("salle") or "");c=db();mat=gen_matricule(c,eid,e0["nom"] if e0 else "ECOLE");cur=c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye,matricule,mdp) VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,request.form.get("nom"),request.form.get("prenom"),cl,request.form.get("parent"),request.form.get("tel"),num(request.form.get("total")),num(request.form.get("paye")),mat,request.form.get("mdp") or "1234"));elid=cur.lastrowid;c.commit();c.close();return redirect(f"/eleve-cree/{elid}")
 return render_template_string(S+f"<div class=b><h2>Inscrire eleve</h2><form method=POST><input name=nom placeholder='Nom' required><input name=prenom placeholder='Prenom' required><select name=classe>{opts}</select><select name=salle>{SALLE}</select><input name=parent placeholder='Parent' required><input name=tel placeholder='Tel parent' required><input name=total placeholder='Frais total'><input name=paye placeholder='Paye'><button>ENREGISTRER</button></form><a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/eleve-cree/<int:elid>")
def eleve_cree(elid):
 c=db();el=c.execute("SELECT * FROM eleves WHERE id=?",(elid,)).fetchone();c.close()
 return render_template_string(S+f"<div class=b><h2>✅ {el['prenom']} {el['nom']}</h2><p>Matricule :</p><h1 style='text-align:center;color:#7b1fa2'>{safe(el,'matricule','')}</h1><a class=btn href=/dash/{el['ecole']}?role=pdg>RETOUR</a></div>") if el else redirect("/")
@app.route("/profs/<int:eid>")
def profs(eid):
 role=request.args.get("role","pdg");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();rows=c.execute("SELECT * FROM profs WHERE ecole=?",(eid,)).fetchall();c.close();h=f"<div class=b>{logo_html(ec,80)}<h2>Profs</h2><a class=btn href=/inscrire-prof/{eid}>+ PROF</a>"
 for p in rows:h+=f"<p><b>{p['nom']} {safe(p,'prenom','')}</b> {safe(p,'matiere','')} {safe(p,'classe','')} <a style='color:red' href='/supprimer-prof/{p['id']}/{eid}'>SUPPRIMER</a></p>"
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/supprimer-prof/<int:pid>/<int:eid>")
def sup_prof(pid,eid):
 c=db();p=c.execute("SELECT * FROM profs WHERE id=?",(pid,)).fetchone()
 if p:c.execute("DELETE FROM profs WHERE id=?",(pid,));c.execute("DELETE FROM users WHERE ecole=? AND role='prof' AND nom=?",(eid,p["nom"]));c.commit()
 c.close();return redirect(f"/profs/{eid}?role=pdg")
@app.route("/resultats/<int:eid>",methods=["GET","POST"])
def resultats(eid):
 role=request.args.get("role","pdg");c=db();ev=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,num(request.form.get("eleve")),request.form.get("matiere"),float(request.form.get("note") or 0),request.form.get("type_note")));c.commit()
 ns=c.execute("SELECT notes.*,eleves.nom FROM notes JOIN eleves ON notes.eleve=eleves.id WHERE notes.ecole=?",(eid,)).fetchall();c.close()
 return render_template_string(S+f"<div class=b>{logo_html(ec,90)}<h2>Resultats</h2><form method=POST><select name=eleve>"+"".join(f"<option value={e['id']}>{e['nom']} {e['classe']}</option>" for e in ev)+f"</select><select name=matiere>{MATIERES}</select><select name=type_note><option value='cours'>Cours</option><option value='composition'>Composition</option></select><input name=note><button>ENREGISTRER</button></form><table>"+"".join(f"<tr><td>{n['nom']}</td><td>{n['matiere']}</td><td>{n['note']}</td></tr>" for n in ns)+f"</table><a href=/dash/{eid}?role={role}>Retour</a></div>")
def bulletin_html(c,el,ec,sem="1ER SEMESTRE"):
 lignes,tc,tco,tcp,tm,mg=calcul_bulletin(c,el["id"],el["classe"]);rang,tot=rang_eleve(c,el["ecole"],el["id"],el["classe"]);rows="".join(f"<tr><td>{i}</td><td>{m}</td><td>{cf}</td><td>{mc:.2f}</td><td>{mp:.2f}</td><td>{moy:.2f}</td></tr>" for i,(m,cf,mc,mp,moy) in enumerate(lignes,1));return f"<div style='border:1px solid #000;padding:12px;background:#fff'><div style='text-align:center'>{logo_html(ec,90)}<p>REPUBLIQUE DE GUINEE</p><h3>{ec['nom'] if ec else ''}</h3><h3>BULLETIN {sem}</h3></div><p>{safe(el,'matricule','')} <b>{el['prenom']} {el['nom']}</b> {el['classe']}</p><table><tr><th>N</th><th>Matiere</th><th>Coef</th><th>Cours</th><th>Compo</th><th>Moy</th></tr>{rows}</table><p><b>{mg:.2f}/{sur_quoi(el['classe'])} Rang {rang}/{tot} {mention(mg)}</b></p></div>"
@app.route("/bulletin/<int:eid>")
def bulletin(eid):
 c=db();el=c.execute("SELECT * FROM eleves WHERE id=?",(eid,)).fetchone()
 if not el:c.close();return redirect("/liste")
 ec=c.execute("SELECT * FROM ecoles WHERE id=?",(el["ecole"],)).fetchone();html=bulletin_html(c,el,ec,request.args.get("semestre","1ER SEMESTRE"));c.close()
 return render_template_string(S+f"<div class=b>{html}<button onclick='window.print()'>TELECHARGER</button><a href=/dash/{el['ecole']}>Retour</a></div>")
@app.route("/bulletins/<int:eid>")
def bulletins(eid):
 role=request.args.get("role","pdg");cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall() if cl else [];c.close()
 h=f"<div class=b>{logo_html(ec,80)}<h2>Bulletins</h2><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Choisir</option>"+"".join(f"<option {'selected' if x==cl else ''}>{x}</option>" for x in classes_pour_ecole(ec))+f"</select><input type=hidden name=role value={role}></form>"+"".join(f"<p>{el['nom']} {el['classe']} <a href=/bulletin/{el['id']}>Bulletin</a></p>" for el in els)
 return render_template_string(S+h+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/recus/<int:eid>")
def recus(eid):
 role=request.args.get("role","pdg");c=db();rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND paye>0",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b><h2>Recus</h2>"+"".join(f"<p>{r['nom']} {safe(r,'matricule','')} {r['paye']}/{r['total']}</p>" for r in rows)+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/retards/<int:eid>")
def retards(eid):
 role=request.args.get("role","pdg");c=db();rows=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b><h2>Retards</h2>"+"".join(f"<p>{r['nom']} {r['classe']} reste {(r['total'] or 0)-(r['paye'] or 0)}</p>" for r in rows if (r['total'] or 0)>(r['paye'] or 0))+f"<a href=/dash/{eid}?role={role}>Retour</a></div>")
@app.route("/statistiques/<int:eid>")
def stats(eid):
 c=db();nb=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0];np=c.execute("SELECT COUNT(*) FROM profs WHERE ecole=?",(eid,)).fetchone()[0];tot=c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0] or 0;c.close();return render_template_string(S+f"<div class=b><h2>Statistiques</h2><p>{nb} eleves<br>{np} profs<br>{tot} GNF</p><a href=/dash/{eid}?role=pdg>Retour</a></div>")
@app.route("/supprimer_ecole/<int:eid>",methods=["GET","POST"])
def sup_ecole(eid):
 if request.method=="POST" and request.form.get("code")=="PDG271108":
  c=db()
  for t in ["ecoles","eleves","profs","notes","users","paiements","paiements_mois","archives"]:c.execute(f"DELETE FROM {t} WHERE {'id' if t=='ecoles' else 'ecole'}=?",(eid,))
  c.commit();c.close();return redirect("/liste")
 return render_template_string(S+"<div class=b><h2>Supprimer l'ecole</h2><form method=POST><input type=password name=code placeholder='Code PDG' required><button style='background:red'>SUPPRIMER</button></form><a href=/liste>Retour</a></div>")
@app.route("/demandes-paiement/<int:eid>")
def demandes(eid):
 c=db();rows=c.execute("SELECT * FROM demandes_paiement WHERE statut='en_attente'").fetchall();c.close();h="<div style='padding:15px;font-family:Arial'><h2>Demandes Paiement</h2>"
 for r in rows:h+=f"<p><b>{r['nom_ecole']}</b> {r['montant']} GNF<br>Code: {r['code']} Tel: {r['tel_envoyeur']}</p><a href='/valider-paiement/{r['id']}/{eid}'>VALIDER</a> &nbsp; <a href='/refuser-paiement/{r['id']}/{eid}'>REFUSER</a><hr>"
 return h+f"<a href='/dash/{eid}?role=pdg'>Retour</a></div>"
@app.route("/valider-paiement/<int:did>/<int:eid>")
def valider(did,eid):
 c=db();c.execute("UPDATE demandes_paiement SET statut='valide' WHERE id=?",(did,));c.commit();c.close();return redirect(f"/demandes-paiement/{eid}")
@app.route("/refuser-paiement/<int:did>/<int:eid>")
def refuser(did,eid):
 c=db();c.execute("UPDATE demandes_paiement SET statut='refuse' WHERE id=?",(did,));c.commit();c.close();return redirect(f"/demandes-paiement/{eid}")
if __name__=="__main__":
 app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))