import base64
s=open('app.py',encoding='utf-8').read()
s=s.replace('@app.route("/supprimer_ecole/<int:eid>")','@app.route("/supprimer_ecole/<int:eid>",methods=["GET","POST"])',1)
b=''
b+='ZGVmIHN1cF9lY29sZShlaWQpOgogICAgaWYgcmVxdWVzdC5t'
b+='ZXRob2QhPSJQT1NUIiBvciByZXF1ZXN0LmZvcm0uZ2V0KCJt'
b+='ZHAiKSE9TU9UX0RFX1BBU1NFX0FETUlOOgogICAgICAgIHJl'
b+='dHVybiAiPGZvcm0gbWV0aG9kPXBvc3Qgc3R5bGU9J2ZvbnQt'
b+='ZmFtaWx5OkFyaWFsO3BhZGRpbmc6MzBweCc+PGgzPk1vdCBk'
b+='ZSBwYXNzZSBQREcgcmVxdWlzPC9oMz48aW5wdXQgdHlwZT1w'
b+='YXNzd29yZCBuYW1lPW1kcCBwbGFjZWhvbGRlcj0nTW90IGRl'
b+='IHBhc3NlJyByZXF1aXJlZD4gPGJ1dHRvbiBzdHlsZT0nYmFj'
b+='a2dyb3VuZDpyZWQ7Y29sb3I6d2hpdGU7cGFkZGluZzo4cHgg'
b+='MTZweCc+U3VwcHJpbWVyIGRlZmluaXRpdmVtZW50PC9idXR0'
b+='b24+PC9mb3JtPiIKICAgIGM9ZGIoKQ=='
nouveau=base64.b64decode(b).decode()
ancien='def sup_ecole(eid):\n    c=db()'
if 'Mot de passe PDG requis' not in s:
    s=s.replace(ancien,nouveau,1)
open('app.py','w',encoding='utf-8').write(s)
print('OK verrou', 'Mot de passe PDG requis' in s)