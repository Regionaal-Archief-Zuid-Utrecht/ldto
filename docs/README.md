# Informatiemodellen RAZU

> Automatisch gegenereerd door scripts/document.py op 2026-12-22 14:43:42 UTC. Wijzig de bron, niet dit bestand.

Deze modeldocumentatie is bedoeld voor iedereen die meewerkt aan de ontwikkeling en het beheer van het RAZU e-depot en de informatiemodellen.

De **LDTO-kern** bevat de gedeelde eisen. Een **collectiemodel** vult die aan. Een **thesaurus** beschrijft de begrippen waarnaar de RDF-bestanden van de collectie via URI’s verwijzen.

Nieuw bij LDTO? Lees [van MDTO naar LDTO](../def/README.md) of volg [één krantentitel van RDF-bestand naar thesaurus](core/README.md#aggregatieniveau).

## Collectiemodellen en kern

| Collectie | Overzicht | Voorbeeld |
| --- | --- | --- |
| [Kranten](kranten/README.md) | [SVG](kranten/model.svg) | [Voorbeeld](../examples/kranten/README.md) |
| [Bouwdossiers](bouwdossiers/README.md) | [SVG](bouwdossiers/model.svg) | [Voorbeeld](../examples/bouwdossiers/README.md) |

**Voor het gesprek met een gemeente:** [Aanleverspecificatie bouwdossiers (concept)](bouwdossiers/aanleverspecificatie.md)

De kern is ook zelfstandig te gebruiken:

| Model | Diagram | Voorbeeld |
| --- | --- | --- |
| [LDTO-kern](core/README.md) | [SVG](core/model.svg) | [Voorbeeld](../examples/kranten/pilot/records.ttl) |

## Welk diagram kies je?

**Vier diagrammen, drie validatiefasen.** De twee modeldiagrammen gebruiken hetzelfde integrale profiel. Alleen het detailniveau verschilt. De twee profieldiagrammen tonen wat je al kunt toetsen zonder thesauri.

| Diagram | Fasen | Wat zie je? | Kranten | Bouwdossiers |
| --- | --- | --- | --- | --- |
| `model.svg` | A + B + C | De collectie met verwijzingen naar thesauri. Begin hier voor het overzicht. | [SVG](kranten/model.svg) | [SVG](bouwdossiers/model.svg) |
| `model-uitgeklapt.svg` | A + B + C | Ook de eigenschappen en relaties van de relevante thesaurusbegrippen. | [SVG](kranten/model-uitgeklapt.svg) | [SVG](bouwdossiers/model-uitgeklapt.svg) |
| `profiel-bestand.svg` | A | De structuur van één RDF-bestand, inclusief lokale blank nodes. | [SVG](kranten/profiel-bestand.svg) | [SVG](bouwdossiers/profiel-bestand.svg) |
| `profiel-collectie.svg` | A + B | De RDF-bestanden van de collectie in samenhang, inclusief de archivistische hiërarchie. | [SVG](kranten/profiel-collectie.svg) | [SVG](bouwdossiers/profiel-collectie.svg) |

Open de compacte SVG rechtstreeks om via `«referentie»` door te klikken naar een beschikbaar thesaurusdiagram. Raadpleeg de tabellen voor regels die niet in het diagram passen, zoals SPARQL-controles.


## Thesauri

Het overzicht combineert alle thesauri. De pagina’s eronder tonen elk een deel van datzelfde model. Een BAG-woonplaats is een bijzondere plaats binnen de locatiethesaurus, geen afzonderlijke thesaurus.

| Model | Diagram | Voorbeeld |
| --- | --- | --- |
| [Thesauri](thesauri/README.md) | [SVG](thesauri/model.svg) | [Voorbeeld](../examples/thesauri) |
| [Thesauri: gedeelde SKOS-regels](thesauri/begrippen/README.md) | [SVG](thesauri/begrippen/model.svg) | [Voorbeeld](../examples/thesauri/locaties.ttl) |
| [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](thesauri/locaties/README.md) | [SVG](thesauri/locaties/model.svg) | [Voorbeeld](../examples/thesauri/locaties.ttl) |
| [Adresthesaurus](thesauri/adressen/README.md) | [SVG](thesauri/adressen/model.svg) | [Voorbeeld](../examples/thesauri/adressen.ttl) |
| [Publicatiethesaurus](thesauri/publicaties/README.md) | [SVG](thesauri/publicaties/model.svg) | [Voorbeeld](../tests/thesauri/valid/newspaper.ttl) |
| [Actorthesaurus](thesauri/actoren/README.md) | [SVG](thesauri/actoren/model.svg) | [Voorbeeld](../examples/kranten/pilot/thesauri.ttl) |
| [Thesaurus Betrokkenheid](thesauri/betrokkenheid/README.md) | [SVG](thesauri/betrokkenheid/model.svg) | [Voorbeeld](../examples/thesauri/betrokkenheid.ttl) |

## Valideren in drie stappen

Het **model** beschrijft wat uiteindelijk moet kloppen. Het **profiel** bepaalt welke eisen je al kunt toetsen met de beschikbare gegevens. De namen hieronder zijn de argumenten voor [validate.py](../scripts/validate.py).

| Stap | Invoer en controle | Kranten | Bouwdossiers |
| --- | --- | --- | --- |
| A · Bestand | Elk RDF-bestand van de collectie afzonderlijk: kloppen de structuur, waarden en URI’s? | [`kranten`](../shacl/ldto-kranten.ttl) | [`bouwdossiers`](../shacl/ldto-bouwdossiers.ttl) |
| B · Collectie | De RDF-bestanden van de collectie in samenhang: kloppen de onderlinge relaties en de hiërarchie? | [`kranten-collectie`](../shacl/ldto-kranten-collectie.ttl) | [`bouwdossiers-collectie`](../shacl/ldto-bouwdossiers-collectie.ttl) |
| C · Integraal | De collectie in samenhang met de gekoppelde thesauri: verwijzen de URI’s naar de juiste begrippen? | [`kranten-integraal`](../shacl/integraal/ldto-kranten-integraal.ttl) | [`bouwdossiers-integraal`](../shacl/integraal/ldto-bouwdossiers-integraal.ttl) |

Voor de [krantenpilot](../examples/kranten/README.md) voer je A, B en C vanuit de projectmap in één keer uit:

```bash
python scripts/validate.py examples/kranten/pilot/records.ttl kranten --stages \
  --thesauri examples/kranten/pilot/thesauri.ttl
```

De pilot bundelt de metadata in één RDF-bestand. Geef bij een levering de map met de afzonderlijke RDF-bestanden van de collectie op. Zonder `--thesauri` stopt `--stages` na B. De thesauri blijven aparte invoer; `owl:imports` laadt alleen regels, geen gegevens.

Bij kranten volstaat een plaats of regio in de locatiethesaurus. De extra BAG-eisen voor woonplaatsen gelden bij zelfstandige validatie met `thesauri-locatie` en bij `bouwdossiers-integraal`. Gebruik `thesauri` voor de volledige, zelfstandige controle.

## Waar staat wat?

| Map | Functie | Bewerken? |
| --- | --- | --- |
| [def/](../def/README.md) | `ldto.ttl` definieert de klassen en eigenschappen. | Ja, de ontologie. |
| [shacl/](../shacl) | Profielen kiezen de regels uit de kern, `common/`, `collections/` en `thesauri/`. De C-profielen staan in `integraal/`. | Ja, hier staan de eisen. |
| [examples/](../examples) | RDF-voorbeelden en werkwijze per collectie. | Ja. |
| [scripts/](../scripts) en [tests/](../tests) | Validatie, generatie en controles. | Ja. |
| [uml/](../uml) | PlantUML-bronnen voor de diagrammen. | Nee, gegenereerd. |
| [docs/](README.md) | De handleiding die je nu leest en de SVG-diagrammen. | Nee, gegenereerd. |

## Onderhoud

Wijzig de bronregels en toelichtingen in SHACL. Werk de diagrammen bij met `python scripts/draw.py`, daarna de pagina’s met `python scripts/document.py`. Controleer het resultaat met `python -m pytest -q`. Zie ook de [handleiding](../README.md) en [architectuur](../ARCHITECTUUR.md).
