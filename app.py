import os, random, base64, sqlite3
from flask import Flask, request, redirect, render_template_string
from datetime import date
app=Flask(__name__);app.secret_key="mon-ecole-secret-123"
ADMIN_ID="KABA-ADMIN";ADMIN_CODE="PDG271108"
def db():
 c=sqlite3.connect("ecole.db");c.row_factory=sqlite3.Row;return c
def init():
 c=db()
 c.execute("CREATE TABLE IF NOT EXISTS ecoles(id INTEGER PRIMARY KEY,nom TEXT,directeur TEXT,tel TEXT,ville TEXT,mdp TEXT,type_ecole TEXT DEFAULT 'Mixte',email TEXT DEFAULT '',logo TEXT DEFAULT '',ire TEXT DEFAULT '',dsee TEXT DEFAULT '',pdg_identifiant TEXT DEFAULT '',code_ecole TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS eleves(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,classe TEXT,parent TEXT,tel TEXT,total INTEGER,paye INTEGER,matricule TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS profs(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,matiere TEXT,tel TEXT,classe TEXT,cycle TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS notes(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,matiere TEXT,note REAL,type_note TEXT DEFAULT 'cours')")
 c.execute("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,ecole INTEGER,nom TEXT,prenom TEXT,tel TEXT,role TEXT,identifiant TEXT,mdp TEXT,prof_classe TEXT DEFAULT '',prof_matiere TEXT DEFAULT '',prof_cycle TEXT DEFAULT '')")
 c.execute("CREATE TABLE IF NOT EXISTS paiements(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS paiements_mois(id INTEGER PRIMARY KEY,ecole INTEGER,eleve INTEGER,mois TEXT,montant INTEGER,date TEXT)")
 c.execute("CREATE TABLE IF NOT EXISTS demandes_paiement(id INTEGER PRIMARY KEY,ecole INTEGER,nom_ecole TEXT,montant INTEGER,code TEXT,tel_envoyeur TEXT,statut TEXT,date TEXT)")
 for s in ["ALTER TABLE eleves ADD COLUMN matricule TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN type_ecole TEXT DEFAULT 'Mixte'","ALTER TABLE ecoles ADD COLUMN email TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN logo TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN ire TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN dsee TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN pdg_identifiant TEXT DEFAULT ''","ALTER TABLE ecoles ADD COLUMN code_ecole TEXT DEFAULT ''","ALTER TABLE notes ADD COLUMN type_note TEXT DEFAULT 'cours'","ALTER TABLE users ADD COLUMN prof_classe TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_matiere TEXT DEFAULT ''","ALTER TABLE users ADD COLUMN prof_cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN prenom TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN cycle TEXT DEFAULT ''","ALTER TABLE profs ADD COLUMN tel TEXT DEFAULT ''"]:
  try:c.execute(s)
  except:pass
 c.commit();c.close()
init()
S="<meta name='viewport' content='width=device-width,initial-scale=1'><style>body{font-family:Arial;padding:12px;background:#f5f5f5;font-size:18px;margin:0}.b{background:#fff;padding:20px;border-radius:14px;max-width:600px;margin:auto}input,select,textarea{width:100%;padding:16px;margin:8px 0;border:1px solid #ccc;border-radius:10px;font-size:18px;box-sizing:border-box}button,.btn{display:block;width:100%;padding:18px;margin:10px 0;background:#1a73e8;color:#fff;border:none;border-radius:12px;text-align:center;text-decoration:none;font-size:19px;font-weight:bold;box-sizing:border-box}table{width:100%;border-collapse:collapse}td,th{border:1px solid #ddd;padding:10px}h3.classe{background:#1a73e8;color:#fff;padding:14px;border-radius:10px}</style>"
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
SALLE="<option value=''>Pas de salle</option><option value=' A1'>A1</option><option value=' A2'>A2</option><option value=' SE'>SE</option><option value=' SM'>SM</option><option value=' SS'>SS</option>"
MATIERES="<option>Toutes matieres</option><option>Francais</option><option>Maths</option><option>Physique</option><option>Chimie</option><option>Biologie</option><option>Geologie</option><option>Philosophie</option><option>Anglais</option><option>Economie</option><option>Histoire</option><option>Geographie</option>"
def classe_base(cl):
 if not cl:return ""
 for s in [" A1"," A2"," SE"," SM"," SS"]:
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
 mat=(m or "").lower().strip().replace("é","e")
 if mat=="math":mat="maths"
 if mat in ["geo","histoire-geo"]:mat="geographie"
 for serie in ["SE","SM","SS"]:
  if (cl or "").endswith(" "+serie) and classe_base(cl) in ["11eme","12eme","Terminale"]:return COEF[serie].get(mat,1)
 return 2 if mat in ["maths","dictee"] else 1
