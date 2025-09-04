from django.contrib import admin
from .models import Event, UserProfile, Venue, Sport, Friendship, EventReview, VenueReview, EventPhoto, Achievement

@admin.register(Sport)
class SportAdmin(admin.ModelAdmin):
    list_display = ['display_name', 'name', 'icon', 'is_indoor_compatible', 'is_outdoor_compatible']
    search_fields = ['name', 'display_name', 'description']
    list_filter = ['is_indoor_compatible', 'is_outdoor_compatible']


@admin.register(Venue)
class VenueAdmin(admin.ModelAdmin):
    list_display = ['name', 'address', 'latitude', 'longitude', 'is_indoor', 'sports_supported']
    list_filter = ['is_indoor', 'sports_supported']
    search_fields = ['name', 'address']
    readonly_fields = ['coordinates']

@admin.register(Event)
class EventAdmin(admin.ModelAdmin):
    list_display = ['sport', 'venue', 'datetime', 'created_by', 'participant_count', 'is_public']
    list_filter = ['sport', 'is_public', 'datetime', 'venue__is_indoor']
    search_fields = ['venue__name', 'created_by__username', 'notes']
    date_hierarchy = 'datetime'
    filter_horizontal = ['participants']
    readonly_fields = ['created_at', 'updated_at']
    
    def participant_count(self, obj):
        return obj.participants.count()
    participant_count.short_description = 'Participants'

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'events_attended', 'events_created', 'carbon_saved_kg', 'is_public']
    search_fields = ['user__username', 'bio']
    list_filter = ['is_public', 'allow_friend_requests', 'show_location']
    filter_horizontal = ['preferred_sports']
    readonly_fields = ['created_at', 'updated_at', 'events_attended', 'events_created', 'carbon_saved_kg', 'total_distance_km']

@admin.register(Friendship)
class FriendshipAdmin(admin.ModelAdmin):
    list_display = ['from_user', 'to_user', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['from_user__username', 'to_user__username']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(EventReview)
class EventReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'event', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'event__sport__display_name', 'comment']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(VenueReview)
class VenueReviewAdmin(admin.ModelAdmin):
    list_display = ['user', 'venue', 'rating', 'created_at']
    list_filter = ['rating', 'created_at']
    search_fields = ['user__username', 'venue__name', 'comment']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(EventPhoto)
class EventPhotoAdmin(admin.ModelAdmin):
    list_display = ['user', 'event', 'created_at']
    list_filter = ['created_at']
    search_fields = ['user__username', 'event__sport__display_name', 'caption']
    readonly_fields = ['created_at']

@admin.register(Achievement)
class AchievementAdmin(admin.ModelAdmin):
    list_display = ['name', 'category', 'icon', 'is_active']
    list_filter = ['category', 'is_active']
    search_fields = ['name', 'description']
