import random

from django.utils import timezone

from .models import Device, DeviceMessage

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


def write_status_message(
    device: Device, old_status: str, last_seen_at, now
) -> DeviceMessage | None:
    if device.status == Device.Status.OFFLINE:
        event = "offline"
        start = last_seen_at
    elif device.status == Device.Status.ONLINE and old_status == Device.Status.OFFLINE:
        event = "online"
        went_offline = device.status_changes.filter(new_status=Device.Status.OFFLINE).first()
        start = went_offline.changed_at if went_offline else None
    else:
        return None

    duration = format_duration((now - start).total_seconds()) if start else "un moment"
    text = build_status_message(device.personality, event, duration)
    return DeviceMessage.objects.create(device=device, text=text)

QUESTIONS = {
    "status": "Comment ça va ?",
    "last_check": "Quand as-tu été contrôlé pour la dernière fois ?",
    "latency": "Quelle est ta latence ?",
    "outages": "Quelles ont été tes dernières pannes ?",
}


def answer_question(device: Device, question: str) -> str:
    if question == "status":
        return f"Je suis {device.get_status_display().lower()}."

    if question == "last_check":
        if device.last_checked_at is None:
            return "Je n'ai pas encore été contrôlé."
        time = timezone.localtime(device.last_checked_at).strftime("%H:%M:%S")
        return f"Mon dernier contrôle date de {time}."

    if question == "latency":
        if device.last_latency_ms is None:
            return "Je ne réponds pas au ping en ce moment."
        return f"Ma latence est de {device.last_latency_ms:.2f} ms."

    if question == "outages":
        outages = device.status_changes.filter(new_status=Device.Status.OFFLINE)[:3]
        if not outages:
            return "Je n'ai jamais été en panne."
        dates = []
        for outage in outages:
            dates.append(timezone.localtime(outage.changed_at).strftime("%d/%m à %H:%M"))
        return "Mes dernières pannes : " + ", ".join(dates) + "."

    return "Je ne comprends pas la question."
