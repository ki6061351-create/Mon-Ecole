s=open('app.py',encoding='utf-8').read()
old="var MA={{'Primaire':"
assert old in s,'introuvable'
s=s.replace(old,"var MA={{'Maternelle':['Toutes les matieres'],'Primaire':",1)
open('app.py','w',encoding='utf-8').write(s)
print('OK maternelle toutes les matieres')