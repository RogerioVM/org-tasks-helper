
from django import forms


class SessionForm(forms.Form):
    user_id = forms.CharField(
        max_length=255,
        label="User ID",
    )


class TaskForm(forms.Form):
    title = forms.CharField(max_length=200)

    description = forms.CharField(
        widget=forms.Textarea,
    )

    frequency = forms.IntegerField(min_value=1)

    first_date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        input_formats=["%Y-%m-%d"],
    )

    date = forms.DateField(
        widget=forms.DateInput(attrs={"type": "date"}),
        input_formats=["%Y-%m-%d"],
    )

    notify = forms.BooleanField(
        required=False,
        initial=False,
    )


class UserCreateForm(forms.Form):
    name = forms.CharField(max_length=100)
    lastname = forms.CharField(max_length=100)
    age = forms.IntegerField(min_value=1)
    contact = forms.CharField(max_length=200)

    email = forms.EmailField(
        required=False,
    )


class UserUpdateForm(forms.Form):
    name = forms.CharField(max_length=100)
    lastname = forms.CharField(max_length=100)
    age = forms.IntegerField(min_value=1)
    contact = forms.CharField(max_length=200)

    email = forms.EmailField(
        required=False,
    )
