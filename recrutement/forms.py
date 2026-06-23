from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordResetForm, SetPasswordForm, UserCreationForm
from django.contrib.auth.models import User
import re
from django.core.exceptions import ValidationError
from .models import (
    Candidature,
    Entretien,
    Evaluation,
    Offre,
    ProfilUtilisateur,
    Candidat,
    Recruteur,
)
def validate_no_numbers(value):
    if re.search(r'\d', value):
        raise ValidationError("Ce champ ne doit pas contenir de chiffres.")

class StyledAuthenticationForm(AuthenticationForm):
    username = forms.CharField(
        label="Nom d’utilisateur",
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': "Entrez votre nom d’utilisateur",
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        label='Mot de passe',
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Entrez votre mot de passe',
            'autocomplete': 'current-password',
        })
    )


class StyledPasswordResetForm(PasswordResetForm):
    email = forms.EmailField(
        label='Adresse email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'exemple@email.com',
            'autocomplete': 'email',
        })
    )


class StyledSetPasswordForm(SetPasswordForm):
    new_password1 = forms.CharField(
        label='Nouveau mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Nouveau mot de passe',
            'autocomplete': 'new-password',
        }),
    )
    new_password2 = forms.CharField(
        label='Confirmation du mot de passe',
        strip=False,
        widget=forms.PasswordInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Confirmez le nouveau mot de passe',
            'autocomplete': 'new-password',
        }),
    )


class RegisterForm(UserCreationForm):
    ROLE_CHOICES = [
        ('CANDIDAT', 'Candidat'),
        ('RECRUTEUR', 'Recruteur / RH'),
    ]

    first_name = forms.CharField(
    label='Prénom',
    max_length=100,
    validators=[validate_no_numbers],
    widget=forms.TextInput(attrs={
        'class': 'form-control form-control-lg',
        'placeholder': 'Votre prénom'
    })
    )

    last_name = forms.CharField(
        label='Nom',
        max_length=100,
        validators=[validate_no_numbers],
        widget=forms.TextInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Votre nom'
        })
    )

    email = forms.EmailField(
        label='Email',
        widget=forms.EmailInput(attrs={
            'class': 'form-control form-control-lg',
            'placeholder': 'Votre email'
        })
    )

    role = forms.ChoiceField(
        label='Type de compte',
        choices=ROLE_CHOICES,
        widget=forms.Select(attrs={
            'class': 'form-select form-select-lg'
        })
    )

    class Meta:
        model = User
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'role',
            'password1',
            'password2',
        ]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        self.fields['username'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': "Nom d'utilisateur"
        })

        self.fields['password1'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': 'Mot de passe'
        })

        self.fields['password2'].widget.attrs.update({
            'class': 'form-control form-control-lg',
            'placeholder': 'Confirmer le mot de passe'
        })
    
    def clean_username(self):
        username = self.cleaned_data.get('username')

        if not username:
         raise ValidationError("Username requis.")

        username = username.strip()

    # only allowed characters
        pattern = r'^[a-zA-Z0-9_]+$'

        if not re.match(pattern, username):
            raise ValidationError("Username invalide (lettres, chiffres, underscore uniquement).")

        if len(username) < 4:
            raise ValidationError("Username trop court (min 4 caractères).")

        if User.objects.filter(username=username).exists():
            raise ValidationError("Username déjà utilisé.")

        return username
    def clean_password1(self):
        password = self.cleaned_data.get('password1')

        if len(password) < 8:
            raise ValidationError("Mot de passe minimum 8 caractères.")

        if password.isdigit():
            raise ValidationError("Mot de passe trop faible.")

        if password.lower() in ["password", "12345678", "azerty"]:
            raise ValidationError("Mot de passe trop simple.")

        return password
    def clean_first_name(self):
        first_name = self.cleaned_data.get('first_name')

        if first_name:
            first_name = first_name.strip()

        # only letters and spaces
            pattern = r'^[a-zA-Z\s]+$'

            if not re.match(pattern, first_name):
                raise forms.ValidationError("Le prénom ne doit contenir que des lettres.")

        return first_name
    
    def clean_last_name(self):
        last_name = self.cleaned_data.get('last_name')

        if last_name:
            last_name = last_name.strip()

            pattern = r'^[a-zA-Z\s]+$'

            if not re.match(pattern, last_name):
                raise forms.ValidationError("Le nom ne doit contenir que des lettres.")

        return last_name

 
    def clean_email(self):
        email = self.cleaned_data.get('email')

        if email:
            email = email.strip().lower()

        # 🔴 1. format check (IMPORTANT)
            pattern = r'^[a-zA-Z][a-zA-Z0-9._%+-]*@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

            if not re.match(pattern, email):
                raise forms.ValidationError("Format email invalide.")

        # 🔴 2. duplicate check (you already have this)
            if User.objects.filter(email__iexact=email).exists():
                raise forms.ValidationError("Cet email est déjà utilisé.")

        return email


