from django.contrib import admin

from .models import InsuranceClaim, Invoice

admin.site.register(Invoice)
admin.site.register(InsuranceClaim)
