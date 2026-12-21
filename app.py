@app.route("/abonnement")
def abonnement():
    return """
    <!DOCTYPE html>
    <html lang="fr">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Abonnement KABA EDU</title>
        <style>
            body{font-family:Arial,sans-serif;background:#f4f6fb;margin:0;padding:20px;text-align:center}
            h2{color:#0b2a6b}
            .carte{background:white;border-radius:15px;padding:20px;margin:15px auto;max-width:400px;box-shadow:0 2px 10px rgba(0,0,0,0.1)}
            .petite{border:2px solid #2ecc71}
            .moyenne{border:3px solid #0b2a6b}
            .grande{border:2px solid #f1c40f;background:#fff8e1}
            .prix{font-size:26px;font-weight:bold;color:#0b2a6b}
            .annee{color:#555}
            .badge{background:#0b2a6b;color:white;padding:5px 12px;border-radius:20px;font-size:13px}
            button{width:100%;padding:15px;border:none;border-radius:10px;color:white;font-size:16px;font-weight:bold;cursor:pointer;margin-top:10px}
            .btn-vert{background:#2ecc71}
            .btn-bleu{background:#0b2a6b}
            .btn-or{background:#e67e22}
            a{text-decoration:none}
        </style>
    </head>
    <body>
        <h2>Payer Abonnement KABA EDU</h2>
        <p>Choisissez la taille de votre école</p>

        <div class="carte petite">
            <h3>🏫 PETITE ÉCOLE</h3>
            <p>1 seul cycle<br>Maternelle OU Primaire OU Collège</p>
            <div class="prix">150.000 GNF / mois</div>
            <p class="annee">ou <b>1.200.000 GNF / année</b><br><s>1.350.000 GNF</s> - Vous économisez 150.000 GNF</p>
            <a href="/payer?formule=petite-mois"><button class="btn-vert">Payer 150.000 GNF</button></a>
            <a href="/payer?formule=petite-annee"><button class="btn-vert">Payer l'année 1.200.000 GNF</button></a>
        </div>

        <div class="carte moyenne">
            <span class="badge">⭐ LE PLUS CHOISI</span>
            <h3>🏫🏫 ÉCOLE MOYENNE</h3>
            <p>2 cycles<br>Primaire + Collège par exemple</p>
            <div class="prix">250.000 GNF / mois</div>
            <p class="annee">ou <b>2.000.000 GNF / année</b><br><s>2.250.000 GNF</s> - Vous économisez 250.000 GNF</p>
            <a href="/payer?formule=moyenne-mois"><button class="btn-bleu">Payer 250.000 GNF</button></a>
            <a href="/payer?formule=moyenne-annee"><button class="btn-bleu">Payer l'année 2.000.000 GNF</button></a>
        </div>

        <div class="carte grande">
            <h3>🎓 GRANDE ÉCOLE</h3>
            <p>Primaire + Collège + Lycée SL / SS</p>
            <div class="prix">350.000 GNF / mois</div>
            <p class="annee">ou <b>2.800.000 GNF / année</b><br><s>3.150.000 GNF</s> - Vous économisez 350.000 GNF</p>
            <a href="/payer?formule=grande-mois"><button class="btn-or">Payer 350.000 GNF</button></a>
            <a href="/payer?formule=grande-annee"><button class="btn-or">Payer l'année 2.800.000 GNF</button></a>
        </div>

        <p>Paiement par Orange Money</p>
        <a href="/">⬅ Retour à l'accueil</a>
    </body>
    </html>
    """