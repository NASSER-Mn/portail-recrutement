# Configuration du vrai email de réinitialisation de mot de passe

Le module **Mot de passe oublié** génère déjà un vrai lien sécurisé Django avec `uid` et `token`.

Sans configuration SMTP, l’email s’affiche dans le terminal pour éviter les erreurs pendant le développement.
Pour recevoir ce lien dans une vraie boîte mail, il faut configurer un serveur SMTP.

## Option recommandée : Gmail

1. Activez la validation en deux étapes sur le compte Gmail utilisé pour envoyer les emails.
2. Créez un **mot de passe d'application** Gmail.
3. Dans PowerShell, avant `python manage.py runserver`, exécutez :

```powershell
$env:EMAIL_HOST="smtp.gmail.com"
$env:EMAIL_PORT="587"
$env:EMAIL_USE_TLS="True"
$env:EMAIL_HOST_USER="votreemail@gmail.com"
$env:EMAIL_HOST_PASSWORD="votre_mot_de_passe_application"
$env:DEFAULT_FROM_EMAIL="Hire Link <votreemail@gmail.com>"
python manage.py runserver
```

## Test

1. Ouvrez : `http://127.0.0.1:8000/password-reset/`
2. Saisissez l'email d'un utilisateur existant dans la base.
3. Vous recevrez un email avec un bouton **Réinitialiser mon mot de passe**.
4. Cliquez sur le lien reçu.
5. Définissez un nouveau mot de passe.

## Important

- Le lien envoyé sera un lien local du type `http://127.0.0.1:8000/password-reset-confirm/...` pendant le développement local.
- C'est normal : le site tourne sur votre ordinateur.
- Pour une version déployée, le lien utilisera le domaine réel du site.
- Ne mettez jamais le mot de passe SMTP directement dans le code source.