class OffreForm(forms.ModelForm):
    date_limite = forms.DateField(
        label='Date limite',
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control'
        })
    )

    class Meta:
        model = Offre
        fields = [
            'titre',
            'description',
            'service',
            'type_contrat',
            'competences_requises',
            'niveau_etude',
            'experience',
            'localisation',
            'date_limite',
            'statut',
        ]

        widgets = {
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': "Titre de l'offre"
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': "Description de l'offre"
            }),
            'service': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Service concerné'
            }),
            'type_contrat': forms.Select(attrs={
                'class': 'form-select'
            }),
            'competences_requises': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Compétences requises'
            }),
            'niveau_etude': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Exemple : Bac+3, Master...'
            }),
            'experience': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Exemple : Débutant, 2 ans...'
            }),
            'localisation': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ville'
            }),
            'statut': forms.Select(attrs={
                'class': 'form-select'
            }),
        }


class CandidatureForm(forms.ModelForm):
    """
    Formulaire de candidature.

    Important :
    Le CV et la lettre ne sont plus demandés ici.
    Ils sont enregistrés une seule fois dans le profil candidat.
    """

    class Meta:
        model = Candidature
        fields = [
            'message_motivation',
        ]

        widgets = {
            'message_motivation': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 5,
                'placeholder': 'Écrivez un message de motivation pour cette offre...'
            }),
        }


class StatutCandidatureForm(forms.ModelForm):
    commentaire = forms.CharField(
        label='Commentaire',
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Commentaire sur le changement de statut'
        })
    )

    class Meta:
        model = Candidature
        fields = [
            'statut',
            'note_interne',
        ]

        widgets = {
            'statut': forms.Select(attrs={
                'class': 'form-select'
            }),
            'note_interne': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Note interne visible seulement par le recruteur'
            }),
        }


class EntretienForm(forms.ModelForm):
    date_entretien = forms.DateTimeField(
        label='Date et heure de l’entretien',
        widget=forms.DateTimeInput(attrs={
            'type': 'datetime-local',
            'class': 'form-control'
        })
    )

    class Meta:
        model = Entretien
        fields = [
            'date_entretien',
            'type_entretien',
            'lieu',
            'commentaire',
        ]

        widgets = {
            'type_entretien': forms.Select(attrs={
                'class': 'form-select'
            }),
            'lieu': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Lieu ou lien de réunion'
            }),
            'commentaire': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Commentaire'
            }),
        }


class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = [
            'note',
            'commentaire',
        ]

        widgets = {
            'note': forms.NumberInput(attrs={
                'class': 'form-control',
                'min': 0,
                'max': 20
            }),
            'commentaire': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Commentaire sur le candidat'
            }),
        }

    def clean_note(self):
        note = self.cleaned_data.get('note')

        if note is None:
            return note

        if note < 0 or note > 20:
            raise forms.ValidationError('La note doit être comprise entre 0 et 20.')

        return note


class UserUpdateForm(forms.ModelForm):
    first_name = forms.CharField(validators=[validate_no_numbers])
    last_name = forms.CharField(validators=[validate_no_numbers])
    class Meta:
        model = User
        fields = [
            'first_name',
            'last_name',
            'email',
        ]

        widgets = {
            'first_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Prénom'
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Nom'
            }),
            'email': forms.EmailInput(attrs={
                'class': 'form-control',
                'placeholder': 'Email'
            }),
        }


class ProfilUtilisateurForm(forms.ModelForm):
    class Meta:
        model = ProfilUtilisateur
        fields = [
            'telephone',
            'photo',
        ]

        widgets = {
            'telephone': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Téléphone'
            }),
            'photo': forms.FileInput(attrs={
                'class': 'form-control'
            }),
        }


class CandidatProfilForm(forms.ModelForm):
    """
    Formulaire du profil candidat.

    Ici, le candidat ajoute son CV et sa lettre une seule fois.
    Ensuite, ces documents seront utilisés automatiquement quand il postule.
    """

    class Meta:
        model = Candidat
        fields = [
            'adresse',
            'niveau_etude',
            'experience',
            'competences',
            'linkedin',
            'cv',
            'lettre_motivation',
        ]

        widgets = {
            'adresse': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Votre adresse'
            }),
            'niveau_etude': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Exemple : Bac+3, Licence, Master...'
            }),
            'experience': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Exemple : Débutant, 1 an, 2 ans...'
            }),
            'competences': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Exemple : Python, Django, HTML, CSS...'
            }),
            'linkedin': forms.URLInput(attrs={
                'class': 'form-control',
                'placeholder': 'Lien LinkedIn'
            }),
            'cv': forms.FileInput(attrs={
                'class': 'form-control'
            }),
            'lettre_motivation': forms.FileInput(attrs={
                'class': 'form-control'
            }),
        }


class RecruteurProfilForm(forms.ModelForm):
    class Meta:
        model = Recruteur
        fields = [
            'poste',
            'service',
        ]

        widgets = {
            'poste': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Exemple : Responsable RH'
            }),
            'service': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Exemple : Ressources humaines'
            }),
        }