def mention(m):return "Excellent" if m>=16 else "Tres Bien" if m>=14 else "Bien" if m>=12 else "Assez Bien" if m>=10 else "Passable" if m>=8 else "Insuffisant"
def calcul_bulletin(c,elid,cl):
 mats={}
 for n in c.execute("SELECT * FROM notes WHERE eleve=?",(elid,)).fetchall():mats.setdefault(n["matiere"],[]).append(n)
 lignes=[];tc=tm=0
 for m,ns in mats.items():
  cours=[x["note"] for x in ns if safe(x,"type_note","cours")=="cours"];compo=[x["note"] for x in ns if safe(x,"type_note","")=="composition"];mc=round(sum(cours)/len(cours),2) if cours else 0;mp=round(sum(compo)/len(compo),2) if compo else 0;moy=round((mc+mp)/2,2) if cours and compo else mc if cours else mp;cf=coef_matiere(m,cl);tc+=cf;tm+=moy*cf;lignes.append((m,cf,mc,mp,moy))
 return lignes,tc,0,0,tm,round(tm/tc,2) if tc else 0
def moyenne_eleve(c,i,cl):return calcul_bulletin(c,i,cl)[5]
def rang_eleve(c,eid,elid,cl):
 sc=sorted([(e["id"],calcul_bulletin(c,e["id"],e["classe"])[5]) for e in c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?",(eid,cl)).fetchall()],key=lambda x:x[1],reverse=True)
 for i,(x,_) in enumerate(sc,1):
  if x==elid:return i,len(sc)
 return 0,len(sc)
@app.errorhandler(404)
def nf(e):return f"<div style='text-align:center;padding:30px'><h2>Page introuvable</h2><p>{request.path}</p><a href='/liste'>Retour</a></div>",404
@app.route("/admin-kaba",methods=["GET","POST"])
def admin_kaba():
 msg=""
 if request.method=="POST":
  if (request.form.get("identifiant") or "").strip().upper()!=ADMIN_ID or request.form.get("code")!=ADMIN_CODE:msg="<p style='color:red'>Identifiant ou code faux. Reserve a Kairaba.</p>"
  else:
   c=db();act=request.form.get("action");did=num(request.form.get("did"))
   if act in ["valide","refuse"] and did:c.execute("UPDATE demandes_paiement SET statut=? WHERE id=?",(act,did));c.commit()
   rows=c.execute("SELECT * FROM demandes_paiement ORDER BY id DESC").fetchall();ecoles=c.execute("SELECT * FROM ecoles").fetchall();c.close()
   h="<div class=b><h2>🔐 ADMIN KABA EDU</h2><p>Toi seul peux valider.</p><h3>Demandes de paiement</h3>"
   for r in rows:
    h+=f"<p><b>{r['nom_ecole']}</b><br>{r['montant']} GNF - {r['date']}<br>Reference SMS: {r['code']}<br>Tel: {r['tel_envoyeur']}<br>Statut: <b>{r['statut']}</b></p>"
    if r['statut']=='en_attente':h+=f"<form method=POST><input type=hidden name=identifiant value='{ADMIN_ID}'><input type=hidden name=code value='{ADMIN_CODE}'><input type=hidden name=did value='{r['id']}'><button name=action value='valide' style='background:green'>✅ VALIDER</button><button name=action value='refuse' style='background:red'>❌ REFUSER</button></form>"
    h+="<hr>"
   h+="<h3>Toutes les ecoles</h3>"+"".join(f"<p>{e['nom']} - {e['directeur']} - {e['tel']} - {safe(e,'type_ecole','')}</p>" for e in ecoles)+"<a href=/>Retour</a></div>"
   return render_template_string(S+h)
 return render_template_string(S+f"<div class=b><h2>🔐 ADMIN KABA EDU</h2><p>Reserve au proprietaire.</p>{msg}<form method=POST><input name=identifiant placeholder='Identifiant admin' required><input type=password name=code placeholder='Code secret admin' required><button>ENTRER ADMIN</button></form><a href=/>Retour</a></div>")
@app.route("/abonnement")
@app.route("/abonnement/<int:eid>")
def abonnement(eid=None):
 eid=eid or 1;c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close()
 def box(t,d,mois,an,col):return f"<div style='border:2px solid {col};padding:20px;border-radius:15px;margin:10px'><h3>{t}</h3><p>{d}</p><h2>{mois} GNF/mois</h2><p>{an} GNF/an</p><a href='/payer/{eid}/{mois.replace('.','')}'><button style='padding:18px;width:100%;background:{col};color:#fff;border:none;border-radius:12px;font-weight:bold;margin:5px 0'>PAYER {mois}</button></a><a href='/payer/{eid}/{an.replace('.','')}'><button style='padding:18px;width:100%;background:{col};color:#fff;border:none;border-radius:12px;font-weight:bold'>ANNEE {an}</button></a></div>"
 return f"<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1><h2>Abonnement</h2><p>{e['nom'] if e else ''}</p>"+box("🏫 PETITE","1 cycle","100.000","800.000","#2e7d32")+box("🏫🏫 MOYENNE","2 cycles","200.000","1.600.000","#1976d2")+box("🎓 GRANDE","Tout","300.000","2.400.000","#ef6c00")+f"<a href='/dash/{eid}?role=pdg'>Retour</a></div>"
@app.route("/payer/<int:eid>/<int:montant>",methods=["GET","POST"])
def payer(eid,montant):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":
  c.execute("INSERT INTO demandes_paiement(ecole,nom_ecole,montant,code,tel_envoyeur,statut,date) VALUES(?,?,?,?,?,?,?)",(eid,e['nom'] if e else '',montant,request.form.get("code") or "",request.form.get("tel") or "",'en_attente',str(date.today())));c.commit();c.close();return f"<div style='text-align:center;padding:30px'><h2>✅ Demande envoyee</h2><p>Kairaba va confirmer.</p><a href='/dash/{eid}?role=pdg'>Retour</a></div>"
 c.close();return render_template_string(S+f"<div class=b><h2>Payer {montant} GNF</h2><p>1. Envoie l'argent sur Orange Money <b>623 96 27 90</b> KAIRABA KABA</p><p>2. Dans le SMS Orange, copie la <b>Reference</b>, exemple CI261222.1448.B78480</p><p style='color:red'><b>Ne mets jamais ton code secret Orange Money</b></p><form method=POST><input name=tel required placeholder='Ton numero qui a envoye'><input name=code required placeholder='Reference SMS Orange'><button>J'AI PAYE</button></form></div>")
@app.route("/")
def home():return "<meta name='viewport' content='width=device-width,initial-scale=1'><div style='text-align:center;padding:25px;font-family:Arial;max-width:500px;margin:auto'><h1 style='color:#1a237e;font-size:38px'>🎓 KABA EDU</h1><h2>Bienvenue</h2><a href='/inscrire-ecole'><button style='padding:20px;background:#2e7d32;color:#fff;border:none;border-radius:14px;width:100%;margin:8px 0;font-weight:bold'>Commencer Gratuitement</button></a><a href='/liste'><button style='padding:20px;background:#1976d2;color:#fff;border:none;border-radius:14px;width:100%;font-weight:bold'>Se Connecter</button></a></div>"
@app.route("/inscrire-ecole",methods=["GET","POST"])
def inscrire_ecole():
 if request.method=="POST":
  ident=(request.form.get("pdg_identifiant") or "").strip().upper() or gen_pdg(request.form.get("nom"));c=db();cur=c.execute("INSERT INTO ecoles(nom,directeur,tel,ville,mdp,type_ecole,email,logo,ire,dsee,pdg_identifiant,code_ecole) VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",(request.form.get("nom") or "",request.form.get("directeur") or "",request.form.get("tel") or "",request.form.get("ville") or "",request.form.get("mdp") or "1234",request.form.get("type_ecole") or "Mixte",request.form.get("email") or "",logo_data_url(),request.form.get("ire") or "",request.form.get("dsee") or "",ident,request.form.get("code_ecole") or "1234"));eid=cur.lastrowid;c.commit();c.close();return redirect(f"/identifiant-pdg/{eid}")
 return render_template_string(S+"<div class=b><h2>Creer mon ecole</h2><form method=POST enctype='multipart/form-data'><input name=nom placeholder='Nom ecole' required><input name=directeur placeholder='Fondateur / PDG' required><input name=pdg_identifiant placeholder='Identifiant PDG prive' required><input type=password name=mdp placeholder='Mot de passe PDG prive (fondateur seul)' required><input type=password name=code_ecole placeholder='Code de l ecole (directeur, comptable, profs)' required><input name=tel placeholder='Tel' required><input name=ville placeholder='Ville'><input name=email placeholder='Email'><input type=file name=logo_file accept='image/*'><input name=ire placeholder='IRE/DPE'><input name=dsee placeholder='DSEE'><select name=type_ecole><option value='Primaire'>Primaire</option><option value='Primaire-College'>Primaire/College</option><option value='Mixte' selected>Mixte</option></select><button>CREER MON ECOLE</button></form></div>")
@app.route("/identifiant-pdg/<int:eid>",methods=["GET","POST"])
def ident_pdg(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  ident=(request.form.get("pdg_identifiant") or "").strip().upper();mdp=request.form.get("mdp") or "";code_ec=request.form.get("code_ecole") or safe(e,"code_ecole","")
  if request.form.get("ancien")!=(e["mdp"] or "1234"):msg="<p style='color:red'>Ancien mot de passe PDG faux</p>"
  elif not ident or len(mdp)<4 or mdp!=request.form.get("mdp2"):msg="<p style='color:red'>Erreur</p>"
  elif code_ec and code_ec==mdp:msg="<p style='color:red'>Code ecole et mot de passe PDG doivent etre differents</p>"
  else:c.execute("UPDATE ecoles SET pdg_identifiant=?,mdp=?,code_ecole=? WHERE id=?",(ident,mdp,code_ec,eid));c.commit();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg="<p style='color:green'>✅ Enregistre</p>"
 if not safe(e,"pdg_identifiant",""):c.execute("UPDATE ecoles SET pdg_identifiant=? WHERE id=?",(gen_pdg(e["nom"]),eid));c.commit();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 c.close();return render_template_string(S+f"<div class=b><h2>💼 Compte PDG prive</h2><h1 style='text-align:center;color:#ef6c00'>{safe(e,'pdg_identifiant','')}</h1>{msg}<form method=POST><input name=pdg_identifiant required placeholder='Identifiant PDG'><input type=password name=ancien required placeholder='Ancien mot de passe PDG'><input type=password name=mdp required placeholder='Nouveau mot de passe PDG prive'><input type=password name=mdp2 required placeholder='Confirmer PDG'><input type=password name=code_ecole placeholder='Code ecole pour tous (different du PDG)'><button>ENREGISTRER</button></form><a class=btn href=/connexion/{eid}>ENTRER</a></div>")
@app.route("/changer-logo/<int:eid>",methods=["GET","POST"])
def changer_logo(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone()
 if request.method=="POST":
  logo=logo_data_url()
  if logo:c.execute("UPDATE ecoles SET logo=? WHERE id=?",(logo,eid));c.commit()
  c.close();return redirect(f"/dash/{eid}?role=pdg")
 c.close();return render_template_string(S+f"<div class=b>{logo_html(e,100)}<form method=POST enctype='multipart/form-data'><input type=file name=logo_file required><button>CHANGER</button></form></div>")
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
 if request.method=="POST":
  code=request.form.get("mdp") or "";vrai=safe(e,"code_ecole","") or (e["mdp"] or "1234")
  if code==vrai:c.close();return redirect(f"/choisir-role/{eid}")
  msg="<p style='color:red'>Code ecole faux</p>"
 c.close();return render_template_string(S+f"<div class=b><h2>{e['nom']}</h2>{msg}<form method=POST><input type=password name=mdp required placeholder='Code de l ecole'><button>ENTRER</button></form><a href=/oublie-mdp-ecole/{eid}>Oublie ?</a></div>")
@app.route("/oublie-mdp-ecole/<int:eid>",methods=["GET","POST"])
def oublie(eid):
 c=db();msg=""
 if request.method=="POST":
  if request.form.get("code")!=ADMIN_CODE:msg="<p style='color:red'>Code faux, appelle 623 96 27 90</p>"
  elif len(request.form.get("mdp1") or "")<4 or request.form.get("mdp1")!=request.form.get("mdp2"):msg="<p style='color:red'>Erreur</p>"
  else:c.execute("UPDATE ecoles SET mdp=? WHERE id=?",(request.form.get("mdp1"),eid));c.commit();c.close();return redirect(f"/connexion/{eid}")
 c.close();return render_template_string(S+f"<div class=b><h2>Oublie PDG</h2>{msg}<form method=POST><input name=code required placeholder='Code secret'><input type=password name=mdp1 required><input type=password name=mdp2 required><button>REINITIALISER</button></form></div>")
@app.route("/parametres/<int:eid>/<role>",methods=["GET","POST"])
def parametres(eid,role):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  p1=request.form.get("mdp1") or ""
  if role=="pdg" and request.form.get("ancien")==(e["mdp"] or "1234"):
   ident=(request.form.get("pdg_identifiant") or "").strip().upper() or safe(e,"pdg_identifiant","");code_ec=request.form.get("code_ecole") or safe(e,"code_ecole","");c.execute("UPDATE ecoles SET pdg_identifiant=?,mdp=?,code_ecole=? WHERE id=?",(ident,p1 or e["mdp"],code_ec,eid));c.commit();c.close();return redirect(f"/identifiant-pdg/{eid}")
  u=c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?",(eid,role,(request.form.get("identifiant") or "").strip().upper())).fetchone() if role!="pdg" else None
  if u and request.form.get("ancien")==(u["mdp"] or "") and len(p1)>=4 and p1==request.form.get("mdp2"):c.execute("UPDATE users SET mdp=? WHERE id=?",(p1,u["id"]));c.commit();c.close();return redirect(f"/dash/{eid}?role={role}")
  msg="<p style='color:red'>Erreur</p>"
 c.close()
 if role=="pdg":return render_template_string(S+f"<div class=b><h2>Parametres PDG</h2>{msg}<form method=POST><input name=pdg_identifiant value='{safe(e,'pdg_identifiant','')}'><input type=password name=ancien required placeholder='Ancien mot de passe PDG'><input type=password name=mdp1 placeholder='Nouveau mot de passe PDG prive'><input type=password name=mdp2 placeholder='Confirmer'><input type=password name=code_ecole placeholder='Code ecole pour tous'><button>CHANGER</button></form></div>")
 return render_template_string(S+f"<div class=b>{msg}<form method=POST><input name=identifiant required><input type=password name=ancien required><input type=password name=mdp1 required><input type=password name=mdp2 required><button>CHANGER</button></form></div>")
@app.route("/choisir-role/<int:eid>")
def choisir(eid):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close();return f"<div style='text-align:center;padding:20px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1><h2>{e['nom']}</h2>"+"".join(f"<a href='/login-role/{eid}/{r}'><button style='padding:20px;width:100%;background:{col};color:#fff;border:none;border-radius:14px;margin:10px 0;font-weight:bold'>{t}</button></a>" for r,t,col in [("directeur","DIRECTEUR","#1976d2"),("comptable","COMPTABLE","#2e7d32"),("prof","PROFESSEUR","#7b1fa2"),("pdg","PDG / FONDATEUR","#ef6c00")])+"</div>"
@app.route("/login-role/<int:eid>/<role>",methods=["GET","POST"])
def login_role(eid,role):
 c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();msg=""
 if request.method=="POST":
  ident=(request.form.get("identifiant") or "").strip().upper()
  if role=="pdg" and ident==safe(e,"pdg_identifiant","").upper() and (request.form.get("mdp") or "")==(e["mdp"] or "1234"):c.close();return redirect(f"/dash/{eid}?role=pdg")
  u=c.execute("SELECT * FROM users WHERE ecole=? AND role=? AND identifiant=?",(eid,role,ident)).fetchone() if role!="pdg" else None
  if u and not u["mdp"]:c.close();return redirect(f"/creer-mdp/{u['id']}")
  if u and u["mdp"]==(request.form.get("mdp") or ""):c.close();return redirect(f"/dash-prof/{eid}/{u['id']}") if role=="prof" else redirect(f"/dash/{eid}?role={role}")
  msg="<p style='color:red'>Faux</p>"
 c.close();return render_template_string(S+f"<div class=b><h2>{role.upper()}</h2>{msg}<form method=POST><input name=identifiant required placeholder='Identifiant'><input type=password name=mdp required placeholder='Mot de passe'><button>ENTRER</button></form></div>")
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
  nom=request.form.get("nom") or "";cycle=request.form.get("cycle") or "College";classe=(request.form.get("classe") or "")+(request.form.get("salle") or "");mat="Toutes matieres" if cycle in ["Maternelle","Primaire"] else request.form.get("matiere") or "";c=db();cur=c.execute("INSERT INTO users(ecole,nom,prenom,tel,role,identifiant,mdp,prof_classe,prof_matiere,prof_cycle) VALUES(?,?,?,?,?,?,?,?,?,?)",(eid,nom,request.form.get("prenom") or "",request.form.get("tel") or "","prof",gen_identifiant(nom),"",classe,mat,cycle));uid=cur.lastrowid;c.execute("INSERT INTO profs(ecole,nom,prenom,matiere,tel,classe,cycle) VALUES(?,?,?,?,?,?,?)",(eid,nom,request.form.get("prenom") or "",mat,request.form.get("tel") or "",classe,cycle));c.commit();c.close();return redirect(f"/identifiant-cree/{uid}")
 return render_template_string(S+f"<div class=b><h2>Professeur</h2><form method=POST><input name=nom required><input name=prenom required><input name=tel required><select name=cycle><option>Primaire</option><option>College</option><option>Lycee</option></select><select name=classe>{opts}</select><select name=salle>{SALLE}</select><select name=matiere>{MATIERES}</select><button>CREER</button></form></div>")
@app.route("/identifiant-cree/<int:uid>")
def ident_cree(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();c.close();return render_template_string(S+f"<div class=b><h1 style='text-align:center'>{u['identifiant']}</h1><a class=btn href=/creer-mdp/{uid}>CREER MOT DE PASSE</a></div>")
@app.route("/creer-mdp/<int:uid>",methods=["GET","POST"])
def creer_mdp(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
 if request.method=="POST" and len(request.form.get("mdp1") or "")>=4 and request.form.get("mdp1")==request.form.get("mdp2"):c.execute("UPDATE users SET mdp=? WHERE id=?",(request.form.get("mdp1"),uid));c.commit();c.close();return redirect(f"/login-role/{u['ecole']}/{u['role']}")
 c.close();return render_template_string(S+"<div class=b><form method=POST><input type=password name=mdp1 required><input type=password name=mdp2 required><button>TERMINER</button></form></div>")
@app.route("/utilisateurs/<int:eid>")
def utilisateurs(eid):
 c=db();rows=c.execute("SELECT * FROM users WHERE ecole=?",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b><h2>Utilisateurs</h2>"+"".join(f"<p>{u['nom']} {u['role']} {u['identifiant']}</p><a class=btn style='background:red' href='/reset-mdp/{u['id']}'>RESET</a>" for u in rows)+"</div>")
@app.route("/reset-mdp/<int:uid>",methods=["GET","POST"])
def reset_mdp(uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone()
 if request.method=="POST":c.execute("UPDATE users SET mdp=? WHERE id=?",(request.form.get("mdp1"),uid));c.commit();c.close();return redirect(f"/utilisateurs/{u['ecole']}")
 c.close();return render_template_string(S+"<div class=b><form method=POST><input type=password name=mdp1 required><button>CHANGER</button></form></div>")
@app.route("/dash-prof/<int:eid>/<int:uid>")
def dash_prof(eid,uid):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();cl=safe(u,"prof_classe","");c.close();return f"<div style='text-align:center;padding:20px'><h2>Prof {u['prenom']}</h2><a href='/prof-classe/{eid}/{uid}?classe={cl}'><button style='padding:20px;width:100%'>{cl}</button></a></div>"
@app.route("/prof-classe/<int:eid>/<int:uid>")
def prof_classe(eid,uid):
 cl=request.args.get("classe","");c=db();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe=?",(eid,cl)).fetchall();c.close();return render_template_string(S+f"<div class=b><h2>{cl}</h2>"+"".join(f"<p>{el['nom']} <a href='/prof-note/{eid}/{uid}/{el['id']}'>Note</a></p>" for el in els)+"</div>")
@app.route("/prof-note/<int:eid>/<int:uid>/<int:eleve_id>",methods=["GET","POST"])
def prof_note(eid,uid,eleve_id):
 c=db();u=c.execute("SELECT * FROM users WHERE id=?",(uid,)).fetchone();el=c.execute("SELECT * FROM eleves WHERE id=?",(eleve_id,)).fetchone()
 if request.method=="POST":
  mat=safe(u,"prof_matiere","") if safe(u,"prof_matiere","") not in ["","Toutes matieres"] else request.form.get("matiere") or "Francais";c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,eleve_id,mat,float(request.form.get("note") or 0),request.form.get("type_note") or "cours"));c.commit();c.close();return redirect(f"/prof-classe/{eid}/{uid}?classe={el['classe']}")
 c.close();return render_template_string(S+f"<div class=b><form method=POST><select name=matiere>{MATIERES}</select><select name=type_note><option value='cours'>Cours</option><option value='composition'>Composition</option></select><input name=note required><button>ENREGISTRER</button></form></div>")
@app.route("/dash/<int:eid>")
def dash(eid):
 role=request.args.get("role","pdg");c=db();e=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();nb=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0];tot=c.execute("SELECT SUM(paye) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0] or 0;c.close()
 def btn(u,t,col="#1a73e8"):return f"<a href='{u}'><button style='width:100%;padding:16px;margin:8px 0;background:{col};color:#fff;border:none;border-radius:12px;font-weight:bold'>{t}</button></a>"
 h=f"<div style='text-align:center;padding:15px;font-family:Arial;max-width:500px;margin:auto'><h1>🎓 KABA EDU</h1>{logo_html(e,90)}<h2>{e['nom']}</h2><p>{role.upper()} {nb} eleves {tot} GNF</p>"
 if role in ["pdg","comptable"]:h+=btn(f"/eleve/{eid}?role={role}","+ ELEVE","#2e7d32")
 if role in ["pdg","directeur"]:h+="<div style='background:#e3f2fd;padding:16px;border-radius:15px'><h3>1-DIRECTEUR</h3>"+btn(f"/eleves/{eid}?role={role}","Eleves")+btn(f"/profs/{eid}","Profs")+btn(f"/resultats/{eid}","Resultats")+btn(f"/classement/{eid}","Classement")+btn(f"/bulletins/{eid}","Bulletins")+"</div>"
 if role in ["pdg","comptable"]:h+="<div style='background:#e8f5e9;padding:16px;border-radius:15px'><h3>2-COMPTABLE</h3>"+btn(f"/paiements/{eid}","Paiements","#2e7d32")+btn(f"/recus/{eid}","Recus")+btn(f"/retards/{eid}","Retards")+"</div>"
 if role=="pdg":h+=f"<div style='background:#fff3e0;padding:16px;border-radius:15px'><h3>3-PDG FONDATEUR</h3><p>{safe(e,'pdg_identifiant','')}</p>"+btn(f"/identifiant-pdg/{eid}","Identifiant PDG + Code ecole","#ef6c00")+btn(f"/changer-logo/{eid}","Logo","#009688")+btn(f"/inscrire-directeur/{eid}","+ Directeur","#ef6c00")+btn(f"/inscrire-comptable/{eid}","+ Comptable","#ef6c00")+btn(f"/inscrire-prof/{eid}","+ Professeur","#7b1fa2")+btn(f"/utilisateurs/{eid}","Utilisateurs","#333")+btn(f"/abonnement/{eid}","Voir Abonnement a payer")+btn(f"/statistiques/{eid}","Statistiques")+"</div>"
 return h+btn(f"/parametres/{eid}/{role}","Parametres","#333")+btn("/logout","Deconnexion","red")+"</div>"
@app.route("/eleves/<int:eid>")
def eleves_liste(eid):
 c=db();rows=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b><h2>Eleves</h2>"+"".join(f"<p>{r['nom']} {r['classe']} <a href=/bulletin/{r['id']}>Bulletin</a></p>" for r in rows)+"</div>")
@app.route("/classement/<int:eid>")
def classement(eid):
 cl=request.args.get("classe","");c=db();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();els=c.execute("SELECT * FROM eleves WHERE ecole=? AND classe LIKE ?",(eid,cl+"%")).fetchall() if cl else [];res=sorted([(el,moyenne_eleve(c,el["id"],el["classe"])) for el in els],key=lambda x:x[1],reverse=True);c.close();return render_template_string(S+"<div class=b><form method=GET><select name=classe onchange='this.form.submit()'><option value=''>Choisir</option>"+"".join(f"<option>{x}</option>" for x in classes_pour_ecole(ec))+"</select></form>"+"".join(f"<p>{i} {el['nom']} {moy}</p>" for i,(el,moy) in enumerate(res,1))+"</div>")
@app.route("/paiements/<int:eid>",methods=["GET","POST"])
def paiements(eid):
 c=db()
 if request.method=="POST":
  elid=num(request.form.get("eleve"));mont=num(request.form.get("montant"));c.execute("UPDATE eleves SET paye=paye+? WHERE id=?",(mont,elid));c.execute("INSERT INTO paiements_mois(ecole,eleve,mois,montant,date) VALUES(?,?,?,?,?)",(eid,elid,request.form.get("mois"),mont,str(date.today())));c.commit()
 rows=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b><form method=POST><select name=eleve>"+"".join(f"<option value={r['id']}>{r['nom']}</option>" for r in rows)+"</select><select name=mois>"+"".join(f"<option>{m}</option>" for m in MOIS_ANNEE)+"</select><input name=montant required><button>ENREGISTRER</button></form></div>")
@app.route("/eleve/<int:eid>",methods=["GET","POST"])
def eleve(eid):
 c=db();e0=c.execute("SELECT * FROM ecoles WHERE id=?",(eid,)).fetchone();c.close();opts="".join(f"<option>{x}</option>" for x in classes_pour_ecole(e0))
 if request.method=="POST":
  cl=(request.form.get("classe") or "")+(request.form.get("salle") or "");c=db();c.execute("INSERT INTO eleves(ecole,nom,prenom,classe,parent,tel,total,paye,matricule) VALUES(?,?,?,?,?,?,?,?,?)",(eid,request.form.get("nom"),request.form.get("prenom"),cl,request.form.get("parent"),request.form.get("tel"),num(request.form.get("total")),num(request.form.get("paye")),gen_matricule(c,eid,e0["nom"])));c.commit();c.close();return redirect(f"/eleves/{eid}")
 return render_template_string(S+f"<div class=b><form method=POST><input name=nom required><input name=prenom required><select name=classe>{opts}</select><select name=salle>{SALLE}</select><input name=parent required><input name=tel required><input name=total><input name=paye><button>ENREGISTRER</button></form></div>")
@app.route("/profs/<int:eid>")
def profs(eid):
 c=db();rows=c.execute("SELECT * FROM profs WHERE ecole=?",(eid,)).fetchall();c.close();return render_template_string(S+f"<div class=b><a class=btn href=/inscrire-prof/{eid}>+ PROF</a>"+"".join(f"<p>{p['nom']} {safe(p,'classe','')}</p>" for p in rows)+"</div>")
@app.route("/resultats/<int:eid>",methods=["GET","POST"])
def resultats(eid):
 c=db();ev=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall()
 if request.method=="POST":c.execute("INSERT INTO notes(ecole,eleve,matiere,note,type_note) VALUES(?,?,?,?,?)",(eid,num(request.form.get("eleve")),request.form.get("matiere"),float(request.form.get("note") or 0),request.form.get("type_note")));c.commit()
 c.close();return render_template_string(S+"<div class=b><form method=POST><select name=eleve>"+"".join(f"<option value={e['id']}>{e['nom']} {e['classe']}</option>" for e in ev)+f"</select><select name=matiere>{MATIERES}</select><select name=type_note><option value='cours'>Cours</option><option value='composition'>Composition</option></select><input name=note><button>ENREGISTRER</button></form></div>")
def bulletin_html(c,el,ec):
 lignes,tc,_,_,tm,mg=calcul_bulletin(c,el["id"],el["classe"]);rang,tot=rang_eleve(c,el["ecole"],el["id"],el["classe"]);rows="".join(f"<tr><td>{m}</td><td>{cf}</td><td>{mc}</td><td>{mp}</td><td>{moy}</td></tr>" for m,cf,mc,mp,moy in lignes);return f"<div style='border:1px solid #000;padding:12px'><div style='text-align:center'>{logo_html(ec,90)}<h3>{ec['nom']}</h3><h3>BULLETIN</h3></div><p><b>{el['prenom']} {el['nom']}</b> {el['classe']}</p><table><tr><th>Matiere</th><th>Coef</th><th>Cours</th><th>Compo</th><th>Moy</th></tr>{rows}</table><p><b>{mg}/{sur_quoi(el['classe'])} Rang {rang}/{tot}</b></p></div>"
@app.route("/bulletin/<int:eid>")
def bulletin(eid):
 c=db();el=c.execute("SELECT * FROM eleves WHERE id=?",(eid,)).fetchone();ec=c.execute("SELECT * FROM ecoles WHERE id=?",(el["ecole"],)).fetchone();html=bulletin_html(c,el,ec);c.close();return render_template_string(S+f"<div class=b>{html}<button onclick='window.print()'>TELECHARGER</button></div>")
@app.route("/bulletins/<int:eid>")
def bulletins(eid):
 c=db();rows=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b>"+"".join(f"<p>{r['nom']} <a href=/bulletin/{r['id']}>Bulletin</a></p>" for r in rows)+"</div>")
@app.route("/recus/<int:eid>")
def recus(eid):
 c=db();rows=c.execute("SELECT * FROM eleves WHERE ecole=? AND paye>0",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b>"+"".join(f"<p>{r['nom']} {r['paye']}</p>" for r in rows)+"</div>")
@app.route("/retards/<int:eid>")
def retards(eid):
 c=db();rows=c.execute("SELECT * FROM eleves WHERE ecole=?",(eid,)).fetchall();c.close();return render_template_string(S+"<div class=b>"+"".join(f"<p>{r['nom']} reste {(r['total'] or 0)-(r['paye'] or 0)}</p>" for r in rows if (r['total'] or 0)>(r['paye'] or 0))+"</div>")
@app.route("/statistiques/<int:eid>")
def stats(eid):
 c=db();nb=c.execute("SELECT COUNT(*) FROM eleves WHERE ecole=?",(eid,)).fetchone()[0];c.close();return render_template_string(S+f"<div class=b>{nb} eleves</div>")
@app.route("/supprimer_ecole/<int:eid>",methods=["GET","POST"])
def sup_ecole(eid):
 if request.method=="POST" and request.form.get("code")==ADMIN_CODE:
  c=db();c.execute("DELETE FROM ecoles WHERE id=?",(eid,));c.commit();c.close();return redirect("/liste")
 return render_template_string(S+"<div class=b><form method=POST><input type=password name=code required><button>SUPPRIMER</button></form></div>")
if __name__=="__main__":
 app.run(host="0.0.0.0",port=int(os.environ.get("PORT",5000)))