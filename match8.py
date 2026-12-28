import re
s=open('app.py',encoding='utf-8').read()
s=re.sub(r'(directeur_primaire[^\n]*?return\s+)[A-Z_+\[\]]+',r'\1MATERNELLE+PRIMAIRE',s)
s=re.sub(r'(directeur_college[^\n]*?return\s+)[A-Z_+\[\]]+',r'\1COLLEGE',s)
s=re.sub(r'(censeur[^\n]*?return\s+)[A-Z_+\[\]]+',r'\1LYCEE',s)
s=re.sub(r'(proviseur[^\n]*?return\s+)[A-Z_+\[\]]+',r'\1COLLEGE+LYCEE',s)
s=s.replace('"directeur_primaire":PRIMAIRE','"directeur_primaire":MATERNELLE+PRIMAIRE')
open('app.py','w',encoding='utf-8').write(s)
print('OK proviseur college+lycee')