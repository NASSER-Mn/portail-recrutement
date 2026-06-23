<<<<<<< HEAD
# Portail de recrutement et de suivi des candidatures - Django

Version professionnelle pour PFA : authentification, rôles, offres, candidatures, upload CV, suivi des statuts, entretiens, évaluations, notifications et dashboards.

## Installation Windows / VS Code

```powershell
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Ouvrir : http://127.0.0.1:8000/

## Comptes de test

- Admin : `admin` / `admin12345`
- Recruteur : `recruteur` / `test12345`
- Candidat : `candidat` / `test12345`

## Modules inclus

- Gestion des utilisateurs et des rôles
- Publication et modification des offres
- Recherche et filtrage des offres
- Dépôt de candidature avec CV
- Consultation et suivi des candidatures
- Changement de statut avec historique
- Planification des entretiens
- Évaluation du candidat
- Notifications candidat
- Dashboard admin, recruteur et candidat

## Améliorations ajoutées

- Nouvelle interface CSS professionnelle.
- Page de connexion modernisée.
- Page d'inscription modernisée.
- FAQ retirée de la navigation principale du haut et conservée dans le footer/menu aide.
- Récupération de mot de passe avec vrai lien sécurisé Django.
- Templates email HTML et texte pour la réinitialisation.
- Configuration SMTP par variables d'environnement.

Voir `CONFIGURATION_EMAIL_REEL.md` pour configurer l'envoi réel des emails.
=======
# portail-recrutement
>>>>>>> caaa2a7db289675b46a0643c4ae7e92efba8b161
