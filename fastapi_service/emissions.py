import os
import sys
from pathlib import Path

# Add Django project to path for model access
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# Initialize Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'green_sports_planner.settings')

try:
    import django
    django.setup()
    from events.models import TransportMode
    
    def get_emission_factors():
        """Get emission factors from database"""
        factors = {}
        modes = TransportMode.objects.filter(is_active=True)
        for mode in modes:
            factors[mode.name] = mode.emission_factor
        return factors
    
    def get_default_speeds():
        """Get default speeds from database"""
        speeds = {}
        modes = TransportMode.objects.filter(is_active=True)
        for mode in modes:
            speeds[mode.name] = mode.average_speed_kmh
        return speeds
    
    # Dynamic loading with fallback
    try:
        EMISSION_FACTORS = get_emission_factors()
        DEFAULT_SPEED_KMH = get_default_speeds()
    except Exception:
        # Fallback to hardcoded values if DB is not available
        EMISSION_FACTORS = {
            "car": 0.192,
            "motorcycle": 0.103,
            "bus": 0.082,
            "transit": 0.082,
            "train": 0.041,
            "bike": 0.0,
            "walk": 0.0,
        }
        DEFAULT_SPEED_KMH = {
            "walk": 5,
            "bike": 15,
            "car": 35,
            "transit": 30,
            "train": 60
        }
except Exception:
    # If Django is not available, use defaults
    EMISSION_FACTORS = {
        "car": 0.192,
        "motorcycle": 0.103,
        "bus": 0.082,
        "transit": 0.082,
        "train": 0.041,
        "bike": 0.0,
        "walk": 0.0,
    }
    DEFAULT_SPEED_KMH = {
        "walk": 5,
        "bike": 15,
        "car": 35,
        "transit": 30,
        "train": 60
    }
