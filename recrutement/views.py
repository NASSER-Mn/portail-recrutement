from django.contrib import messages
import csv
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.models import User
from django.core.exceptions import PermissionDenied
from django.db.models import Count, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render


from .forms import (
    CandidatureForm,
    EntretienForm,
    EvaluationForm,
    OffreForm,
    RegisterForm,
    StatutCandidatureForm,
    UserUpdateForm,
    ProfilUtilisateurForm,
    CandidatProfilForm,
    RecruteurProfilForm,
)

from .models import (
    Candidat,
    Candidature,
    Document,
    Entretien,
    Evaluation,
    HistoriqueStatut,
    Notification,
    Offre,
    ProfilUtilisateur,
    Recruteur,
    HistoriqueAction,
)
def create_notification(user, message):
    if not Notification.objects.filter(user=user, message=message).exists():
        Notification.objects.create(
            user=user,
            message=message
        )

# =========================================================
# FONCTIONS UTILES
# =========================================================
def recruteur_valide(user):
    return (
        hasattr(user, 'profil') and
        user.profil.role == 'RECRUTEUR' and
        user.profil.statut_recruteur == 'VALIDE'
    )
def role_user(user):
    """
    Retourne le rôle de l'utilisateur connecté.
    Si l'utilisateur est admin Django, on retourne ADMIN.
    Sinon, on retourne le rôle stocké dans son profil.
    """

    if user.is_superuser or user.is_staff:
        return 'ADMIN'

    if hasattr(user, 'profil'):
        return user.profil.role

    return 'CANDIDAT'


def is_admin(user):
    """
    Vérifie si l'utilisateur est administrateur.
    Utilisé pour protéger les pages admin du portail.
    """

    return user.is_authenticated and (user.is_staff or user.is_superuser)




def calculer_completion_profil(user):
    """
    Calcule un pourcentage simple de complétude du profil.
    C'est utile pour guider le candidat avant de postuler.
    """

    elements = [
        bool(user.first_name),
        bool(user.last_name),
        bool(user.email),
        bool(getattr(user, 'profil', None) and user.profil.telephone),
    ]

    if hasattr(user, 'candidat'):
        candidat = user.candidat
        elements.extend([
            bool(candidat.adresse),
            bool(candidat.niveau_etude),
            bool(candidat.experience),
            bool(candidat.competences),
            bool(candidat.cv),
            bool(candidat.lettre_motivation),
        ])

    if hasattr(user, 'recruteur'):
        recruteur = user.recruteur
        elements.extend([
            bool(recruteur.poste),
            bool(recruteur.service),
        ])

    if not elements:
        return 0

    return round((sum(elements) / len(elements)) * 100)

# =========================================================
# PAGE D'ACCUEIL
# =========================================================

def home(request):
    """
    Page d'accueil.
    Affiche les offres publiées et quelques statistiques.
    """

    offres = Offre.objects.filter(statut='PUBLIEE')[:6]

    stats = {
        'offres': Offre.objects.filter(statut='PUBLIEE').count(),
        'candidatures': Candidature.objects.count(),
        'recruteurs': Recruteur.objects.count(),
    }

    return render(request, 'recrutement/home.html', {
        'offres': offres,
        'stats': stats
    })




