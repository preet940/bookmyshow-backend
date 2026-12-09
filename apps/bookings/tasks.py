from celery import shared_task
from django.core.mail import send_mail

from .models import Booking


@shared_task
def send_booking_confirmation(booking_id):
    booking = Booking.objects.select_related("user", "show__movie").get(id=booking_id)
    send_mail(
        subject=f"Booking #{booking.id} confirmed",
        message=(
            f"Hi, your booking for {booking.show.movie.title} "
            f"is confirmed. Total: {booking.total_amount}."
        ),
        from_email="noreply@bms.local",
        recipient_list=[booking.user.email],
    )