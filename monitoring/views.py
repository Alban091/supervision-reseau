from django.contrib.auth.decorators import login_required
from django.db import DatabaseError, connection
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render

from .models import Device
from .personalities import QUESTIONS, answer_question


@login_required
def home(request):
    """Display the devices of the park and their state."""
    devices = Device.objects.prefetch_related("ports")
    return render(request, "index.html", {"devices": devices})


def health(request):
    """Tell Docker whether the application and its database are working."""
    try:
        connection.ensure_connection()
    except DatabaseError:
        return JsonResponse({"status": "error", "database": "unreachable"}, status=503)
    return JsonResponse({"status": "ok"})


@login_required
def devices_table(request):
    """Return only the devices table, reloaded by HTMX every 2 seconds."""
    devices = Device.objects.prefetch_related("ports")
    return render(request, "devices_table.html", {"devices": devices})


@login_required
def device_detail(request, device_id):
    """Return the details of a single device."""
    device = get_object_or_404(Device, pk=device_id)
    return render(request, "device_detail.html", {"device": device, "questions": QUESTIONS})


@login_required
def device_status(request, device_id):
    """Return only the changing part of a device page, reloaded by HTMX every 2 seconds."""
    device = get_object_or_404(Device, pk=device_id)
    return render(request, "device_status.html", {"device": device})


@login_required
def device_answer(request, device_id, question):
    """Return the answer of a device to one of the predefined questions."""
    device = get_object_or_404(Device, pk=device_id)
    if question not in QUESTIONS:
        raise Http404("Unknown question")
    answer = answer_question(device, question)
    return render(
        request,
        "device_answer.html",
        {"device": device, "question": QUESTIONS[question], "answer": answer},
    )