def faq(request):
    """
    Page FAQ publique.
    Version simple et professionnelle sans modèle en base de données.
    """

    questions_candidat = [
        ('Comment créer un compte ?', 'Cliquez sur Créer un compte, choisissez le rôle Candidat, puis complétez vos informations personnelles.'),
        ('Comment postuler à une offre ?', 'Connectez-vous avec un compte candidat, ajoutez votre CV dans votre profil, ouvrez une offre publiée puis cliquez sur Postuler maintenant.'),
        ('Quels documents dois-je fournir ?', 'Le CV est obligatoire pour déposer une candidature. La lettre de motivation peut être ajoutée dans le profil candidat.'),
        ('Comment suivre ma candidature ?', 'Depuis Mes candidatures, vous pouvez consulter le statut, l’historique et les notifications liées à chaque candidature.'),
        ('Que signifie En cours d’analyse ?', 'Cela signifie que le recruteur a commencé l’étude du dossier mais qu’aucune décision finale n’a encore été prise.'),
        ('Comment suis-je informé d’un entretien ?', 'Le candidat reçoit une notification lorsque le recruteur planifie un entretien ou change le statut du dossier.'),
    ]

    questions_recruteur = [
        ('Comment publier une offre ?', 'Connectez-vous avec un compte recruteur, accédez à Mes offres puis cliquez sur Ajouter une offre.'),
        ('Comment consulter les candidatures ?', 'La page Candidatures reçues permet de filtrer les dossiers par offre, statut, nom ou email du candidat.'),
        ('Comment changer le statut d’une candidature ?', 'Ouvrez le détail de la candidature, choisissez un nouveau statut puis validez. Le changement est ajouté dans l’historique.'),
        ('Comment planifier un entretien ?', 'Dans le détail d’une candidature, utilisez le formulaire Planifier entretien. Le candidat reçoit une notification.'),
        ('Comment exporter les candidatures ?', 'Depuis la page Candidatures reçues, cliquez sur Export CSV pour obtenir un fichier exploitable dans Excel.'),
    ]

    return render(request, 'recrutement/faq.html', {
        'questions_candidat': questions_candidat,
        'questions_recruteur': questions_recruteur,
    })


def about(request):
    """Page publique de présentation de la plateforme."""

    return render(request, 'recrutement/about.html')


def contact(request):
    """Page publique de contact simple pour la démonstration."""

    return render(request, 'recrutement/contact.html')

# =========================================================
# INSCRIPTION
# =========================================================

def register(request):
    """
    Page d'inscription.
    GET : afficher formulaire vide.
    POST : créer un compte utilisateur.
    """

    if request.method == 'POST':
        form = RegisterForm(request.POST)

        if form.is_valid():
            # Créer l'utilisateur sans l'enregistrer directement
            user = form.save(commit=False)

            # Ajouter les informations personnelles
            user.email = form.cleaned_data['email']
            user.first_name = form.cleaned_data['first_name']
            user.last_name = form.cleaned_data['last_name']

            # Enregistrer l'utilisateur
            user.save()

            # Récupérer le rôle choisi
            role = form.cleaned_data['role']

            profil, created = ProfilUtilisateur.objects.get_or_create(user=user)
            profil.role = role

            if role == 'RECRUTEUR':
                profil.statut_recruteur = 'EN_ATTENTE'
            else:
                profil.statut_recruteur = 'VALIDE'

            profil.save()

            # Créer le profil candidat ou recruteur
            if role == 'CANDIDAT':
                Candidat.objects.get_or_create(user=user)
            else:
                Recruteur.objects.get_or_create(
                    user=user,
                    defaults={
                        'poste': 'Responsable RH',
                        'service': 'Ressources humaines'
                    }
                )

            # Connecter automatiquement l'utilisateur

            login(request, user)

            messages.success(request, 'Compte créé avec succès.')

            # 🔥 redirection intelligente
            if role == 'RECRUTEUR':
                return redirect('dashboard')  # dashboard affichera page attente automatiquement

            return redirect('dashboard')

    else:
        form = RegisterForm()

    return render(request, 'recrutement/register.html', {
        'form': form
    })


# =========================================================
# DASHBOARD PRINCIPAL SELON LE RÔLE
# =========================================================

