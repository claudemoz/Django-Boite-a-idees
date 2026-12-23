from django import forms

from .models import Idee


class IdeeForm(forms.ModelForm):
    class Meta:
        model = Idee
        fields = ["titre", "description"]
        help_texts = {"titre": "Entre 5 et 120 caractères."}
        widgets = {"description": forms.Textarea(attrs={"rows": 7})}

    def clean_titre(self):
        # CharField a déjà retiré les espaces autour du titre.
        titre = self.cleaned_data["titre"]
        if len(titre) < 5:
            raise forms.ValidationError("Le titre doit faire au moins 5 caractères.")
        return titre
