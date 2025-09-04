from django import forms
from .models import Event, Venue, Sport, UserProfile, EventReview, VenueReview, EventPhoto
from django.db import models

class EventForm(forms.ModelForm):
    class Meta:
        model = Event
        fields = ['sport', 'datetime', 'venue', 'is_public', 'max_participants', 'notes']
        widgets = {
            'datetime': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'venue': forms.Select(attrs={'class': 'form-select'}),
            'sport': forms.Select(attrs={'class': 'form-select'}),
            'max_participants': forms.NumberInput(attrs={'class': 'form-control', 'min': '2'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': '3'}),
        }
        labels = {
            'max_participants': 'Maximum Participants (optional)',
            'notes': 'Additional Notes (optional)',
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['sport'].queryset = Sport.objects.all()
        # Use sport.slug-like "name" for option values so front-end filters match venue.sports_supported
        if hasattr(self.fields['sport'], 'to_field_name'):
            self.fields['sport'].to_field_name = 'name'
        self.fields['venue'].queryset = Venue.objects.all()
        
        # Make max_participants and notes optional
        self.fields['max_participants'].required = False
        self.fields['notes'].required = False


class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'preferred_sports', 'is_public', 'allow_friend_requests', 'show_location']
        widgets = {
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': '4', 'placeholder': 'Tell us about yourself...'}),
            'preferred_sports': forms.CheckboxSelectMultiple(),
            'is_public': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'allow_friend_requests': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'show_location': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'bio': 'Bio',
            'preferred_sports': 'Preferred Sports',
            'is_public': 'Public Profile',
            'allow_friend_requests': 'Allow Friend Requests',
            'show_location': 'Show Location',
        }


class EventReviewForm(forms.ModelForm):
    class Meta:
        model = EventReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': '4', 'placeholder': 'Share your experience...'}),
        }
        labels = {
            'rating': 'Rating',
            'comment': 'Review',
        }


class VenueReviewForm(forms.ModelForm):
    class Meta:
        model = VenueReview
        fields = ['rating', 'comment']
        widgets = {
            'rating': forms.Select(attrs={'class': 'form-select'}),
            'comment': forms.Textarea(attrs={'class': 'form-control', 'rows': '4', 'placeholder': 'Share your experience with this venue...'}),
        }
        labels = {
            'rating': 'Rating',
            'comment': 'Review',
        }


class EventPhotoForm(forms.ModelForm):
    class Meta:
        model = EventPhoto
        fields = ['photo', 'caption']
        widgets = {
            'photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'caption': forms.Textarea(attrs={'class': 'form-control', 'rows': '2', 'placeholder': 'Add a caption...'}),
        }
        labels = {
            'photo': 'Photo',
            'caption': 'Caption',
        }
