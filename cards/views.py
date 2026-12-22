'''
Widoki katalogu Pokémon TCG.

card_list udostępnia kolejne strony katalogu.
card_detail pokazuje dane konkretnego wydania i jego ceny.
'''

from django.core.paginator import Paginator
from django.db.models import IntegerField
from django.db.models.functions import Cast
from django.shortcuts import get_object_or_404, render

from .models import Card
from .services.price_history import card_prices
from .services.price_updates import schedule_price_update


def card_list(request):
    '''
    Wyświetla po 50 kart, zaczynając od najstarszych zestawów.

    Parametr page wybiera stronę. ID rozstrzyga kolejność kart o takim
    samym numerze, dzięki czemu podział na strony jest stabilny.
    '''
    cards = Card.objects.select_related("set").order_by(
        "set__release_date", "set_id", Cast("number", IntegerField()), "number", "id"
    )
    paginator = Paginator(cards, 50)
    page = paginator.get_page(request.GET.get("page"))
    if paginator.count:
        schedule_price_update()
    return render(request, "cards/list.html", {
        "page": page,
        "page_numbers": list(paginator.get_elided_page_range(
            page.number, on_each_side=2, on_ends=1
        )),
        "set_count": Card.objects.values("set_id").distinct().count(),
    })


def card_detail(request, card_id):
    '''
    Wyświetla wydanie wskazane przez ID Pokémon TCG lub zwraca błąd 404.

    Pokazuje ostatnie znane ceny oraz historię trendu Cardmarket, jeśli
    dla danego produktu i wykończenia istnieją datowane notowania.
    '''
    card = get_object_or_404(Card.objects.select_related("set__series"), pk=card_id)
    schedule_price_update()
    prices, charts = card_prices(card)
    return render(request, "cards/detail.html", {
        "card": card, "prices": prices, "charts": charts,
    })
