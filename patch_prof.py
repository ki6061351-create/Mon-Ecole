import pathlib, re
p = pathlib.Path('templates/inscrire_prof.html')
s = p.read_text(encoding='utf-8')
s = re.sub(r'<script>.*?</script>', '', s, flags=re.S)
s = re.sub(r'<br>Cycle : <select id="cycle".*?</select>', '', s)
for opt in ['Petite Section','Moyenne Section','Grande Section']:
    if f'<option>{opt}</option>' not in s:
        s = s.replace('<option>Terminale</option></select>', f'<option>Terminale</option><option>{opt}</option></select>')
matieres = ['Logico-maths','Langage','Écriture','Coloriage','Récitation/Chant','Exercice sensoriel','Devoir','Lecture','Calcul','Dessin','Science d\'observation','Rédaction','Dictée','ECM','Géographie','Philosophie','Économie','Géologie']
for opt in matieres:
    if f'<option>{opt}</option>' not in s:
        s = s.replace('<option>Biologie</option>', f'<option>Biologie</option><option>{opt}</option>', 1)
s = s.replace('<select name="classe">', '<select name="classe" onchange="filtrerMatieres()">')
cycle = '<br>Cycle : <select id="cycle" onchange="filtrer()"><option>Maternelle</option><option>Primaire</option><option>Collège</option><option>Lycée</option></select>'
s = s.replace('Classe :', cycle + '<br>Classe :', 1)
script = """<script>
const CLASSES = {'Maternelle':['Petite Section','Moyenne Section','Grande Section'],'Primaire':['1ère Année','2ème Année','3ème Année','4ème Année','5ème Année','6ème Année'],'Collège':['7ème Année','8ème Année','9ème Année','10ème Année'],'Lycée':['11ème Année','12ème Année','Terminale']};
const MAT = {'Maternelle':['Logico-maths','Langage','Écriture','Coloriage','Récitation/Chant','Exercice sensoriel','Devoir'],'Primaire12':['Lecture','Langage','Exercice sensoriel','Calcul','Récitation/Chant','Dessin','Écriture'],'Primaire34':['Lecture','Langage','Calcul','Récitation/Chant','Dessin','Écriture','Géographie','Histoire','Science d\\'observation','Rédaction','Dictée'],'Primaire56':['Lecture','Langage','Calcul','Récitation/Chant','Dessin','Écriture','Géographie','Histoire','Science d\\'observation','Rédaction','Dictée','ECM'],'Collège':['Maths','Dictée','Rédaction','Anglais','Physique','Chimie','Biologie','Histoire','Géographie','ECM'],'Lycée':['Maths','Physique','Chimie','Biologie','Géologie','Français','Philosophie','Anglais','Économie','Histoire','Géographie']};
function filtrerMatieres(){let c=document.getElementById('cycle').value;let cl=document.querySelector('[name=classe]').value;let key=c;if(c=='Primaire'){key=(cl=='1ère Année'||cl=='2ème Année')?'Primaire12':(cl=='5ème Année'||cl=='6ème Année')?'Primaire56':'Primaire34';}let ma=document.querySelector('[name=matiere]');[...ma.options].forEach(o=>o.hidden=!MAT[key].includes(o.text));ma.selectedIndex=[...ma.options].findIndex(o=>!o.hidden);}
function filtrer(){let c=document.getElementById('cycle').value;let cl=document.querySelector('[name=classe]');[...cl.options].forEach(o=>o.hidden=!CLASSES[c].includes(o.text));cl.selectedIndex=[...cl.options].findIndex(o=>!o.hidden);filtrerMatieres();}
window.onload = filtrer;
</script>"""
s = s.replace('</body>', script + '</body>')
p.write_text(s, encoding='utf-8')
print('OK maternelle primaire college lycee')