@login_required
def dashboard(request):
    """
    Dashboard principal.
    Redirige ou affiche le dashboard selon le rôle :
    ADMIN, RECRUTEUR ou CANDIDAT.
    """

    role = role_user(request.user)

    # Si l'utilisateur est admin, on l'envoie vers le dashboard admin du portail
    if role == 'ADMIN':
        return redirect('admin_dashboard')

    # Dashboard recruteur
    if role == 'RECRUTEUR':
        if not hasattr(request.user, 'profil') or request.user.profil.role != 'RECRUTEUR':
            return redirect('home')

        if request.user.profil.statut_recruteur != 'VALIDE':
            return render(request, 'recrutement/attente_validation.html')
        recruteur, created = Recruteur.objects.get_or_create(user=request.user)

        offres = Offre.objects.filter(recruteur=recruteur)

        candidatures = Candidature.objects.filter(
            offre__recruteur=recruteur
        ).select_related('candidat__user', 'offre')

        data = {
            'offres_count': offres.count(),
            'candidatures_count': candidatures.count(),
            'preselection_count': candidatures.filter(statut='PRESELECTIONNEE').count(),
            'entretiens_count': candidatures.filter(statut='ENTRETIEN_PLANIFIE').count(),
            'recentes': candidatures[:8],
        }

        return render(request, 'recrutement/dashboard_recruteur.html', data)

    # Dashboard candidat
    candidat, created = Candidat.objects.get_or_create(user=request.user)

    candidatures = Candidature.objects.filter(
        candidat=candidat
    ).select_related('offre')

    data = {
        'candidatures_count': candidatures.count(),
        'offres_count': Offre.objects.filter(statut='PUBLIEE').count(),
        'entretiens_count': Entretien.objects.filter(candidature__candidat=candidat).count(),
        'notifications': request.user.notifications.filter(lu=False)[:5],
        'recentes': candidatures[:8],
        'profil_completion': calculer_completion_profil(request.user),
        'candidat': candidat,
    }

    return render(request, 'recrutement/dashboard_candidat.html', data)


# =========================================================
# ADMIN PORTAIL
# =========================================================

@login_required
@user_passes_test(is_admin)
def admin_dashboard(request):
    """
    Dashboard administrateur du portail.
    Ce n'est pas le Django admin, c'est une page admin dans ton site.
    """

    stats = {
        'utilisateurs': User.objects.count(),
        'admins': User.objects.filter(is_staff=True).count(),
        'candidats': Candidat.objects.count(),
        'recruteurs': Recruteur.objects.count(),
        'offres': Offre.objects.count(),
        'offres_publiees': Offre.objects.filter(statut='PUBLIEE').count(),
        'candidatures': Candidature.objects.count(),
        'notifications': Notification.objects.count(),
        'entretiens': Entretien.objects.count(),
        'evaluations': Evaluation.objects.count(),
    }

    derniers_utilisateurs = User.objects.order_by('-date_joined')[:5]
    dernieres_offres = Offre.objects.all()[:5]
    dernieres_candidatures = Candidature.objects.select_related(
        'candidat__user',
        'offre'
    )[:5]

    return render(request, 'recrutement/admin_dashboard.html', {
        'stats': stats,
        'derniers_utilisateurs': derniers_utilisateurs,
        'dernieres_offres': dernieres_offres,
        'dernieres_candidatures': dernieres_candidatures,
    })


@login_required
@user_passes_test(is_admin)
def admin_utilisateurs(request):
    """
    Page admin : afficher tous les utilisateurs.
    """

    utilisateurs = User.objects.all().order_by('-date_joined')

    return render(request, 'recrutement/admin_utilisateurs.html', {
        'utilisateurs': utilisateurs
    })


@login_required
@user_passes_test(is_admin)
def admin_recruteurs(request):
    """
    Page admin : afficher tous les recruteurs.
    """

    recruteurs = Recruteur.objects.select_related('user').all()

    return render(request, 'recrutement/admin_recruteurs.html', {
        'recruteurs': recruteurs
    })


@login_required
@user_passes_test(is_admin)
def admin_candidats(request):
    """
    Page admin : afficher tous les candidats.
    """

    candidats = Candidat.objects.select_related('user').all()

    return render(request, 'recrutement/admin_candidats.html', {
        'candidats': candidats
    })


@login_required
@user_passes_test(is_admin)
def admin_statistiques(request):
    """
    Page admin : afficher les statistiques générales.
    """

    stats = {
        'utilisateurs': User.objects.count(),
        'admins': User.objects.filter(is_staff=True).count(),
        'candidats': Candidat.objects.count(),
        'recruteurs': Recruteur.objects.count(),
        'offres': Offre.objects.count(),
        'offres_publiees': Offre.objects.filter(statut='PUBLIEE').count(),
        'candidatures': Candidature.objects.count(),
        'notifications': Notification.objects.count(),
        'entretiens': Entretien.objects.count(),
        'evaluations': Evaluation.objects.count(),
    }

    candidatures_par_statut = Candidature.objects.values('statut').annotate(
        total=Count('id')
    ).order_by('statut')

    candidatures_par_offre = Offre.objects.annotate(
        total_candidatures=Count('candidatures')
    ).order_by('-total_candidatures', 'titre')[:10]

    return render(request, 'recrutement/admin_statistiques.html', {
        'stats': stats,
        'candidatures_par_statut': candidatures_par_statut,
        'candidatures_par_offre': candidatures_par_offre,
    })


