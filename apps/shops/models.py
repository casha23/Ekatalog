from django.db import models


class Shop(models.Model):
    DUMMYJSON = 'dummyjson'
    FAKESTOREAPI = 'fakestoreapi'

    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    api_url = models.URLField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Shop'
        verbose_name_plural = 'Shops'

    def __str__(self):
        return self.name
