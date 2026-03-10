import logging
from decimal import Decimal

from celery import shared_task
from django.core.mail import send_mail
from django.conf import settings
from django.utils import timezone

from apps.currencies.services import convert_usd_to_currency
from apps.products.models import PriceRecord

from .models import PriceAlert

logger = logging.getLogger(__name__)


@shared_task(name='apps.alerts.tasks.check_price_alerts')
def check_price_alerts():
    active_alerts = PriceAlert.objects.filter(
        is_active=True
    ).select_related('user', 'product')

    triggered_count = 0

    for alert in active_alerts:
        try:
            today = timezone.now().date()
            latest_price_usd = (
                PriceRecord.objects.filter(
                    shop_product__product=alert.product,
                    recorded_at__date=today,
                )
                .order_by('-recorded_at')
                .values_list('price_usd', flat=True)
                .first()
            )

            if latest_price_usd is None:
                continue

            if alert.currency_code == 'USD':
                current_price = Decimal(str(latest_price_usd))
            else:
                current_price = convert_usd_to_currency(
                    Decimal(str(latest_price_usd)),
                    alert.currency_code,
                )

            if current_price <= alert.target_price:
                send_alert_email(alert, current_price)
                alert.is_active = False
                alert.triggered_at = timezone.now()
                alert.save()
                triggered_count += 1

        except Exception as e:
            logger.error(f'Error checking alert {alert.id}: {e}')

    logger.info(f'check_price_alerts: {triggered_count} alerts triggered')


def send_alert_email(alert: PriceAlert, current_price: Decimal):
    subject = f'Price Alert: {alert.product.name} price dropped!'
    message = (
        f'Hello!\n\n'
        f'The price for "{alert.product.name}" has dropped to '
        f'{current_price} {alert.currency_code}, '
        f'which is at or below your target price of '
        f'{alert.target_price} {alert.currency_code}.\n\n'
        f'Check it out now!\n\n'
        f'This alert has been deactivated. You can create a new one if needed.'
    )

    try:
        send_mail(
            subject=subject,
            message=message,
            from_email=settings.DEFAULT_FROM_EMAIL,
            recipient_list=[alert.user.email],
            fail_silently=False,
        )
        logger.info(f'Alert email sent to {alert.user.email} for product {alert.product.name}')
    except Exception as e:
        logger.error(f'Failed to send alert email to {alert.user.email}: {e}')
