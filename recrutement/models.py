from django.contrib.auth.models import User
from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver


class ProfilUtilisateur(models.Model):
    ADMIN = 'ADMIN'
    RECRUTEUR = 'RECRUTEUR'
    CANDIDAT = 'CANDIDAT'

    ROLE_CHOICES = [
        (ADMIN, 'Administrateur'),
        (RECRUTEUR, 'Recruteur / RH'),
        (CANDIDAT, 'Candidat'),
    ]

    STATUT_EN_ATTENTE = 'EN_ATTENTE'
    STATUT_VALIDE = 'VALIDE'
    STATUT_REFUSE = 'REFUSE'

    STATUT_RECRUTEUR_CHOICES = [
        (STATUT_EN_ATTENTE, 'En attente'),
        (STATUT_VALIDE, 'Validé'),
        (STATUT_REFUSE, 'Refusé'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profil')
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default=CANDIDAT)

    # ✅ AJOUT PROPRE
    statut_recruteur = models.CharField(
        max_length=20,
        choices=STATUT_RECRUTEUR_CHOICES,
        default=STATUT_EN_ATTENTE
    )

    telephone = models.CharField(max_length=30, blank=True)
    photo = models.FileField(upload_to='profils/', blank=True, null=True)

    def __str__(self):
        return f'{self.user.get_full_name() or self.user.username} - {self.get_role_display()}'

class Candidat(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='candidat')
    adresse = models.CharField(max_length=255, blank=True)
    niveau_etude = models.CharField(max_length=120, blank=True)
    experience = models.CharField(max_length=120, blank=True)
    competences = models.TextField(blank=True)
    linkedin = models.URLField(blank=True)

    # Documents enregistrés une seule fois dans le profil candidat
    cv = models.FileField(upload_to='documents/cv/', blank=True, null=True)
    lettre_motivation = models.FileField(upload_to='documents/lettres/', blank=True, null=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Recruteur(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='recruteur')
    poste = models.CharField(max_length=120, blank=True)
    service = models.CharField(max_length=120, blank=True)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Offre(models.Model):
    STATUT_CHOICES = [
        ('BROUILLON', 'Brouillon'),
        ('PUBLIEE', 'Publiée'),
        ('ARCHIVEE', 'Archivée'),
    ]

    CONTRAT_CHOICES = [
        ('CDI', 'CDI'),
        ('CDD', 'CDD'),
        ('STAGE', 'Stage'),
        ('ALTERNANCE', 'Alternance'),
        ('FREELANCE', 'Freelance'),
    ]

    titre = models.CharField(max_length=180)
    description = models.TextField()
    service = models.CharField(max_length=120)
    type_contrat = models.CharField(max_length=30, choices=CONTRAT_CHOICES)
    competences_requises = models.TextField()
    niveau_etude = models.CharField(max_length=120)
    experience = models.CharField(max_length=120)
    localisation = models.CharField(max_length=120, default='Rabat')
    date_limite = models.DateField()
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='PUBLIEE')
    recruteur = models.ForeignKey(Recruteur, on_delete=models.CASCADE, related_name='offres')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_creation']

    def __str__(self):
        return self.titre


class Candidature(models.Model):
    STATUT_CHOICES = [
        ('RECUE', 'Reçue'),
        ('ANALYSE', 'En cours d’analyse'),
        ('PRESELECTIONNEE', 'Présélectionnée'),
        ('ENTRETIEN_PLANIFIE', 'Entretien planifié'),
        ('ENTRETIEN_REALISE', 'Entretien réalisé'),
        ('RETENUE', 'Retenue'),
        ('REJETEE', 'Rejetée'),
        ('ARCHIVEE', 'Archivée'),
    ]

    candidat = models.ForeignKey(Candidat, on_delete=models.CASCADE, related_name='candidatures')
    offre = models.ForeignKey(Offre, on_delete=models.CASCADE, related_name='candidatures')
    statut = models.CharField(max_length=30, choices=STATUT_CHOICES, default='RECUE')
    message_motivation = models.TextField(blank=True)
    note_interne = models.TextField(blank=True)
    date_candidature = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_candidature']
        constraints = [
            models.UniqueConstraint(fields=['candidat', 'offre'], name='unique_candidature_par_offre')
        ]

    def __str__(self):
        return f'{self.candidat} - {self.offre}'


class Document(models.Model):
    TYPE_CHOICES = [
        ('CV', 'CV'),
        ('LETTRE', 'Lettre de motivation'),
        ('DIPLOME', 'Diplôme'),
        ('AUTRE', 'Autre'),
    ]

    candidature = models.ForeignKey(Candidature, on_delete=models.CASCADE, related_name='documents')
    type_document = models.CharField(max_length=20, choices=TYPE_CHOICES)
    fichier = models.FileField(upload_to='documents/')
    date_upload = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'{self.get_type_document_display()} - {self.candidature}'


class Entretien(models.Model):
    TYPE_CHOICES = [
        ('PRESENTIEL', 'Présentiel'),
        ('EN_LIGNE', 'En ligne'),
        ('TELEPHONIQUE', 'Téléphonique'),
    ]

    candidature = models.ForeignKey(Candidature, on_delete=models.CASCADE, related_name='entretiens')
    date_entretien = models.DateTimeField()
    type_entretien = models.CharField(max_length=20, choices=TYPE_CHOICES)
    lieu = models.CharField(max_length=255, blank=True)
    commentaire = models.TextField(blank=True)
    decision = models.CharField(max_length=100, blank=True)

    def __str__(self):
        return f'Entretien - {self.candidature}'


class Evaluation(models.Model):
    candidature = models.ForeignKey(Candidature, on_delete=models.CASCADE, related_name='evaluations')
    recruteur = models.ForeignKey(Recruteur, on_delete=models.CASCADE, related_name='evaluations')
    note = models.PositiveIntegerField(default=0)
    commentaire = models.TextField(blank=True)
    date_evaluation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f'Evaluation {self.note}/20'


class Notification(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    message = models.TextField()
    lu = models.BooleanField(default=False)
    date_notification = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_notification']

    def __str__(self):
        return self.message[:80]


class HistoriqueStatut(models.Model):
    candidature = models.ForeignKey(Candidature, on_delete=models.CASCADE, related_name='historiques')
    ancien_statut = models.CharField(max_length=50, blank=True)
    nouveau_statut = models.CharField(max_length=50)
    commentaire = models.TextField(blank=True)
    date_changement = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_changement']

    def __str__(self):
        return f'{self.ancien_statut} -> {self.nouveau_statut}'


# Crée automatiquement un profil lorsqu'un nouvel utilisateur est créé
@receiver(post_save, sender=User)
def creer_profil(sender, instance, created, **kwargs):
    if created:
        ProfilUtilisateur.objects.create(user=instance)

class HistoriqueAction(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE)
    action = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    date_action = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-date_action']

    def __str__(self):
        return f"{self.utilisateur.username} - {self.action}"