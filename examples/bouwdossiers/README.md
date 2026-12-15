# Adressen bij bouwdossiers

## Waarom

1. We willen dat bezoekers kunnen zoeken naar alles wat bij een specifiek adres hoort; dan heeft elk adres een eigen, stabiele URI nodig.
2. Veel (oudere) adressen staan niet in de BAG, dus we kunnen niet op BAG-URIs bouwen. En ook als alles erin zou staan: bij het indexeren voor Elasticsearch willen we alles lokaal beschikbaar hebben (geen externe lookups).
3. De adresthesaurus en de locatiethesaurus zijn afzonderlijke SKOS-begrippenlijsten. Zo kunnen we adressen hergebruiken zonder dat een adres ook als verspreidingsgebied van een krant geldt.

## Wat staat waar?

- **[Bouwdossier](example.ttl):** `ldto:dekkingInRuimte` bevat per locatie een blank node van type `ldto:Locatie` en `bag:Verblijfsobject`. De geometrie hoort bij het verblijfsobject. `schema:address` verwijst naar precies één adres-URI, niet naar een inline adres.
- **[Adresthesaurus](../thesauri/adressen.ttl):** ieder adres is een `schema:PostalAddress`, `ldto:Locatie` en `skos:Concept`. Het heeft een `schema:name` en `skos:prefLabel`. `bag:ligtAan` wijst naar een openbare ruimte als blank node. Het adres en de openbare ruimte verwijzen elk met `bag:ligtIn` naar een plaats.
- **[Locatiethesaurus](../thesauri/locaties.ttl):** hier staan de plaatsbeschrijvingen. Een verwijzing naar een plaats vereist niet per se een BAG-woonplaats.

De URI `https://data.razu.nl/id/adres/adressenlijst` van het `skos:ConceptScheme` is voorlopig. De voorbeeldgegevens zijn geen geverifieerde BAG-export.

## Keuzes

1. Eigen URI-ruimte: `https://data.razu.nl/id/adres/`.
2. Twee patronen, beide zonder een lookup in code te hoeven te construeren:
   - actueel BAG-adres: `/id/adres/{16-cijferige nummeraanduiding}` (BAG-identificaties zijn permanent);
   - historisch adres: `/id/adres/hist-{hash}` (normalisatie en hash: zie hieronder).
3. Een adres zonder BAG is en blijft historisch. Krijgt een dergelijke aanduiding later alsnog een BAG-nummeraanduiding, dan is dat een ander adres (vergelijkbare aanduiding): we promoveren nooit, want dan breken we links en forceren we een "zelfde adres"-relatie die we niet kunnen onderbouwen.
4. Een BAG-adres is tevens een `bag:Nummeraanduiding`. De `bag:identificatie` komt terug in de adres-URI en in `skos:exactMatch` naar de BAG. Een openbare ruimte met BAG-identificatie gebruikt `owl:sameAs`.
5. Een historisch adres heeft geen BAG-nummeraanduiding. Een ontbrekende toelichting in `skos:note` levert een waarschuwing op.

## Normalisatieregel en hash

Van elke bronrecord construeren we een normalisatiesleutel:

1. Velden, in vaste volgorde, gescheiden met `|`: `woonplaats|straatnaam|huisnummer|huisletter|huisnummertoevoeging`.
2. Elke waarde: trimmen, lowercase, diakritieten naar ASCII (é→e, ï→i); ontbrekende velden blijven leeg (dus `cothen|caspargauw|8||`).
3. Huisnummer als integer zonder voorloopnullen indien bekend, anders leeg. Huisletter in de sleutel in kleine letters.
4. Neem van de MD5-hash van de UTF-8-sleutel de eerste 12 hexadecimale tekens in kleine letters: `/id/adres/hist-{12 hex}`. Controleer bij het aanmaken op botsingen.

Deze regel is definitief en deel van het ontwerp: zonder exact deze stappen is de URI niet te reproduceren. Bij twijfel over een veld (bijv. woonplaatsnaam met spatie) geldt: eerst de BAG-schrijfwijze, anders de bron, maar altijd via dezelfde normalisatie.

Voorbeelden: `cothen|caspargauw|8||` levert `hist-8e36341c15a4` op;
`langbroek|rhodensteijnselaan|||` levert `hist-66800220bb44` op. SHACL toetst
de vorm van de URI, niet de normalisatie van de oorspronkelijke bronvelden.

```python
import hashlib
import unicodedata


def adres_uri(woonplaats, straat, huisnummer, huisletter="", toevoeging=""):
    norm = lambda s: unicodedata.normalize("NFKD", s.strip().lower()) \
                       .encode("ascii", "ignore").decode()
    sleutel = "|".join([
        norm(woonplaats), norm(straat),
        str(int(huisnummer)) if huisnummer not in (None, "") else "",
        norm(huisletter), norm(toevoeging)
    ])
    return f"https://data.razu.nl/id/adres/hist-{hashlib.md5(sleutel.encode()).hexdigest()[:12]}"
```

## Validatie

Voer vanuit de projectmap de losse controles uit:

```bash
python scripts/validate.py examples/bouwdossiers bouwdossiers
python scripts/validate.py examples/thesauri/adressen.ttl thesauri-adres
python scripts/validate.py examples/thesauri/locaties.ttl thesauri-locatie
python scripts/validate.py examples/bouwdossiers bouwdossiers-integraal --thesauri examples/thesauri
```

Het profiel `bouwdossiers-integraal` verwacht het dossier en beide lijsten
in één datagraaf. De test `pytest -q tests/test_shacl.py -k bouwdossier_integraal`
voegt deze voorbeelden per dossier samen en controleert ook wat er gebeurt
als een lijst ontbreekt.

Zie de [adresshapes](../../shacl/thesauri/ldto-thesauri-adres.ttl), het
[adresdiagram](../../docs/thesauri/adressen/model.svg) en het
[integrale bouwdossierdiagram](../../docs/bouwdossiers/integraal.svg).