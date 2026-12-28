import re
s=open('app.py',encoding='utf-8').read()
s=s.replace('"directeur_primaire":PRIMAIRE','"directeur_primaire":MATERNELLE+PRIMAIRE')
s=s.replace("'directeur_primaire':PRIMAIRE","'directeur_primaire':MATERNELLE+PRIMAIRE")
s=s.replace('directeur_primaire=PRIMAIRE','directeur_primaire=MATERNELLE+PRIMAIRE')
open('app.py','w',encoding='utf-8').write(s)
print('OK directeur maternelle+primaire')