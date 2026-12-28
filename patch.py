import re, shutil
shutil.copy('app.py','app_backup.py')
s=open('app.py',encoding='utf-8').read()
if 'ADMIN_PDG' in s:
    print('DEJA FAIT'); raise SystemExit

new_abo = '''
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
        c.execute("INSERT INTO paiements(ecole_id,montant,numero,reference,statut,duree) VALUES(?,?,?,?,?,?)",(eid,montant,request.form['numero'],request.form['reference'],'en_attente',duree))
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
'''

i=s.find('@app.route("/abonnement')
j=s.find('@app.route("/archives',i)
print('positions:',i,j)
if i<0 or j<0: raise SystemExit('PAS TROUVE, STOP')
s=s[:i]+new_abo.strip()+"\n\n"+s[j:]

admin = '''
# ADMIN_PDG
MOT_DE_PASSE_ADMIN='CHANGE_MOI'
def ensure_cols(c):
    for q in ["ALTER TABLE ecoles ADD COLUMN date_fin TEXT","ALTER TABLE paiements ADD COLUMN duree INTEGER DEFAULT 1"]:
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
    rows=c.execute("SELECT p.*,e.nom,e.type_ecole,e.date_fin FROM paiements p JOIN ecoles e ON e.id=p.ecole_id ORDER BY p.id DESC").fetchall()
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
    p=c.execute("SELECT * FROM paiements WHERE id=?",(pid,)).fetchone()
    if p and p['statut']!='confirme':
        e=c.execute("SELECT date_fin FROM ecoles WHERE id=?",(p['ecole_id'],)).fetchone()
        base=dt.date.today()
        if e['date_fin']:
            old=dt.date.fromisoformat(e['date_fin'])
            if old>base: base=old
        fin=base+dt.timedelta(days=30*(p['duree'] or 1))
        c.execute("UPDATE paiements SET statut='confirme' WHERE id=?",(pid,))
        c.execute("UPDATE ecoles SET date_fin=? WHERE id=?",(fin.isoformat(),p['ecole_id']))
        c.commit()
    return redirect('/admin-pdg')
'''

if "if __name__" in s:
    s=s.replace("if __name__", admin+"\nif __name__",1)
else:
    s+=admin
open('app.py','w',encoding='utf-8').write(s)
print('OK TERMINE')