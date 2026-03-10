import logging
from decimal import Decimal

from django.utils import timezone

from .models import CurrencyRate

logger = logging.getLogger(__name__)


def get_latest_rate(currency_code: str) -> CurrencyRate | None:
    return CurrencyRate.objects.filter(
        currency_code=currency_code.upper()
    ).order_by('-date').first()


def convert_usd_to_currency(amount_usd: Decimal, target_currency_code: str) -> Decimal:
    target_currency_code = target_currency_code.upper()

    if target_currency_code == 'USD':
        return amount_usd

    usd_rate = get_latest_rate('USD')
    if not usd_rate:
        logger.warning('USD rate not found, returning original USD amount')
        return amount_usd

    if target_currency_code == 'UAH':
        return round(Decimal(str(amount_usd)) * usd_rate.uah_per_unit, 2)

    target_rate = get_latest_rate(target_currency_code)
    if not target_rate:
        logger.warning(f'{target_currency_code} rate not found, returning original USD amount')
        return amount_usd

    amount_uah = Decimal(str(amount_usd)) * usd_rate.uah_per_unit
    amount_target = amount_uah / target_rate.uah_per_unit
    return round(amount_target, 2)


def get_available_currencies():
    return (
        CurrencyRate.objects.values('currency_code', 'currency_name')
        .distinct()
        .order_by('currency_code')
    )
