import random
from .models import Device

Personality = Device.Personality

PHRASES = {
    Personality.SERIOUS: {
        "offline": [
            "Je ne réponds plus depuis {duration}. Une intervention est nécessaire.",
            "Aucune réponse au ping depuis {duration}. Merci de vérifier mon alimentation et mon câble réseau.",
        ],
        "online": [
            "Connexion rétablie après {duration} d'interruption. Ça fait long tout ça dis-donc.",
            "Service rétabli. L'interruption a duré {duration}.",
        ],
    },
    Personality.RELAXED: {
        "offline": [
            "Oups, plus de réseau depuis {duration}. Quelqu'un peut jeter un œil ?",
            "Petite sieste imprévue depuis {duration}, je reviens vite... enfin j'espère.",
        ],
        "online": [
            "Me revoilà ! {duration} de pause, ça fait du bien.",
            "Tranquille, je suis de retour après {duration}. On reprend où on en était ?",
        ],
    },
    Personality.GRUMPY: {
        "offline": [
            "Je ne réponds plus depuis {duration}. Comme d'habitude, personne ne vient voir. Mais bon, j'ai l'habitude hein.",
            "Coupé depuis {duration}. Merci pour l'attention, vraiment.",
        ],
        "online": [
            "Bon, je suis revenu après {duration}. Et c'est pas grâce à vous.",
            "{duration} de panne et pas un message. Je suis de retour, si ça intéresse quelqu'un.",
        ],
    },
    Personality.DRAMATIC: {
        "offline": [
            "C'est la fin... {duration} sans réseau, je ne reverrai donc jamais la lumière. Vous m'avez abandonné !",
            "Depuis {duration}, le silence. Personne ne m'entend. Est-ce donc ainsi que tout se termine ?",
        ],
        "online": [
            "Je suis vivant ! Après {duration} dans les ténèbres, je revois enfin le réseau !",
            "Je reviens de si loin... {duration} hors du monde. Plus jamais ça, je vous en supplie !",
        ],
    },
}


def format_duration(seconds: float) -> str:
    seconds = int(seconds)
    if seconds < 60:
        return f"{seconds} seconde{'s' if seconds > 1 else ''}"
    minutes = seconds // 60
    if minutes < 60:
        return f"{minutes} minute{'s' if minutes > 1 else ''}"
    hours = minutes // 60
    return f"{hours} heure{'s' if hours > 1 else ''}"


def build_status_message(personality: str, event: str, duration: str) -> str:
    sentence = random.choice(PHRASES[personality][event])
    return sentence.format(duration=duration)
