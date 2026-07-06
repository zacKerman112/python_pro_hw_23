from django import forms


class LoginForm(forms.Form):
    username = forms.CharField(max_length=100)
    age = forms.IntegerField()


class CSVImportForm(forms.Form):
    csv_file = forms.FileField()
    email = forms.EmailField()