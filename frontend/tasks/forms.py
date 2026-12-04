from django import forms


class TaskCreateForm(forms.Form):
    title = forms.CharField(
        max_length=200,
        required=True,
        label='Task title'
    )

    description = forms.CharField(
        required=False,
        widget=forms.Textarea
    )