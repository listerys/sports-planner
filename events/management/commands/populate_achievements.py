from django.core.management.base import BaseCommand
from events.models import Achievement


class Command(BaseCommand):
    help = 'Populate initial achievements'

    def handle(self, *args, **options):
        achievements_data = [
            {
                'name': 'First Event',
                'description': 'Attend your first sports event',
                'icon': '🎯',
                'category': 'participation',
                'requirement': {'events_attended': 1}
            },
            {
                'name': 'Event Organizer',
                'description': 'Create your first event',
                'icon': '📅',
                'category': 'participation',
                'requirement': {'events_created': 1}
            },
            {
                'name': 'Social Butterfly',
                'description': 'Make your first friend',
                'icon': '👥',
                'category': 'social',
                'requirement': {'friends_count': 1}
            },
            {
                'name': 'Eco Warrior',
                'description': 'Save 10kg of CO2 through eco-friendly transport',
                'icon': '🌱',
                'category': 'eco_friendly',
                'requirement': {'carbon_saved_kg': 10}
            },
            {
                'name': 'Regular Player',
                'description': 'Attend 10 events',
                'icon': '🏃‍♂️',
                'category': 'participation',
                'requirement': {'events_attended': 10}
            },
            {
                'name': 'Community Builder',
                'description': 'Create 5 events',
                'icon': '🏗️',
                'category': 'participation',
                'requirement': {'events_created': 5}
            },
            {
                'name': 'Green Champion',
                'description': 'Save 50kg of CO2 through eco-friendly transport',
                'icon': '🌍',
                'category': 'eco_friendly',
                'requirement': {'carbon_saved_kg': 50}
            },
            {
                'name': 'Reviewer',
                'description': 'Write your first review',
                'icon': '⭐',
                'category': 'social',
                'requirement': {'reviews_written': 1}
            },
            {
                'name': 'Photographer',
                'description': 'Share your first event photo',
                'icon': '📸',
                'category': 'social',
                'requirement': {'photos_shared': 1}
            },
            {
                'name': 'Veteran',
                'description': 'Attend 50 events',
                'icon': '🏆',
                'category': 'participation',
                'requirement': {'events_attended': 50}
            }
        ]

        for achievement_data in achievements_data:
            achievement, created = Achievement.objects.get_or_create(
                name=achievement_data['name'],
                defaults=achievement_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created achievement: {achievement.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Achievement already exists: {achievement.name}')
                )

        self.stdout.write(
            self.style.SUCCESS('Successfully populated achievements!')
        )
