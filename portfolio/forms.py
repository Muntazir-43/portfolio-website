from django import forms
from .models import ContactMessage, Comment

class HoneypotMixin(forms.Form):
    """Hidden field real users never fill; bots usually do."""
    website = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'tabindex': '-1', 'autocomplete': 'off',
            'style': 'position:absolute;left:-9999px;opacity:0;height:0;width:0;',
            'aria-hidden': 'true',
        }),
    )

    def clean_website(self):
        if self.cleaned_data.get('website'):
            raise forms.ValidationError("Spam detected.")
        return ''


class ContactForm(HoneypotMixin, forms.ModelForm):
    class Meta:
        model = ContactMessage
        fields = ['first_name', 'last_name', 'email', 'budget_range', 'message']
        widgets = {
            'first_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name', 'required': True}),
            'last_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name', 'required': True}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email', 'required': True}),
            'budget_range': forms.Select(attrs={'class': 'form-control cs_select_option', 'required': True}, choices=[
                ('', 'Select your budget'),
                ('0-100', '$0 - $100'),
                ('100-200', '$100 - $200'),
                ('200-500', '$200 - $500'),
                ('500-1000', '$500 - $1000'),
                ('1000+', '$1000+'),
            ]),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Your message', 'cols': '30', 'rows': '5', 'required': True}),
        }

class CommentForm(HoneypotMixin, forms.ModelForm):
    class Meta:
        model = Comment
        fields = ['name', 'email', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Name', 'required': True}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email', 'required': True}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Your message', 'rows': '5', 'required': True}),
        }
