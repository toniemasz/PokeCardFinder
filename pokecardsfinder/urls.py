'''Adresy katalogu kart, szczegółów wydania i panelu administracyjnego.'''

from django.contrib import admin
from django.urls import path

from cards import views

urlpatterns = [
    path("", views.card_list, name="card_list"),
    path("karty/<str:card_id>/", views.card_detail, name="card_detail"),
    path("admin/", admin.site.urls),
]