# =========================================================
# OFFRES
# =========================================================

def offres(request):
    """
    Page des offres publiées.
    Possibilité de rechercher et filtrer par type de contrat.
    """

    q = request.GET.get('q', '')
    contrat = request.GET.get('contrat', '')

    offres_qs = Offre.objects.filter(statut='PUBLIEE')

    # Recherche par titre, description ou compétences
    if q:
        offres_qs = offres_qs.filter(
            Q(titre__icontains=q) |
            Q(description__icontains=q) |
            Q(competences_requises__icontains=q)
        )

    # Filtre par type de contrat
    if contrat:
        offres_qs = offres_qs.filter(type_contrat=contrat)

    return render(request, 'recrutement/offres.html', {
        'offres': offres_qs,
        'q': q,
        'contrat': contrat,
        'contrats': Offre.CONTRAT_CHOICES
    })


def offre_detail(request, pk):
    """
    Détail d'une offre.
    Si l'utilisateur est candidat, on vérifie s'il a déjà postulé.
    """

    offre = get_object_or_404(Offre, pk=pk)

    deja_postule = False

    if request.user.is_authenticated and role_user(request.user) == 'CANDIDAT':
        candidat, created = Candidat.objects.get_or_create(user=request.user)

        deja_postule = Candidature.objects.filter(
            candidat=candidat,
            offre=offre
        ).exists()

    return render(request, 'recrutement/offre_detail.html', {
        'offre': offre,
        'deja_postule': deja_postule
    })

@login_required
def mes_offres(request):

    # vérifier rôle + validation
    if role_user(request.user) != 'RECRUTEUR' or not recruteur_valide(request.user):
        return render(request, "recrutement/attente_validation.html")

    recruteur = Recruteur.objects.get(user=request.user)

    offres_qs = Offre.objects.filter(recruteur=recruteur).annotate(
        total_candidatures=Count('candidatures')
    )

    return render(request, 'recrutement/mes_offres.html', {
        'offres': offres_qs
    })

@login_required
def offre_create(request):

    # vérifier rôle
    if role_user(request.user) != 'RECRUTEUR':
        return render(request, "recrutement/attente_validation.html")

    # vérifier validation admin
    if not recruteur_valide(request.user):
        return render(request, "recrutement/attente_validation.html")

    recruteur, created = Recruteur.objects.get_or_create(user=request.user)

    form = OffreForm(request.POST or None)

    if form.is_valid():
        offre = form.save(commit=False)
        offre.recruteur = recruteur
        offre.save()

        HistoriqueAction.objects.create(
            utilisateur=request.user,
            action="Création offre",
            description=f"Offre {offre.titre}"
        )

        messages.success(request, 'Offre ajoutée avec succès.')
        return redirect('mes_offres')

    return render(request, 'recrutement/offre_form.html', {
        'form': form,
        'titre': 'Ajouter une offre'
    })


@login_required
def offre_update(request, pk):

    if not recruteur_valide(request.user):
        return render(request, "recrutement/attente_validation.html")

    if role_user(request.user) != 'RECRUTEUR':
        return render(request, "recrutement/attente_validation.html")

    recruteur, created = Recruteur.objects.get_or_create(user=request.user)

    offre = get_object_or_404(
        Offre,
        pk=pk,
        recruteur=recruteur
    )

    form = OffreForm(request.POST or None, instance=offre)

    if form.is_valid():
        form.save()

        # 🟢 HISTORIQUE AJOUTÉ ICI
        HistoriqueAction.objects.create(
            utilisateur=request.user,
            action="Modification offre",
            description=f"Offre '{offre.titre}' modifiée"
        )

        messages.success(request, 'Offre modifiée avec succès.')
        return redirect('mes_offres')

    return render(request, 'recrutement/offre_form.html', {
        'form': form,
        'titre': 'Modifier une offre'
    })

