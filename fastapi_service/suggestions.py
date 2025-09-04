from typing import Dict, Any, List
def build_suggestion(event: Dict[str, Any], weather: Dict[str, Any], venues: List[Dict[str, Any]]) -> str:
    risk = weather.get('risk_level', 'unknown')
    lines = []
    if risk == 'high':
        indoor = [v for v in venues if v.get('is_indoor')]
        if indoor:
            v = indoor[0]
            lines.append(f"Rain risk detected. Try indoor: <b>{v['name']}</b> ({v['lat']:.4f},{v['lon']:.4f}).")
        else:
            lines.append("Rain risk detected. Consider rescheduling to a later time.")
    elif risk == 'medium':
        lines.append("Weather is borderline. Hydrate and consider a backup indoor venue.")
    else:
        lines.append("Looks good! Enjoy the game.")
    return "<div>" + " ".join(lines) + "</div>"
