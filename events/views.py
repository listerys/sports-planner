import json
from django.conf import settings
import math
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.http import HttpResponseRedirect, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.utils import timezone
from django.views.decorators.http import require_POST
from django.views.decorators.csrf import csrf_exempt
from django.db.models import Q, Avg

from .forms import EventForm, UserProfileForm, EventReviewForm, VenueReviewForm, EventPhotoForm
from .models import Event, UserProfile, Venue, Sport, Friendship, EventReview, VenueReview, EventPhoto, Achievement, EventParticipation

FASTAPI_BASE_URL = getattr(settings, 'FASTAPI_BASE_URL', 'http://127.0.0.1:8001')

def signup(request):
    if request.method == 'POST':
        form = UserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            UserProfile.objects.create(user=user)
            login(request, user)
            return redirect('event_list')
    else:
        form = UserCreationForm()
    return render(request, 'registration/signup.html', {'form': form})

@login_required
def event_list(request):
    events = (
        Event.objects.select_related('sport', 'venue', 'created_by')
        .prefetch_related('participants')
        .order_by('datetime')
    )
    return render(request, 'events/event_list.html', {'events': events, 'FASTAPI_BASE_URL': FASTAPI_BASE_URL})

@login_required
def event_create(request):
    if request.method == 'POST':
        form = EventForm(request.POST)
        if form.is_valid():
            ev = form.save(commit=False)
            ev.created_by = request.user
            ev.save()
            ev.participants.add(request.user)
            # update creator stats
            creator_profile, _ = UserProfile.objects.get_or_create(user=request.user)
            creator_profile.events_created += 1
            creator_profile.events_attended += 1
            # distance and carbon saved (heuristic) if home and venue known
            if creator_profile.home_lat is not None and creator_profile.home_lon is not None and ev.venue:
                try:
                    distance_km = _haversine_km(
                        creator_profile.home_lat, creator_profile.home_lon,
                        ev.venue.latitude, ev.venue.longitude
                    )
                    creator_profile.total_distance_km += distance_km
                    # heuristic: short trips (<= 3km) assumed to be walking/biking → saved vs car
                    if distance_km <= 3.0:
                        creator_profile.carbon_saved_kg += distance_km * 0.192
                except Exception:
                    pass
            creator_profile.save()
            messages.success(request, 'Event created.')
            return redirect('event_detail', pk=ev.pk)
    else:
        form = EventForm()
    return render(request, 'events/event_create.html', {'form': form})

@login_required
def event_detail(request, pk):
    ev = get_object_or_404(Event, pk=pk)
    profile, _ = UserProfile.objects.get_or_create(user=request.user)
    return render(request, 'events/event_detail.html', {
        'event': ev,
        'profile': profile,
        'FASTAPI_BASE_URL': FASTAPI_BASE_URL,
    })

@login_required
def event_rsvp(request, pk):
    ev = get_object_or_404(Event, pk=pk)
    if request.user in ev.participants.all():
        ev.participants.remove(request.user)
        # decrement stats safely
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        if profile.events_attended > 0:
            profile.events_attended -= 1
            profile.save()
        messages.info(request, 'You left the event.')
    else:
        ev.participants.add(request.user)
        profile, _ = UserProfile.objects.get_or_create(user=request.user)
        profile.events_attended += 1
        # distance and carbon saved (heuristic) if home and venue known
        if profile.home_lat is not None and profile.home_lon is not None and ev.venue:
            try:
                distance_km = _haversine_km(
                    profile.home_lat, profile.home_lon,
                    ev.venue.latitude, ev.venue.longitude
                )
                profile.total_distance_km += distance_km
                if distance_km <= 3.0:
                    profile.carbon_saved_kg += distance_km * 0.192
                # record participation entry
                EventParticipation.objects.update_or_create(
                    event=ev, user=request.user,
                    defaults={
                        'transport_mode': 'walk/bike' if distance_km <= 3.0 else '',
                        'distance_km': distance_km,
                        'carbon_emitted_kg': 0.0 if distance_km <= 3.0 else distance_km * 0.192,
                    }
                )
            except Exception:
                pass
        profile.save()
        messages.success(request, 'You joined the event.')
    return redirect('event_detail', pk=pk)


def _haversine_km(lat1, lon1, lat2, lon2):
    """Compute great-circle distance between two points on Earth in kilometers."""
    R = 6371.0
    phi1 = math.radians(lat1)
    phi2 = math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2.0) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2.0) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c