@login_required
def offre_delete(request, pk):

    if not recruteur_valide(request.user):
        return render(request, "recrutement/attente_validation.html")

    if role_user(request.user) != 'RECRUTEUR':
        return render(request, "recrutement/attente_validation.html")

    recruteur = Recruteur.objects.get(user=request.user)

    offre = get_object_or_404(
        Offre,
        pk=pk,
        recruteur=recruteur
    )

    titre_offre = offre.titre

    offre.delete()

    # Historique
    HistoriqueAction.objects.create(
        utilisateur=request.user,
        action="Suppression offre",
        description=f"Offre '{titre_offre}' supprimée"
    )

    messages.success(request, "Offre supprimée avec succès.")
    return redirect("mes_offres")

@login_required
def offre_archiver(request, pk):
    """
    Page recruteur : archiver une offre.
    Une offre archivée n'apparaît plus dans la liste publique des offres.
    """

    if role_user(request.user) != 'RECRUTEUR':
        raise PermissionDenied

    if request.method != 'POST':
        raise PermissionDenied

    recruteur, created = Recruteur.objects.get_or_create(user=request.user)

    offre = get_object_or_404(
        Offre,
        pk=pk,
        recruteur=recruteur
    )

    offre.statut = 'ARCHIVEE'
    offre.save(update_fields=['statut', 'date_modification'])

    messages.success(request, 'Offre archivée avec succès.')
    return redirect('mes_offres')



# =========================================================
# CANDIDATURES
# =========================================================

@login_required
def postuler(request, pk):
    """
    Page candidat : postuler à une offre.

    Le candidat n'upload plus son CV ici.
    Le système utilise automatiquement le CV et la lettre
    enregistrés dans son profil candidat.
    """

    if role_user(request.user) != 'CANDIDAT':
        raise PermissionDenied

    offre = get_object_or_404(
        Offre,
        pk=pk,
        statut='PUBLIEE'
    )

    candidat, created = Candidat.objects.get_or_create(user=request.user)

    # Empêcher une double candidature pour la même offre
    if Candidature.objects.filter(candidat=candidat, offre=offre).exists():
        messages.warning(request, 'Vous avez déjà postulé à cette offre.')
        return redirect('mes_candidatures')

    # Vérifier que le candidat a ajouté son CV dans son profil
    if not candidat.cv:
        messages.warning(request, 'Veuillez ajouter votre CV dans votre profil avant de postuler.')
        return redirect('profil')

    # Le formulaire contient seulement le message de motivation
    form = CandidatureForm(request.POST or None)

    if form.is_valid():
        candidature = form.save(commit=False)
        candidature.candidat = candidat
        candidature.offre = offre
        candidature.save()

        # Utiliser le CV déjà enregistré dans le profil candidat
        Document.objects.create(
            candidature=candidature,
            type_document='CV',
            fichier=candidat.cv
        )

        # Utiliser la lettre de motivation si elle existe dans le profil
        if candidat.lettre_motivation:
            Document.objects.create(
                candidature=candidature,
                type_document='LETTRE',
                fichier=candidat.lettre_motivation
            )

        # Ajouter un historique du statut
        HistoriqueStatut.objects.create(
            candidature=candidature,
            nouveau_statut='RECUE',
            commentaire='Candidature déposée en ligne'
        )

        # Notification candidat
        create_notification(
            request.user,
            f'Votre candidature pour {offre.titre} a été déposée.'
        )

        # Notification recruteur
        create_notification(
            offre.recruteur.user,
            f'Nouvelle candidature reçue pour l’offre : {offre.titre}.'
        )

        messages.success(request, 'Candidature envoyée avec succès.')
        return redirect('mes_candidatures')

    return render(request, 'recrutement/postuler.html', {
        'form': form,
        'offre': offre,
        'candidat': candidat
    })


@login_required
def mes_candidatures(request):
    """
    Page candidat : afficher ses candidatures.
    """

    if role_user(request.user) != 'CANDIDAT':
        raise PermissionDenied

    candidat, created = Candidat.objects.get_or_create(user=request.user)

    candidatures = Candidature.objects.filter(
        candidat=candidat
    ).select_related('offre')

    return render(request, 'recrutement/mes_candidatures.html', {
        'candidatures': candidatures
    })


