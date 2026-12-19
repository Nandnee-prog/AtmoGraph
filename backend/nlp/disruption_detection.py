
def detect_disruption(text):
    keywords = {
        # Natural disasters
        "flood": "Natural Disaster",
        "flooding": "Natural Disaster",
        "earthquake": "Natural Disaster",
        "typhoon": "Natural Disaster",
        "drought": "Natural Disaster",
        "storm": "Natural Disaster",

        # Fire
        "fire": "Fire",

        # Labour disruptions
        "strike": "Labor Disruption",

        # Supply disruptions
        "shortage": "Supply Shortage",
        "export restriction": "Geopolitical Disruption",
        "trade ban": "Geopolitical Disruption",

        # Factory and port disruptions
        "shutdown": "Factory Shutdown",
        "closed": "Closure",
        "closure": "Closure",
        "port closure": "Port Disruption",

        # Transport disruptions
        "delay": "Transport Delay",
        "delayed": "Transport Delay",
        "congestion": "Transport Delay",

        # Cyber disruptions
        "cyberattack": "Cyber Disruption",
        "cyber attack": "Cyber Disruption",
    }

    text = text.lower()
    detected_disruptions = []

    for keyword, category in keywords.items():
        if keyword in text and category not in detected_disruptions:
            detected_disruptions.append(category)

    if detected_disruptions:
        return detected_disruptions

    return ["No disruption detected"]


