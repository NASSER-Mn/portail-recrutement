from django.contrib import admin
from .models import Candidat, Candidature, Document, Entretien, Evaluation, HistoriqueStatut, Notification, Offre, ProfilUtilisateur, Recruteur


@admin.register(Offre)
class OffreAdmin(admin.ModelAdmin):
    list_display = ('titre', 'type_contrat', 'service', 'statut', 'date_limite', 'recruteur')
    list_filter = ('statut', 'type_contrat', 'service')
    search_fields = ('titre', 'description', 'competences_requises')


@admin.register(Candidature)
class CandidatureAdmin(admin.ModelAdmin):
    list_display = ('candidat', 'offre', 'statut', 'date_candidature')
    list_filter = ('statut', 'date_candidature')
    search_fields = ('candidat__user__first_name', 'candidat__user__last_name', 'offre__titre')

admin.site.register(ProfilUtilisateur)
admin.site.register(Candidat)
admin.site.register(Recruteur)
admin.site.register(Document)
admin.site.register(Entretien)
admin.site.register(Evaluation)
admin.site.register(Notification)
admin.site.register(HistoriqueStatut)
