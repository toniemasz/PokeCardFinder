from django.db import models


class Series(models.Model):
    name = models.CharField(max_length=100, unique=True)


class CardSet(models.Model):
    id = models.CharField(max_length=50, primary_key=True)
    series = models.ForeignKey(Series, on_delete=models.PROTECT, related_name="sets")
    name = models.CharField(max_length=150)
    release_date = models.DateField()
    printed_total = models.PositiveIntegerField(null=True)
    total = models.PositiveIntegerField()
    ptcgo_code = models.CharField(max_length=20, null=True)
    logo = models.URLField()
    symbol = models.URLField()


class PokemonSpecies(models.Model):
    id = models.PositiveIntegerField(primary_key=True)
    identifier = models.CharField(max_length=100, unique=True)
    name = models.CharField(max_length=100)
    genus = models.CharField(max_length=150, null=True)
    generation = models.PositiveSmallIntegerField()
    color = models.CharField(max_length=50, null=True)
    habitat = models.CharField(max_length=100, null=True)
    is_legendary = models.BooleanField()
    is_mythical = models.BooleanField()


class SpeciesDescription(models.Model):
    species = models.ForeignKey(
        PokemonSpecies, on_delete=models.CASCADE, related_name="descriptions"
    )
    description = models.TextField()
    version_ids = models.JSONField()


class Card(models.Model):
    id = models.CharField(max_length=50, primary_key=True)
    tcgdex_id = models.CharField(max_length=100, unique=True, null=True)
    set = models.ForeignKey(CardSet, on_delete=models.PROTECT, related_name="cards")
    name = models.CharField(max_length=200)
    number = models.CharField(max_length=30)
    category = models.CharField(max_length=30)
    types = models.JSONField(null=True)
    subtypes = models.JSONField(null=True)
    rarity = models.CharField(max_length=100, null=True)
    artist = models.CharField(max_length=255, null=True)
    flavor_text = models.TextField(null=True)
    image_small = models.URLField()
    image_large = models.URLField()
    species = models.ManyToManyField(
        PokemonSpecies, through="CardSpecies", related_name="cards"
    )


class CardSpecies(models.Model):
    card = models.ForeignKey(Card, on_delete=models.CASCADE)
    species = models.ForeignKey(PokemonSpecies, on_delete=models.CASCADE)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["card", "species"], name="unique_card_species")
        ]


class CardVariant(models.Model):
    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="variants")
    tcgdex_variant_id = models.CharField(max_length=255, null=True)
    type = models.CharField(max_length=50, null=True)
    subtype = models.CharField(max_length=100, null=True)
    size = models.CharField(max_length=50, null=True)
    foil = models.CharField(max_length=100, null=True)
    stamp = models.JSONField(null=True)
    third_party = models.JSONField(null=True)


class CardPrice(models.Model):
    card = models.ForeignKey(Card, on_delete=models.CASCADE, related_name="prices")
    variant = models.ForeignKey(
        CardVariant, on_delete=models.CASCADE, related_name="prices", null=True
    )
    platform = models.CharField(max_length=30)
    currency = models.CharField(max_length=3)
    price_type = models.CharField(max_length=50)
    finish = models.CharField(max_length=50, null=True)
    amount = models.DecimalField(max_digits=14, decimal_places=4)
    product_id = models.PositiveBigIntegerField(null=True)
    updated_at = models.DateTimeField(null=True)
