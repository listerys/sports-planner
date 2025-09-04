from django.db import models
from django.contrib.auth.models import User

SPORT_CHOICES = [
    ('soccer', 'Soccer'),
    ('basketball', 'Basketball'),
    ('running', 'Running'),
    ('tennis', 'Tennis'),
]

class Venue(models.Model):
    name = models.CharField(max_length=255)
    address = models.CharField(max_length=500)
    latitude = models.FloatField()
    longitude = models.FloatField()
    is_indoor = models.BooleanField(default=False)
    description = models.TextField(blank=True)
    sports_supported = models.JSONField(default=list, blank=True)  # List of supported sports
    
    class Meta:
        ordering = ['name']
    
    def __str__(self):
        return self.name
    
    @property
    def coordinates(self):
        return f"{self.latitude}, {self.longitude}"

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    home_lat = models.FloatField(null=True, blank=True)
    home_lon = models.FloatField(null=True, blank=True)

    def __str__(self):
        return f"Profile({self.user.username})"

class Event(models.Model):
    sport = models.CharField(max_length=32, choices=SPORT_CHOICES, default='soccer')
    datetime = models.DateTimeField()
    venue = models.ForeignKey(Venue, on_delete=models.CASCADE, related_name='events', null=True, blank=True)
    # Keep old fields temporarily for migration
    location_text = models.CharField(max_length=255, blank=True, null=True)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True)
    is_indoor = models.BooleanField(default=False)
    is_public = models.BooleanField(default=True)
    created_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='created_events')
    participants = models.ManyToManyField(User, related_name='events_joined', blank=True)

    def __str__(self):
        if self.venue:
            return f"{self.get_sport_display()} @ {self.venue.name} ({self.datetime})"
        else:
            return f"{self.get_sport_display()} @ {self.location_text or 'Unknown Location'} ({self.datetime})"
    
    @property
    def location_text_display(self):
        if self.venue:
            return self.venue.name
        return self.location_text or 'Unknown Location'
    
    @property
    def latitude_display(self):
        if self.venue:
            return self.venue.latitude
        return self.latitude
    
    @property
    def longitude_display(self):
        if self.venue:
            return self.venue.longitude
        return self.longitude
    
    @property
    def is_indoor_display(self):
        if self.venue:
            return self.venue.is_indoor
        return self.is_indoor
