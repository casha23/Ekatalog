import logging
from decimal import Decimal

from celery import shared_task

from apps.shops.fetchers import FETCHER_MAP
from apps.shops.models import Shop

from .models import PriceRecord, ShopProduct

logger = logging.getLogger(__name__)


@shared_task(name='apps.products.tasks.fetch_all_prices')
def fetch_all_prices():
    shops = Shop.objects.filter(is_active=True)

    for shop in shops:
        FetcherClass = FETCHER_MAP.get(shop.slug)
        if not FetcherClass:
            logger.warning(f'No fetcher found for shop: {shop.slug}')
            continue

        try:
            fetcher = FetcherClass()
            products = fetcher.fetch_products()
            logger.info(f'Fetched {len(products)} products from {shop.name}')

            for product_data in products:
                try:
                    shop_product = ShopProduct.objects.get(
                        shop=shop,
                        external_id=product_data['external_id'],
                        is_active=True,
                    )
                    PriceRecord.objects.create(
                        shop_product=shop_product,
                        price_usd=product_data['price'],
                    )
                except ShopProduct.DoesNotExist:
                    logger.debug(
                        f'ShopProduct not found for {shop.slug} id={product_data["external_id"]}'
                    )

        except Exception as e:
            logger.error(f'Error fetching prices from {shop.name}: {e}')

    logger.info('fetch_all_prices task completed')
