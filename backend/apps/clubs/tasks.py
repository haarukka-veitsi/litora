from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone


@shared_task(queue='emails')
def send_invitation_email(invitation_id: str):
    from .models import Invitation
    try:
        invitation = Invitation.objects.select_related('club', 'invited_by').get(id=invitation_id)
    except Invitation.DoesNotExist:
        return

    accept_url = f"{settings.FRONTEND_URL if hasattr(settings, 'FRONTEND_URL') else 'http://localhost:5173'}/invitations/{invitation.id}/accept"

    send_mail(
        subject=f'You\'ve been invited to join {invitation.club.name} on Litora',
        message=f'''
Hi there,

{invitation.invited_by.username} has invited you to join the book club "{invitation.club.name}" on Litora.

Accept your invitation here:
{accept_url}

This invitation expires on {invitation.expires_at.strftime("%B %d, %Y")}.

Happy reading,
The Litora Team
        ''',
        from_email=settings.DEFAULT_FROM_EMAIL,
        recipient_list=[invitation.email],
        fail_silently=False,
    )


@shared_task(queue='emails')
def expire_old_invitations():
    from .models import Invitation
    expired_count = Invitation.objects.filter(
        status=Invitation.STATUS_PENDING,
        expires_at__lt=timezone.now()
    ).update(status=Invitation.STATUS_EXPIRED)
    return f'Expired {expired_count} invitations'
