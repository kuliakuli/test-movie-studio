from django import forms
from .models import Movie, Director


class MovieForm(forms.ModelForm):

    class Meta:
        model = Movie

        fields = [
            "title",
            "year",
            "genre",
            "budget",
            "description",
            "director",
        ]

        labels = {
            "title": "Название фильма",
            "year": "Год выпуска",
            "genre": "Жанр",
            "budget": "Бюджет",
            "description": "Описание",
            "director": "Режиссёр",
        }

        widgets = {
            "title": forms.TextInput(attrs={
                "placeholder": "Введите название"
            }),
            "year": forms.NumberInput(),
            "genre": forms.TextInput(),
            "budget": forms.NumberInput(attrs={
                "step": "0.01"
            }),
            "description": forms.Textarea(attrs={
                "rows": 5
            }),
            "director": forms.Select(),
        }

    def clean_budget(self):
        budget = self.cleaned_data["budget"]

        if budget < 0:
            raise forms.ValidationError(
                "Бюджет не может быть отрицательным."
            )

        return budget

    def clean_year(self):
        year = self.cleaned_data["year"]

        if year < 1888:
            raise forms.ValidationError(
                "Год выпуска не может быть раньше 1888 года."
            )

        return year

class MovieFilterForm(forms.Form):

    q = forms.CharField(
        required=False,
        label="Поиск",
        widget=forms.TextInput(attrs={
            "placeholder": "Название или описание"
        })
    )

    genre = forms.CharField(
        required=False,
        label="Жанр"
    )

    director = forms.ModelChoiceField(
        queryset=Director.objects.all(),
        required=False,
        label="Режиссёр",
        empty_label="Все режиссёры"
    )

    year_from = forms.IntegerField(
        required=False,
        label="Год от",
        min_value=1888
    )

    year_to = forms.IntegerField(
        required=False,
        label="Год до",
        min_value=1888
    )