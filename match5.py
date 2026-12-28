code = '''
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
'''
s=open('app.py',encoding='utf-8').read()
if 'REGLE PROFESSEURS PDG' not in s:
    j=s.find("if __name__")
    s=s[:j]+code+"\n"+s[j:]
    open('app.py','w',encoding='utf-8').write(s)
print('OK regle professeurs')