@login_required
def api_venues(request):
    """API endpoint to get all venues for the map"""
    venues = Venue.objects.all()
    venues_data = []
    for venue in venues:
        venues_data.append({
            'id': venue.id,
            'name': venue.name,
            'address': venue.address,
            'latitude': venue.latitude,
            'longitude': venue.longitude,
            'is_indoor': venue.is_indoor,
            'description': venue.description,
            'sports_supported': venue.sports_supported or []
        })
    return JsonResponse(venues_data, safe=False)


# Social Features Views

@login_required
def profile_view(request, username):
    """View user profile"""
    user = get_object_or_404(User, username=username)
    profile = get_object_or_404(UserProfile, user=user)
    
    # Check if profile is public or if user is viewing their own profile
    if not profile.is_public and user != request.user:
        messages.error(request, "This profile is private.")
        return redirect('event_list')
    
    # Get user's recent events
    recent_events = Event.objects.filter(participants=user).order_by('-datetime')[:5]
    created_events = Event.objects.filter(created_by=user).order_by('-datetime')[:5]
    
    # Get friendship status
    friendship_status = None
    if user != request.user:
        friendship = Friendship.objects.filter(
            Q(from_user=request.user, to_user=user) | Q(from_user=user, to_user=request.user)
        ).first()
        if friendship:
            friendship_status = friendship.status
    
    context = {
        'profile_user': user,
        'profile': profile,
        'recent_events': recent_events,
        'created_events': created_events,
        'friendship_status': friendship_status,
    }
    return render(request, 'events/profile.html', context)


@login_required
def profile_edit(request):
    """Edit user profile"""
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        form = UserProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile_view', username=request.user.username)
    else:
        form = UserProfileForm(instance=profile)
    
    return render(request, 'events/profile_edit.html', {'form': form})


@login_required
@require_POST
def send_friend_request(request, username):
    """Send a friend request"""
    to_user = get_object_or_404(User, username=username)
    
    if to_user == request.user:
        if request.headers.get('Content-Type') == 'application/json':
            return JsonResponse({'success': False, 'error': 'You cannot send a friend request to yourself.'})
        messages.error(request, "You cannot send a friend request to yourself.")
        return redirect('profile_view', username=username)
    
    # Check if friendship already exists
    friendship = Friendship.objects.filter(
        Q(from_user=request.user, to_user=to_user) | Q(from_user=to_user, to_user=request.user)
    ).first()
    
    if friendship:
        if request.headers.get('Content-Type') == 'application/json':
            return JsonResponse({'success': False, 'error': 'Friend request already exists.'})
        messages.error(request, "Friend request already exists.")
        return redirect('profile_view', username=username)
    
    # Create friend request
    Friendship.objects.create(from_user=request.user, to_user=to_user, status='pending')
    
    if request.headers.get('Content-Type') == 'application/json':
        return JsonResponse({'success': True, 'message': f'Friend request sent to {to_user.username}!'})
    
    messages.success(request, f"Friend request sent to {to_user.username}!")
    return redirect('profile_view', username=username)


@login_required
@require_POST
def respond_friend_request(request, friendship_id, action):
    """Accept or decline a friend request"""
    friendship = get_object_or_404(Friendship, id=friendship_id, to_user=request.user)
    
    if action == 'accept':
        friendship.status = 'accepted'
        friendship.save()
        messages.success(request, f"You are now friends with {friendship.from_user.username}!")
    elif action == 'decline':
        friendship.status = 'declined'
        friendship.save()
        messages.info(request, f"Friend request from {friendship.from_user.username} declined.")
    
    return redirect('friends')


@login_required
def friends(request):
    """View friends and friend requests"""
    profile = get_object_or_404(UserProfile, user=request.user)
    friends = profile.get_friends()
    pending_requests = profile.get_pending_requests()
    sent_requests = profile.get_sent_requests()
    
    context = {
        'friends': friends,
        'pending_requests': pending_requests,
        'sent_requests': sent_requests,
    }
    return render(request, 'events/friends.html', context)


@login_required
def leaderboard(request):
    """View leaderboards"""
    # Most active participants
    most_active = UserProfile.objects.filter(
        user__is_active=True
    ).order_by('-events_attended')[:10]
    
    # Most eco-friendly users
    eco_friendly = UserProfile.objects.filter(
        user__is_active=True,
        carbon_saved_kg__gt=0
    ).order_by('-carbon_saved_kg')[:10]
    
    # Most event creators
    most_creators = UserProfile.objects.filter(
        user__is_active=True
    ).order_by('-events_created')[:10]
    
    context = {
        'most_active': most_active,
        'eco_friendly': eco_friendly,
        'most_creators': most_creators,
    }
    return render(request, 'events/leaderboard.html', context)