@login_required
def candidatures_recruteur(request):

    # contrôle accès recruteur + validation admin
    if role_user(request.user) != 'RECRUTEUR' or not recruteur_valide(request.user):
        return render(request, "recrutement/attente_validation.html")

    recruteur = Recruteur.objects.get(user=request.user)

    statut = request.GET.get('statut', '')
    q = request.GET.get('q', '').strip()
    offre_id = request.GET.get('offre', '')

    candidatures = Candidature.objects.filter(
        offre__recruteur=recruteur
    ).select_related('candidat__user', 'offre')

    if statut:
        candidatures = candidatures.filter(statut=statut)

    if offre_id:
        candidatures = candidatures.filter(offre_id=offre_id)

    if q:
        candidatures = candidatures.filter(
            Q(candidat__user__first_name__icontains=q) |
            Q(candidat__user__last_name__icontains=q) |
            Q(candidat__user__username__icontains=q) |
            Q(candidat__user__email__icontains=q) |
            Q(offre__titre__icontains=q)
        )

    offres_recruteur = Offre.objects.filter(recruteur=recruteur)

    return render(request, 'recrutement/candidatures.html', {
        'candidatures': candidatures,
        'statut': statut,
        'q': q,
        'offre_id': offre_id,
        'offres_recruteur': offres_recruteur,
        'statuts': Candidature.STATUT_CHOICES
    })

@login_required
def candidature_detail(request, pk):
    """
    Détail d'une candidature.
    Le recruteur peut changer le statut, planifier un entretien
    ou ajouter une évaluation.
    """

    candidature = get_object_or_404(
        Candidature.objects.select_related(
            'candidat__user',
            'offre',
            'offre__recruteur'
        ),
        pk=pk
    )

    role = role_user(request.user)

    # Sécurité candidat : il voit seulement ses propres candidatures
    if role == 'CANDIDAT' and candidature.candidat.user != request.user:
        raise PermissionDenied

    # Sécurité recruteur : il voit seulement les candidatures de ses offres
    if role == 'RECRUTEUR' and candidature.offre.recruteur.user != request.user:
        raise PermissionDenied

    statut_form = None
    entretien_form = None
    evaluation_form = None

    if role == 'RECRUTEUR':
        statut_form = StatutCandidatureForm(
            request.POST or None,
            instance=candidature,
            prefix='statut'
        )

        entretien_form = EntretienForm(
            request.POST or None,
            prefix='entretien'
        )

        evaluation_form = EvaluationForm(
            request.POST or None,
            prefix='evaluation'
        )

        # Changer le statut
        if request.method == 'POST' and 'changer_statut' in request.POST and statut_form.is_valid():
            ancien = candidature.statut
            updated = statut_form.save()

            HistoriqueStatut.objects.create(
                candidature=candidature,
                ancien_statut=ancien,
                nouveau_statut=updated.statut,
                commentaire=statut_form.cleaned_data.get('commentaire')
            )

            create_notification(
                candidature.candidat.user,
                f'Votre candidature pour {candidature.offre.titre} est maintenant : {updated.get_statut_display()}.'
            )

            messages.success(request, 'Statut mis à jour.')
            return redirect('candidature_detail', pk=pk)

        # Planifier un entretien
        if request.method == 'POST' and 'planifier_entretien' in request.POST and entretien_form.is_valid():
            entretien = entretien_form.save(commit=False)
            entretien.candidature = candidature
            entretien.save()

            ancien = candidature.statut
            candidature.statut = 'ENTRETIEN_PLANIFIE'
            candidature.save()

            HistoriqueStatut.objects.create(
                candidature=candidature,
                ancien_statut=ancien,
                nouveau_statut='ENTRETIEN_PLANIFIE',
                commentaire='Entretien planifié'
            )

            create_notification(
                candidature.candidat.user,
                f'Un entretien est planifié pour {candidature.offre.titre}.'
            )

            messages.success(request, 'Entretien planifié.')
            return redirect('candidature_detail', pk=pk)

        # Ajouter une évaluation
        if request.method == 'POST' and 'ajouter_evaluation' in request.POST and evaluation_form.is_valid():
            recruteur, created = Recruteur.objects.get_or_create(user=request.user)

            evaluation = evaluation_form.save(commit=False)
            evaluation.candidature = candidature
            evaluation.recruteur = recruteur
            evaluation.save()

            messages.success(request, 'Évaluation ajoutée.')
            return redirect('candidature_detail', pk=pk)

    return render(request, 'recrutement/candidature_detail.html', {
        'candidature': candidature,
        'statut_form': statut_form,
        'entretien_form': entretien_form,
        'evaluation_form': evaluation_form,
    })




