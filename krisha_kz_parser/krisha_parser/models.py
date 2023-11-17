from django.db import models


class KrishaAd(models.Model):
    external_id = models.PositiveBigIntegerField(primary_key=True)
    title = models.CharField(max_length=255)
    parsed_data = models.JSONField(blank=True, default=dict)
