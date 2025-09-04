from django.urls import path
from . import views

urlpatterns = [
    path('', views.event_list, name='event_list'),
    path('events/create/', views.event_create, name='event_create'),
    path('events/<int:pk>/', views.event_detail, name='event_detail'),
    path('events/<int:pk>/rsvp/', views.event_rsvp, name='event_rsvp'),
    path('api/venues/', views.api_venues, name='api_venues'),
    
    # Social Features
    path('profile/<str:username>/', views.profile_view, name='profile_view'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('friends/', views.friends, name='friends'),
    path('discover/', views.discover_users, name='discover_users'),
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    
    # Friend system
    path('friend-request/<str:username>/', views.send_friend_request, name='send_friend_request'),
    path('friend-request/<int:friendship_id>/<str:action>/', views.respond_friend_request, name='respond_friend_request'),
    
    # Reviews and ratings
    path('events/<int:event_id>/review/', views.add_event_review, name='add_event_review'),
    path('venues/<int:venue_id>/review/', views.add_venue_review, name='add_venue_review'),
    path('venues/<int:venue_id>/', views.venue_detail, name='venue_detail'),
    
    # Photo sharing
    path('events/<int:event_id>/photo/', views.add_event_photo, name='add_event_photo'),
]