@login_required
def export_candidatures_csv(request):
    """
    Export CSV des candidatures reçues pour le recruteur connecté.
    Les mêmes filtres que la page Candidatures reçues sont appliqués.
    """

    if role_user(request.user) != 'RECRUTEUR':
        raise PermissionDenied

    recruteur, created = Recruteur.objects.get_or_create(user=request.user)

    statut = request.GET.get('statut', '')
    q = request.GET.get('q', '').strip()
    offre_id = request.GET.get('offre', '')

    candidatures = Candidature.objects.filter(
        offre__recruteur=recruteur
    ).select_related('candidat__user', 'offre')

    if statut:
        candidatures = candidatures.filter(statut=statut)

    if offre_id:
        candidatures = candidatures.filter(offre_id=offre_id)

    if q:
        candidatures = candidatures.filter(
            Q(candidat__user__first_name__icontains=q) |
            Q(candidat__user__last_name__icontains=q) |
            Q(candidat__user__username__icontains=q) |
            Q(candidat__user__email__icontains=q) |
            Q(offre__titre__icontains=q)
        )

    response = HttpResponse(content_type='text/csv; charset=utf-8')
    response['Content-Disposition'] = 'attachment; filename="candidatures.csv"'
    response.write('\ufeff')

    writer = csv.writer(response, delimiter=';')
    writer.writerow(['Candidat', 'Email', 'Offre', 'Statut', 'Date de candidature'])

    for candidature in candidatures:
        user = candidature.candidat.user
        writer.writerow([
            user.get_full_name() or user.username,
            user.email,
            candidature.offre.titre,
            candidature.get_statut_display(),
            candidature.date_candidature.strftime('%d/%m/%Y %H:%M'),
        ])

    return response

# =========================================================
# NOTIFICATIONS
# =========================================================

@login_required
def notifications_view(request):
    """
    Page notifications.
    Quand l'utilisateur ouvre cette page,
    les notifications non lues deviennent lues.
    """

    notifications = request.user.notifications.all()

    # Marquer les notifications comme lues
    request.user.notifications.filter(lu=False).update(lu=True)

    return render(request, 'recrutement/notifications.html', {
        'notifications': notifications
    })


@login_required
def marquer_notifications_lues(request):
    """
    Marquer toutes les notifications comme lues.
    """

    request.user.notifications.filter(lu=False).update(lu=True)

    messages.success(request, "Toutes les notifications ont été marquées comme lues.")
    return redirect('notifications')


# =========================================================
# PROFIL
# =========================================================

@login_required
def profil(request):
    """
    Page profil.
    L'utilisateur peut modifier ses informations.
    Les formulaires changent selon le rôle.
    """

    role = role_user(request.user)

    profil_user, created = ProfilUtilisateur.objects.get_or_create(user=request.user)

    user_form = UserUpdateForm(
        request.POST or None,
        instance=request.user
    )

    profil_form = ProfilUtilisateurForm(
        request.POST or None,
        request.FILES or None,
        instance=profil_user
    )

    candidat_form = None
    recruteur_form = None

    if role == 'CANDIDAT':
        candidat, created = Candidat.objects.get_or_create(user=request.user)

        candidat_form = CandidatProfilForm(
            request.POST or None,
            request.FILES or None,
            instance=candidat
        )

    elif role == 'RECRUTEUR':
        recruteur, created = Recruteur.objects.get_or_create(user=request.user)

        recruteur_form = RecruteurProfilForm(
            request.POST or None,
            instance=recruteur
        )

    if request.method == 'POST':
        forms_valid = user_form.is_valid() and profil_form.is_valid()

        if role == 'CANDIDAT':
            forms_valid = forms_valid and candidat_form.is_valid()

        if role == 'RECRUTEUR':
            forms_valid = forms_valid and recruteur_form.is_valid()

        if forms_valid:
            user_form.save()
            profil_form.save()

            if candidat_form:
                candidat_form.save()

            if recruteur_form:
                recruteur_form.save()

            messages.success(request, "Votre profil a été mis à jour avec succès.")
            return redirect('profil')

    return render(request, 'recrutement/profil.html', {
        'user_form': user_form,
        'profil_form': profil_form,
        'candidat_form': candidat_form,
        'recruteur_form': recruteur_form,
        'role': role,
        'profil_completion': calculer_completion_profil(request.user),
    })


