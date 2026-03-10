import logging

from django.core.management.base import BaseCommand

from apps.products.models import Product, ShopProduct, PriceRecord
from apps.shops.fetchers import FETCHER_MAP
from apps.shops.models import Shop

logger = logging.getLogger(__name__)

SHOPS_DATA = [
    {
        'name': 'DummyJSON',
        'slug': 'dummyjson',
        'api_url': 'https://dummyjson.com/products',
    },
    {
        'name': 'Fake Store API',
        'slug': 'fakestoreapi',
        'api_url': 'https://fakestoreapi.com/products',
    },
]


class Command(BaseCommand):
    help = 'Populate shops and fetch initial product data'

    def handle(self, *args, **options):
        self.stdout.write('Creating shops...')
        for shop_data in SHOPS_DATA:
            shop, created = Shop.objects.get_or_create(
                slug=shop_data['slug'],
                defaults={
                    'name': shop_data['name'],
                    'api_url': shop_data['api_url'],
                    'is_active': True,
                },
            )
            if created:
                self.stdout.write(f'  Created shop: {shop.name}')
            else:
                self.stdout.write(f'  Shop already exists: {shop.name}')

        self.stdout.write('Fetching products from external APIs...')
        for slug, FetcherClass in FETCHER_MAP.items():
            try:
                shop = Shop.objects.get(slug=slug)
            except Shop.DoesNotExist:
                self.stdout.write(self.style.ERROR(f'Shop {slug} not found, skipping'))
                continue

            fetcher = FetcherClass()
            products = fetcher.fetch_products()
            self.stdout.write(f'  Fetched {len(products)} products from {shop.name}')

            for product_data in products:
                # Try to find existing product by title (case-insensitive)
                product = Product.objects.filter(
                    name__iexact=product_data['title']
                ).first()

                if not product:
                    product = Product.objects.create(
                        name=product_data['title'],
                        description=product_data['description'],
                    )

                shop_product, created = ShopProduct.objects.get_or_create(
                    product=product,
                    shop=shop,
                    defaults={
                        'external_id': product_data['external_id'],
                        'is_active': True,
                    },
                )

                # Record initial price
                PriceRecord.objects.create(
                    shop_product=shop_product,
                    price_usd=product_data['price'],
                )

        self.stdout.write(self.style.SUCCESS('Done! Shops and products populated successfully.'))
