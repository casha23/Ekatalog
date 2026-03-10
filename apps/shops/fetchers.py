import logging
from decimal import Decimal, InvalidOperation

import requests

logger = logging.getLogger(__name__)


class DummyJSONFetcher:
    BASE_URL = 'https://dummyjson.com/products'
    SLUG = 'dummyjson'

    def fetch_products(self):
        results = []
        skip = 0
        limit = 100

        while True:
            try:
                response = requests.get(
                    self.BASE_URL,
                    params={'limit': limit, 'skip': skip},
                    timeout=30,
                )
                response.raise_for_status()
                data = response.json()
                products = data.get('products', [])

                if not products:
                    break

                for p in products:
                    try:
                        results.append({
                            'external_id': str(p['id']),
                            'title': p.get('title', ''),
                            'description': p.get('description', ''),
                            'price': Decimal(str(p['price'])),
                        })
                    except (KeyError, InvalidOperation) as e:
                        logger.warning(f"Skipping DummyJSON product {p.get('id')}: {e}")

                total = data.get('total', 0)
                skip += limit
                if skip >= total:
                    break

            except requests.RequestException as e:
                logger.error(f"DummyJSON API error: {e}")
                break

        return results


class FakeStoreFetcher:
    BASE_URL = 'https://fakestoreapi.com/products'
    SLUG = 'fakestoreapi'

    def fetch_products(self):
        try:
            response = requests.get(self.BASE_URL, timeout=30)
            response.raise_for_status()
            data = response.json()

            results = []
            for p in data:
                try:
                    results.append({
                        'external_id': str(p['id']),
                        'title': p.get('title', ''),
                        'description': p.get('description', ''),
                        'price': Decimal(str(p['price'])),
                    })
                except (KeyError, InvalidOperation) as e:
                    logger.warning(f"Skipping FakeStore product {p.get('id')}: {e}")

            return results
        except requests.RequestException as e:
            logger.error(f"FakeStore API error: {e}")
            return []


FETCHER_MAP = {
    'dummyjson': DummyJSONFetcher,
    'fakestoreapi': FakeStoreFetcher,
}