# =========================================================
# ENTRETIENS
# =========================================================

@login_required
def entretiens_view(request):
    """
    Page de gestion des entretiens.
    L'affichage change selon le rôle :
    ADMIN voit tous les entretiens.
    RECRUTEUR voit les entretiens liés à ses offres.
    CANDIDAT voit ses propres entretiens.
    """

    role = role_user(request.user)

    # ADMIN : voir tous les entretiens
    if role == 'ADMIN':
        entretiens = Entretien.objects.select_related(
            'candidature__candidat__user',
            'candidature__offre',
            'candidature__offre__recruteur__user'
        ).all()

    # RECRUTEUR : voir les entretiens de ses offres
    elif role == 'RECRUTEUR':
        recruteur, created = Recruteur.objects.get_or_create(user=request.user)

        entretiens = Entretien.objects.filter(
            candidature__offre__recruteur=recruteur
        ).select_related(
            'candidature__candidat__user',
            'candidature__offre'
        )

    # CANDIDAT : voir ses propres entretiens
    elif role == 'CANDIDAT':
        candidat, created = Candidat.objects.get_or_create(user=request.user)

        entretiens = Entretien.objects.filter(
            candidature__candidat=candidat
        ).select_related(
            'candidature__offre',
            'candidature__offre__recruteur__user'
        )

    else:
        raise PermissionDenied

    return render(request, 'recrutement/entretiens.html', {
        'entretiens': entretiens,
        'role': role
    })
@login_required
def evaluations_view(request):
    """
    Page de gestion des évaluations.
    ADMIN voit toutes les évaluations.
    RECRUTEUR voit les évaluations qu'il a ajoutées.
    CANDIDAT voit les évaluations liées à ses candidatures.
    """

    role = role_user(request.user)

    if role == 'ADMIN':
        evaluations = Evaluation.objects.select_related(
            'candidature__candidat__user',
            'candidature__offre',
            'recruteur__user'
        ).all()

    elif role == 'RECRUTEUR':
        recruteur, created = Recruteur.objects.get_or_create(user=request.user)

        evaluations = Evaluation.objects.filter(
            recruteur=recruteur
        ).select_related(
            'candidature__candidat__user',
            'candidature__offre',
            'recruteur__user'
        )

    elif role == 'CANDIDAT':
        candidat, created = Candidat.objects.get_or_create(user=request.user)

        evaluations = Evaluation.objects.filter(
            candidature__candidat=candidat
        ).select_related(
            'candidature__candidat__user',
            'candidature__offre',
            'recruteur__user'
        )

    else:
        raise PermissionDenied

    return render(request, 'recrutement/evaluations.html', {
        'evaluations': evaluations,
        'role': role
    })

@login_required
@user_passes_test(is_admin)
def admin_recruteurs_attente(request):
    recruteurs = ProfilUtilisateur.objects.filter(
        role='RECRUTEUR',
        statut_recruteur='EN_ATTENTE'
    ).select_related('user')

    return render(request, 'recrutement/admin_recruteurs_attente.html', {
        'recruteurs': recruteurs
    })


@login_required
@user_passes_test(is_admin)
def valider_recruteur(request, pk):
    profil = ProfilUtilisateur.objects.get(pk=pk)
    profil.statut_recruteur = 'VALIDE'
    profil.save()
    return redirect('admin_recruteurs_attente')


@login_required
@user_passes_test(is_admin)
def refuser_recruteur(request, pk):
    profil = ProfilUtilisateur.objects.get(pk=pk)
    profil.statut_recruteur = 'REFUSE'
    profil.save()
    return redirect('admin_recruteurs_attente')