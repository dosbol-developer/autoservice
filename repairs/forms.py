from django import forms


class UploadCSVForm(forms.Form):
    """CSV файл жүктеу және бұрынғы деректерді тазарту формасы."""
    csv_file = forms.FileField(
        label="CSV файлды таңдаңыз",
        widget=forms.FileInput(attrs={"class": "form-control", "accept": ".csv"}),
    )
    clear_existing = forms.BooleanField(
        label="Жүктеу алдында ескі жазбаларды өшіру",
        required=False,
        widget=forms.CheckboxInput(attrs={"class": "form-check-input"}),
    )