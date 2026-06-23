from datetime import date, timedelta
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand
from recrutement.models import Candidat, Candidature, HistoriqueStatut, Offre, ProfilUtilisateur, Recruteur


class Command(BaseCommand):
    help = 'Crée des données de démonstration pour la soutenance.'

    def handle(self, *args, **options):
        admin, _ = User.objects.get_or_create(username='admin', defaults={'email': 'admin@test.com', 'first_name': 'Admin', 'last_name': 'RH', 'is_staff': True, 'is_superuser': True})
        admin.set_password('admin12345')
        admin.save()
        admin.profil.role = ProfilUtilisateur.ADMIN
        admin.profil.save()

        recr_user, _ = User.objects.get_or_create(username='recruteur', defaults={'email': 'rh@test.com', 'first_name': 'Houda', 'last_name': 'RH'})
        recr_user.set_password('test12345')
        recr_user.save()
        recr_user.profil.role = ProfilUtilisateur.RECRUTEUR
        recr_user.profil.save()
        recruteur, _ = Recruteur.objects.get_or_create(user=recr_user, defaults={'poste': 'Responsable RH', 'service': 'Ressources humaines'})

        cand_user, _ = User.objects.get_or_create(username='candidat', defaults={'email': 'candidat@test.com', 'first_name': 'Youssef', 'last_name': 'Alami'})
        cand_user.set_password('test12345')
        cand_user.save()
        cand_user.profil.role = ProfilUtilisateur.CANDIDAT
        cand_user.profil.save()
        candidat, _ = Candidat.objects.get_or_create(user=cand_user, defaults={'niveau_etude': 'Bac+3', 'experience': '1 an', 'competences': 'Python, Django, SQL, Bootstrap'})

        offres_data = [
            ('Développeur Full Stack Django', 'Développement d’une application web RH avec Django et Bootstrap.', 'IT', 'STAGE', 'Python, Django, HTML, CSS, SQL', 'Bac+3', 'Débutant accepté'),
            ('Assistant RH', 'Support au processus de recrutement, tri des CV et planification des entretiens.', 'RH', 'CDD', 'Communication, organisation, Excel', 'Bac+2', '6 mois'),
            ('Data Analyst Junior', 'Analyse des indicateurs RH et création de tableaux de bord.', 'Data', 'CDI', 'SQL, Python, Power BI', 'Bac+5', '1 an'),
        ]
        for titre, desc, service, contrat, comp, niveau, exp in offres_data:
            offre, _ = Offre.objects.get_or_create(
                titre=titre,
                defaults={'description': desc, 'service': service, 'type_contrat': contrat, 'competences_requises': comp, 'niveau_etude': niveau, 'experience': exp, 'localisation': 'Rabat', 'date_limite': date.today() + timedelta(days=30), 'recruteur': recruteur}
            )
        offre = Offre.objects.first()
        candidature, created = Candidature.objects.get_or_create(candidat=candidat, offre=offre, defaults={'message_motivation': 'Je suis motivé par cette opportunité et je maîtrise Django.'})
        if created:
            HistoriqueStatut.objects.create(candidature=candidature, nouveau_statut='RECUE', commentaire='Donnée de démonstration')
        self.stdout.write(self.style.SUCCESS('Données créées. Comptes: admin/admin12345, recruteur/test12345, candidat/test12345'))