@login_required
def discover_users(request):
    """Discover and find users to add as friends"""
    search_query = request.GET.get('search', '')
    sport_filter = request.GET.get('sport', '')
    
    # Get current user's friends to exclude them
    current_profile = get_object_or_404(UserProfile, user=request.user)
    friends = current_profile.get_friends()
    friend_ids = [friend.id for friend in friends]
    
    # Base queryset - exclude current user and existing friends
    users = User.objects.filter(
        is_active=True,
        userprofile__is_public=True
    ).exclude(
        id=request.user.id
    ).exclude(
        id__in=friend_ids
    ).select_related('userprofile')
    
    # Apply search filter
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query)
        )
    
    # Apply sport filter
    if sport_filter:
        users = users.filter(userprofile__preferred_sports__name=sport_filter)
    
    # Get pending friend requests to show status
    pending_requests = Friendship.objects.filter(
        from_user=request.user,
        status='pending'
    ).values_list('to_user_id', flat=True)
    
    # Paginate results
    from django.core.paginator import Paginator
    paginator = Paginator(users, 12)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    # Get all sports for filter dropdown
    from .models import Sport
    sports = Sport.objects.all()
    
    context = {
        'page_obj': page_obj,
        'search_query': search_query,
        'sport_filter': sport_filter,
        'sports': sports,
        'pending_requests': pending_requests,
    }
    return render(request, 'events/discover_users.html', context)


@login_required
def add_event_review(request, event_id):
    """Add a review for an event"""
    event = get_object_or_404(Event, id=event_id)
    
    # Check if user attended the event
    if request.user not in event.participants.all():
        messages.error(request, "You can only review events you attended.")
        return redirect('event_detail', pk=event_id)
    
    # Check if user already reviewed
    existing_review = EventReview.objects.filter(event=event, user=request.user).first()
    
    if request.method == 'POST':
        form = EventReviewForm(request.POST, instance=existing_review)
        if form.is_valid():
            review = form.save(commit=False)
            review.event = event
            review.user = request.user
            review.save()
            messages.success(request, "Review submitted successfully!")
            return redirect('event_detail', pk=event_id)
    else:
        form = EventReviewForm(instance=existing_review)
    
    return render(request, 'events/add_review.html', {'form': form, 'event': event, 'type': 'event'})


@login_required
def add_venue_review(request, venue_id):
    """Add a review for a venue"""
    venue = get_object_or_404(Venue, id=venue_id)
    
    # Check if user already reviewed
    existing_review = VenueReview.objects.filter(venue=venue, user=request.user).first()
    
    if request.method == 'POST':
        form = VenueReviewForm(request.POST, instance=existing_review)
        if form.is_valid():
            review = form.save(commit=False)
            review.venue = venue
            review.user = request.user
            review.save()
            messages.success(request, "Review submitted successfully!")
            return redirect('venue_detail', venue_id=venue_id)
    else:
        form = VenueReviewForm(instance=existing_review)
    
    return render(request, 'events/add_review.html', {'form': form, 'venue': venue, 'type': 'venue'})


@login_required
def add_event_photo(request, event_id):
    """Add a photo to an event"""
    event = get_object_or_404(Event, id=event_id)
    
    # Check if user attended the event
    if request.user not in event.participants.all():
        messages.error(request, "You can only add photos to events you attended.")
        return redirect('event_detail', pk=event_id)
    
    if request.method == 'POST':
        form = EventPhotoForm(request.POST, request.FILES)
        if form.is_valid():
            photo = form.save(commit=False)
            photo.event = event
            photo.user = request.user
            photo.save()
            messages.success(request, "Photo added successfully!")
            return redirect('event_detail', pk=event_id)
    else:
        form = EventPhotoForm()
    
    return render(request, 'events/add_photo.html', {'form': form, 'event': event})


@login_required
def venue_detail(request, venue_id):
    """View venue details with reviews"""
    venue = get_object_or_404(Venue, id=venue_id)
    reviews = VenueReview.objects.filter(venue=venue).order_by('-created_at')
    
    # Calculate average rating
    avg_rating = reviews.aggregate(avg_rating=Avg('rating'))['avg_rating'] or 0
    
    # Get upcoming events at this venue
    upcoming_events = Event.objects.filter(venue=venue, datetime__gte=timezone.now()).order_by('datetime')[:5]
    
    context = {
        'venue': venue,
        'reviews': reviews,
        'avg_rating': round(avg_rating, 1),
        'upcoming_events': upcoming_events,
    }
    return render(request, 'events/venue_detail.html', context)

