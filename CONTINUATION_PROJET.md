# Continuation du projet — Portail de recrutement

## État actuel du projet

Le projet est une application Django nommée **Hire Link** pour la gestion du recrutement.

Fonctionnalités déjà présentes :

- Authentification et inscription
- Gestion des rôles : administrateur, recruteur/RH, candidat
- Gestion des offres : création, modification, publication, archivage
- Consultation et filtrage des offres
- Profil candidat avec CV et lettre de motivation
- Dépôt de candidature en ligne
- Suivi des statuts de candidature
- Historique des changements de statut
- Planification des entretiens
- Évaluation des candidats
- Notifications
- Dashboards administrateur, recruteur et candidat
- Statistiques générales

## Améliorations ajoutées dans cette version

### 1. Récupération de mot de passe

Ajout des pages et routes suivantes :

- `/password-reset/`
- `/password-reset/done/`
- `/password-reset-confirm/<uidb64>/<token>/`
- `/password-reset-complete/`

En développement, les emails sont affichés dans le terminal grâce au backend email console de Django.

### 2. Lien “Mot de passe oublié”

Ajout du lien dans la page de connexion.

### 3. Archivage d’une offre

Ajout d’une action recruteur permettant d’archiver une offre depuis la page **Mes offres**.
Une offre archivée ne s’affiche plus dans la liste publique des offres.

### 4. Filtrage avancé des candidatures

La page recruteur **Candidatures reçues** permet maintenant de filtrer par :

- mot-clé : nom, prénom, username, email, titre de l’offre
- offre
- statut

### 5. Statistiques par offre

Ajout d’un tableau **Candidatures par offre** dans la page administrateur **Statistiques générales**.

### 6. Validation renforcée

Ajouts :

- contrôle d’unicité de l’email à l’inscription
- contrôle de la note d’évaluation entre 0 et 20

### 7. Correction du texte de candidature

La page de candidature indique maintenant clairement que le CV est récupéré depuis le profil candidat.

## Commandes pour lancer le projet

```powershell
cd portail_recrutement_pro
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py seed_demo
python manage.py runserver
```

Ouvrir ensuite :

```text
http://127.0.0.1:8000/
```

## Comptes de test

```text
Admin      : admin / admin12345
Recruteur  : recruteur / test12345
Candidat   : candidat / test12345
```

## Scénario conseillé pour la démonstration

1. Ouvrir la page d’accueil.
2. Consulter les offres publiées.
3. Se connecter avec le compte candidat.
4. Compléter le profil candidat et ajouter un CV.
5. Postuler à une offre.
6. Se connecter avec le compte recruteur.
7. Voir la nouvelle candidature.
8. Filtrer les candidatures.
9. Changer le statut de la candidature.
10. Planifier un entretien.
11. Ajouter une évaluation.
12. Se reconnecter comme candidat pour voir les notifications et le statut.
13. Se connecter comme admin pour montrer les statistiques générales.

## Prochaines étapes recommandées

### Priorité 1 — Stabilisation

- Tester tous les scénarios avec les trois rôles.
- Vérifier l’upload des fichiers PDF.
- Vérifier que chaque rôle accède seulement à ses propres pages.

### Priorité 2 — Rapport et UML

Préparer les éléments suivants :

- diagramme de cas d’utilisation
- diagramme de classes
- diagrammes de séquence : postuler, changer statut, planifier entretien
- diagramme d’activité du processus de recrutement
- modèle logique de données

### Priorité 3 — Soutenance

Préparer :

- captures d’écran des interfaces
- scénario de démonstration
- explication de l’architecture Django : Models, Views, Templates, Forms, URLs
- explication de la sécurité : login, rôles, permissions, CSRF, validation des données

## Améliorations professionnelles ajoutées

### 1. Pages publiques
- `/faq/` : FAQ candidat et recruteur.
- `/about/` : présentation de la plateforme.
- `/contact/` : page de contact de démonstration.

### 2. Interface améliorée
- Ajout d'un footer professionnel.
- Ajout de cartes statistiques plus modernes.
- Ajout de badges colorés selon le statut des candidatures.
- Amélioration des cartes d'offres.
- Ajout d'une page d'accueil plus complète avec modules clés.

### 3. Suivi candidature
- Ajout d'une barre d'avancement du dossier.
- Amélioration visuelle de l'historique des statuts sous forme de timeline.

### 4. Profil candidat
- Ajout d'un indicateur de complétude du profil.
- Affichage du pourcentage dans le dashboard candidat et la page profil.

### 5. Recruteur
- Ajout d'un export CSV des candidatures reçues.
- Le bouton est disponible dans la page `Candidatures reçues`.

## Fichiers importants modifiés

- `recrutement/views.py`
- `recrutement/urls.py`
- `templates/base.html`
- `templates/recrutement/home.html`
- `templates/recrutement/faq.html`
- `templates/recrutement/about.html`
- `templates/recrutement/contact.html`
- `templates/recrutement/candidature_detail.html`
- `templates/recrutement/dashboard_candidat.html`
- `templates/recrutement/candidatures.html`
- `templates/recrutement/partials/candidatures_table.html`
- `templates/recrutement/partials/status_timeline.html`
- `templates/recrutement/partials/offre_card.html`
- `recrutement/templatetags/recrutement_extras.py`
- `static/css/style.css`

## Vérification

Commande utilisée :

```bash
python manage.py check
```

Résultat : aucun problème détecté.
