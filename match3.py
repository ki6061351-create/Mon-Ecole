code = '''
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
'''
s=open('app.py',encoding='utf-8').read()
if 'MATIERES PDG' not in s:
    open('app.py','a',encoding='utf-8').write(code)
print('OK matieres PDG')