from django.core.management.base import BaseCommand
from events.models import Venue

class Command(BaseCommand):
    help = 'Populate database with NYC sports venues'

    def handle(self, *args, **options):
        venues_data = [
            # Central Park Area
            {
                'name': 'Central Park Great Lawn',
                'address': 'Central Park, New York, NY 10024',
                'latitude': 40.7829,
                'longitude': -73.9654,
                'is_indoor': False,
                'description': 'Large open field perfect for soccer, running, and outdoor activities',
                'sports_supported': ['soccer', 'running']
            },
            {
                'name': 'Central Park Tennis Courts',
                'address': 'Central Park, New York, NY 10024',
                'latitude': 40.7831,
                'longitude': -73.9712,
                'is_indoor': False,
                'description': 'Multiple tennis courts in Central Park',
                'sports_supported': ['tennis']
            },
            {
                'name': 'Central Park Basketball Courts',
                'address': 'Central Park, New York, NY 10024',
                'latitude': 40.7847,
                'longitude': -73.9697,
                'is_indoor': False,
                'description': 'Outdoor basketball courts',
                'sports_supported': ['basketball']
            },
            
            # Brooklyn
            {
                'name': 'Prospect Park Long Meadow',
                'address': 'Prospect Park, Brooklyn, NY 11215',
                'latitude': 40.6602,
                'longitude': -73.9690,
                'is_indoor': False,
                'description': 'Large open meadow for soccer and running',
                'sports_supported': ['soccer', 'running']
            },
            {
                'name': 'Brooklyn Bridge Park Basketball Courts',
                'address': 'Brooklyn Bridge Park, Brooklyn, NY 11201',
                'latitude': 40.7021,
                'longitude': -73.9967,
                'is_indoor': False,
                'description': 'Waterfront basketball courts with city views',
                'sports_supported': ['basketball']
            },
            {
                'name': 'McCarren Park Tennis Courts',
                'address': 'McCarren Park, Brooklyn, NY 11211',
                'latitude': 40.7189,
                'longitude': -73.9497,
                'is_indoor': False,
                'description': 'Well-maintained tennis courts',
                'sports_supported': ['tennis']
            },
            
            # Queens
            {
                'name': 'Flushing Meadows Corona Park Soccer Fields',
                'address': 'Flushing Meadows Corona Park, Queens, NY 11368',
                'latitude': 40.7505,
                'longitude': -73.8454,
                'is_indoor': False,
                'description': 'Multiple soccer fields in Queens largest park',
                'sports_supported': ['soccer']
            },
            {
                'name': 'Astoria Park Running Track',
                'address': 'Astoria Park, Queens, NY 11102',
                'latitude': 40.7834,
                'longitude': -73.9217,
                'is_indoor': False,
                'description': 'Running track along the East River',
                'sports_supported': ['running']
            },
            {
                'name': 'Forest Park Tennis Courts',
                'address': 'Forest Park, Queens, NY 11427',
                'latitude': 40.7005,
                'longitude': -73.8467,
                'is_indoor': False,
                'description': 'Tennis courts in Forest Park',
                'sports_supported': ['tennis']
            },
            
            # Manhattan
            {
                'name': 'Riverside Park Basketball Courts',
                'address': 'Riverside Park, New York, NY 10069',
                'latitude': 40.7755,
                'longitude': -73.9819,
                'is_indoor': False,
                'description': 'Basketball courts along the Hudson River',
                'sports_supported': ['basketball']
            },
            {
                'name': 'East River Park Running Path',
                'address': 'East River Park, New York, NY 10009',
                'latitude': 40.7148,
                'longitude': -73.9714,
                'is_indoor': False,
                'description': 'Scenic running path along the East River',
                'sports_supported': ['running']
            },
            {
                'name': 'Washington Square Park Basketball Courts',
                'address': 'Washington Square Park, New York, NY 10012',
                'latitude': 40.7308,
                'longitude': -73.9973,
                'is_indoor': False,
                'description': 'Historic basketball courts in Greenwich Village',
                'sports_supported': ['basketball']
            },
            
            # Bronx
            {
                'name': 'Van Cortlandt Park Running Trails',
                'address': 'Van Cortlandt Park, Bronx, NY 10471',
                'latitude': 40.8987,
                'longitude': -73.8869,
                'is_indoor': False,
                'description': 'Extensive running trails in the Bronx',
                'sports_supported': ['running']
            },
            {
                'name': 'Pelham Bay Park Soccer Fields',
                'address': 'Pelham Bay Park, Bronx, NY 10464',
                'latitude': 40.8628,
                'longitude': -73.7974,
                'is_indoor': False,
                'description': 'Large soccer fields in Bronx largest park',
                'sports_supported': ['soccer']
            },
            {
                'name': 'Crotona Park Tennis Courts',
                'address': 'Crotona Park, Bronx, NY 10457',
                'latitude': 40.8407,
                'longitude': -73.8954,
                'is_indoor': False,
                'description': 'Tennis courts in Crotona Park',
                'sports_supported': ['tennis']
            },
            
            # Indoor Venues
            {
                'name': 'Chelsea Piers Sports Complex',
                'address': '62 Chelsea Piers, New York, NY 10011',
                'latitude': 40.7484,
                'longitude': -74.0097,
                'is_indoor': True,
                'description': 'Indoor sports complex with basketball courts, soccer fields, and more',
                'sports_supported': ['basketball', 'soccer', 'tennis']
            },
            {
                'name': 'Manhattan Fencing Center',
                'address': '247 W 30th St, New York, NY 10001',
                'latitude': 40.7484,
                'longitude': -73.9947,
                'is_indoor': True,
                'description': 'Indoor sports facility',
                'sports_supported': ['basketball', 'tennis']
            },
            {
                'name': 'Brooklyn Sports Club',
                'address': '255 5th Ave, Brooklyn, NY 11215',
                'latitude': 40.6701,
                'longitude': -73.9880,
                'is_indoor': True,
                'description': 'Indoor sports facility with multiple courts',
                'sports_supported': ['basketball', 'tennis']
            },
            
            # More Outdoor Venues
            {
                'name': 'Randall\'s Island Sports Fields',
                'address': 'Randall\'s Island, New York, NY 10035',
                'latitude': 40.7932,
                'longitude': -73.9217,
                'is_indoor': False,
                'description': 'Multiple sports fields on Randall\'s Island',
                'sports_supported': ['soccer', 'running', 'tennis']
            },
            {
                'name': 'Governors Island Running Path',
                'address': 'Governors Island, New York, NY 10004',
                'latitude': 40.6895,
                'longitude': -74.0168,
                'is_indoor': False,
                'description': 'Scenic running path around Governors Island',
                'sports_supported': ['running']
            },
            {
                'name': 'Hudson River Park Basketball Courts',
                'address': 'Hudson River Park, New York, NY 10014',
                'latitude': 40.7389,
                'longitude': -74.0097,
                'is_indoor': False,
                'description': 'Basketball courts along the Hudson River',
                'sports_supported': ['basketball']
            },
            {
                'name': 'Battery Park Running Path',
                'address': 'Battery Park, New York, NY 10004',
                'latitude': 40.7033,
                'longitude': -74.0170,
                'is_indoor': False,
                'description': 'Running path with harbor views',
                'sports_supported': ['running']
            },
            {
                'name': 'Bryant Park Basketball Courts',
                'address': 'Bryant Park, New York, NY 10018',
                'latitude': 40.7536,
                'longitude': -73.9832,
                'is_indoor': False,
                'description': 'Basketball courts in Midtown Manhattan',
                'sports_supported': ['basketball']
            },
            {
                'name': 'Madison Square Park Tennis Courts',
                'address': 'Madison Square Park, New York, NY 10010',
                'latitude': 40.7411,
                'longitude': -73.9867,
                'is_indoor': False,
                'description': 'Tennis courts in Madison Square Park',
                'sports_supported': ['tennis']
            },
            {
                'name': 'Union Square Park Basketball Courts',
                'address': 'Union Square Park, New York, NY 10003',
                'latitude': 40.7359,
                'longitude': -73.9911,
                'is_indoor': False,
                'description': 'Basketball courts in Union Square',
                'sports_supported': ['basketball']
            },
            {
                'name': 'Tompkins Square Park Basketball Courts',
                'address': 'Tompkins Square Park, New York, NY 10009',
                'latitude': 40.7265,
                'longitude': -73.9815,
                'is_indoor': False,
                'description': 'Basketball courts in East Village',
                'sports_supported': ['basketball']
            },
            {
                'name': 'Stuyvesant Town Running Track',
                'address': 'Stuyvesant Town, New York, NY 10009',
                'latitude': 40.7308,
                'longitude': -73.9774,
                'is_indoor': False,
                'description': 'Running track in Stuyvesant Town',
                'sports_supported': ['running']
            }
        ]
        
        created_count = 0
        for venue_data in venues_data:
            venue, created = Venue.objects.get_or_create(
                name=venue_data['name'],
                defaults=venue_data
            )
            if created:
                created_count += 1
                self.stdout.write(f"Created venue: {venue.name}")
            else:
                self.stdout.write(f"Venue already exists: {venue.name}")
        
        self.stdout.write(
            self.style.SUCCESS(f'Successfully processed {len(venues_data)} venues. Created {created_count} new venues.')
        )
