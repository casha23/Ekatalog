from datetime import timedelta
from decimal import Decimal

from django.db.models import Avg, Max, Min
from django.utils import timezone

from apps.currencies.services import convert_usd_to_currency

from .models import PriceRecord


def get_today_price_range(product, currency_code='USD'):
    today = timezone.now().date()
    agg = PriceRecord.objects.filter(
        shop_product__product=product,
        recorded_at__date=today,
    ).aggregate(
        min_price=Min('price_usd'),
        max_price=Max('price_usd'),
    )

    min_price = agg['min_price']
    max_price = agg['max_price']

    if min_price is None:
        return None, None

    if currency_code != 'USD':
        min_price = convert_usd_to_currency(min_price, currency_code)
        max_price = convert_usd_to_currency(max_price, currency_code)

    return min_price, max_price


def get_price_trend(product):
    today = timezone.now().date()
    thirty_days_ago = today - timedelta(days=30)

    today_avg = PriceRecord.objects.filter(
        shop_product__product=product,
        recorded_at__date=today,
    ).aggregate(avg=Avg('price_usd'))['avg']

    if today_avg is None:
        return 'unknown'

    past_avg = PriceRecord.objects.filter(
        shop_product__product=product,
        recorded_at__date__gte=thirty_days_ago,
        recorded_at__date__lt=today,
    ).aggregate(avg=Avg('price_usd'))['avg']

    if past_avg is None:
        return 'unknown'

    threshold = Decimal('0.01')  # 1% tolerance

    if today_avg > past_avg * (1 + threshold):
        return 'up'
    elif today_avg < past_avg * (1 - threshold):
        return 'down'
    else:
        return 'stable'


def get_current_shop_prices(product, currency_code='USD'):
    today = timezone.now().date()

    # Get the latest price for each shop for today
    from django.db.models import OuterRef, Subquery

    latest_records = PriceRecord.objects.filter(
        shop_product=OuterRef('pk'),
        recorded_at__date=today,
    ).order_by('-recorded_at')

    shop_products = product.shop_products.filter(
        is_active=True
    ).annotate(
        latest_price=Subquery(latest_records.values('price_usd')[:1])
    ).select_related('shop')

    results = []
    for sp in shop_products:
        if sp.latest_price is not None:
            price = sp.latest_price
            if currency_code != 'USD':
                price = convert_usd_to_currency(price, currency_code)
            results.append({
                'shop_name': sp.shop.name,
                'shop_slug': sp.shop.slug,
                'price': price,
                'currency': currency_code,
            })

    return results


def get_price_history(product, currency_code='USD'):
    from django.db.models.functions import TruncDate

    shop_products = product.shop_products.filter(is_active=True).select_related('shop')

    shops_history = []
    all_daily_avgs = {}

    for sp in shop_products:
        records = (
            PriceRecord.objects.filter(shop_product=sp)
            .annotate(date=TruncDate('recorded_at'))
            .values('date')
            .annotate(avg_price=Avg('price_usd'))
            .order_by('date')
        )

        data_points = []
        for r in records:
            price = r['avg_price']
            if currency_code != 'USD':
                price = convert_usd_to_currency(price, currency_code)
            data_points.append({
                'date': r['date'].isoformat(),
                'price': round(float(price), 2),
            })

            date_key = r['date'].isoformat()
            if date_key not in all_daily_avgs:
                all_daily_avgs[date_key] = []
            all_daily_avgs[date_key].append(float(r['avg_price']))

        if data_points:
            shops_history.append({
                'shop_name': sp.shop.name,
                'shop_slug': sp.shop.slug,
                'data': data_points,
            })

    # Calculate overall average per day
    average_history = []
    for date_str, prices in sorted(all_daily_avgs.items()):
        avg = sum(prices) / len(prices)
        if currency_code != 'USD':
            avg = float(convert_usd_to_currency(Decimal(str(avg)), currency_code))
        average_history.append({
            'date': date_str,
            'price': round(avg, 2),
        })

    return {
        'shops': shops_history,
        'average': average_history,
        'currency': currency_code,
    }
