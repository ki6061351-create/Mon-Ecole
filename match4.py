code = '''
@app.route('/matieres-pdg')
def matieres_pdg():
    h=""
    for classe,liste in MATIERES.items():
        h+="<h2>"+classe+"</h2><ol>"
        for m in liste:
            h+="<li>"+m+"</li>"
        h+="</ol>"
    return page("Matieres PDG",h)
'''
s=open('app.py',encoding='utf-8').read()
# deplacer le bloc matieres avant le lancement du serveur
i=s.find("# === MATIERES PDG ===")
bloc=s[i:]
s=s[:i]
if '/matieres-pdg' not in bloc:
    bloc=bloc+code
j=s.find("if __name__")
s=s[:j]+bloc+"\n"+s[j:]
open('app.py','w',encoding='utf-8').write(s)
print('OK page matieres')