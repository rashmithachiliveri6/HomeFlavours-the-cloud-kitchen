from django import forms
from django.contrib.auth.models import User
from .models import ChefApplication, Dish

class UserSignupForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))
    confirm_password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirm Password'}))

    class Meta:
        model = User
        fields = ['email', 'username']
        widgets = {
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'username': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get("password")
        confirm_password = cleaned_data.get("confirm_password")

        if password != confirm_password:
            raise forms.ValidationError("Passwords do not match")
        return cleaned_data

class UserLoginForm(forms.Form):
    username = forms.CharField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Username or Email'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Password'}))


class ChefApplicationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Create a Password'}))
    
    CUISINE_CHOICES = [
        ('South Indian', 'South Indian'),
        ('North Indian', 'North Indian'),
        ('Healthy', 'Healthy'),
        ('Desserts', 'Desserts'),
        ('Multi-cuisine', 'Multi-cuisine'),
    ]
    
    SLOT_CHOICES = [
        ('Morning', 'Morning'),
        ('Afternoon', 'Afternoon'),
        ('Evening', 'Evening'),
    ]

    cuisine = forms.ChoiceField(choices=CUISINE_CHOICES, widget=forms.Select(attrs={'class': 'form-control'}))
    available_slots = forms.MultipleChoiceField(
        choices=SLOT_CHOICES, 
        widget=forms.CheckboxSelectMultiple,
        help_text="Select all that apply"
    )

    class Meta:
        model = ChefApplication
        exclude = ['submitted_at', 'reviewed', 'approved']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Full Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email Address'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'locality': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Area / Locality'}),
            'experience': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of Experience'}),
            'speciality': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Traditional Andhra food'}),
            'signature_dish': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your best dish'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Tell us about your cooking journey...'}),
            'water_source': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Municipal, RO, Borewell'}),
            'fssai_license': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'License Number (Optional)'}),
            'max_orders_per_day': forms.NumberInput(attrs={'class': 'form-control'}),
            'bank_account_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Account Holder Name'}),
            'upi_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'UPI ID (e.g., name@okaxis)'}),
        }

    def save(self, commit=True):
        app = super().save(commit=False)
        raw = self.cleaned_data.get('password')
        app.set_password(raw)
        
        # Convert multiple choices to comma-separated string
        slots = self.cleaned_data.get('available_slots')
        if slots:
            app.available_slots = ", ".join(slots)
            
        if commit:
            app.save()
        return app

class DishUploadForm(forms.ModelForm):
    class Meta:
        model = Dish
        fields = ['name', 'description', 'price', 'category', 'dietary_preference', 'spice_level', 'portion_size', 'ingredients', 'preparation_time', 'remaining', 'image']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Dish Name'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Describe your dish beautifully...'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': '₹ Price'}),
            'category': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Main Course, Dessert'}),
            'dietary_preference': forms.Select(attrs={'class': 'form-control'}),
            'spice_level': forms.Select(attrs={'class': 'form-control'}),
            'portion_size': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Serves 2'}),
            'ingredients': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Key ingredients...'}),
            'preparation_time': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 45 mins'}),
            'remaining': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'e.g., 8', 'min': '1'}),
            'image': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
