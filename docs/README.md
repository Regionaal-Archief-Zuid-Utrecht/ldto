# Informatiemodellen RAZU

> Automatisch gegenereerd door scripts/document.py op 2026-12-15 14:51:14 UTC. Wijzig de bron, niet dit bestand.

Begin bij de collectie die je wilt beschrijven. De **LDTO-kern** bevat de gedeelde eisen. Een **collectiemodel** vult die aan. Een **thesaurus** beschrijft de begrippen waarnaar de records via URI’s verwijzen.

Nieuw bij LDTO? Lees [van MDTO naar LDTO](../def/README.md) of volg [één krantentitel van record naar thesaurus](core/README.md#aggregatieniveau).

## Collectiemodellen en kern

| Collectie | Overzicht | Voorbeeld |
| --- | --- | --- |
| [Kranten](kranten/README.md) | [SVG](kranten/model.svg) | [Voorbeeld](../examples/kranten/README.md) |
| [Bouwdossiers](bouwdossiers/README.md) | [SVG](bouwdossiers/model.svg) | [Voorbeeld](../examples/bouwdossiers/README.md) |

De kern is ook zelfstandig te gebruiken:

| Model | Diagram | Voorbeeld |
| --- | --- | --- |
| [LDTO-kern](core/README.md) | [SVG](core/model.svg) | [Voorbeeld](../examples/kranten/pilot/records.ttl) |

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
| A · Bestand | Elk record apart: structuur, waarden en vorm van URI’s. | [`newspapers`](../shacl/ldto-newspapers.ttl) | [`bouwdossiers`](../shacl/ldto-bouwdossiers.ttl) |
| B · Collectie | Records samen: kloppen hiërarchie en bestandsrelaties? Bij kranten ook paginavolledigheid. | [`newspapers-collectie`](../shacl/ldto-newspapers-collectie.ttl) | [`bouwdossiers-collectie`](../shacl/ldto-bouwdossiers-collectie.ttl) |
| C · Integraal | Records met de benodigde thesauri: bestaan de doelen in de juiste thesaurus? | [`newspapers-integraal`](../shacl/integraal/ldto-newspapers-integraal.ttl) | [`bouwdossiers-integraal`](../shacl/integraal/ldto-bouwdossiers-integraal.ttl) |

Voor de [krantenpilot](../examples/kranten/README.md) voer je A, B en C vanuit de projectmap in één keer uit:

```bash
python scripts/validate.py examples/kranten/pilot/records.ttl newspapers --stages \
  --thesauri examples/kranten/pilot/thesauri.ttl
```

Vervang bij een levering `records.ttl` door een map met alleen records. Zonder `--thesauri` stopt `--stages` na B. De thesauri blijven aparte invoer; `owl:imports` laadt alleen regels, geen gegevens.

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

## Waarom meerdere diagrammen?

De diagrammen zijn geen opeenvolgende versies. Open per map `README.md` voor de uitleg en `model.svg` voor het overzicht. Bij collecties toont `bestand.svg` alleen A, `collectie.svg` A en B (indien beschikbaar) en `integraal.svg` het model met de thesauri. Voor kranten:

- [Compact model](kranten/model.svg)
- [A · Bestand](kranten/bestand.svg)
- [B · Collectie](kranten/collectie.svg)
- [C · Integraal](kranten/integraal.svg)

## Onderhoud

Wijzig de bronregels en toelichtingen in SHACL. Werk de diagrammen bij met `python scripts/draw.py`, daarna de pagina’s met `python scripts/document.py`. Controleer het resultaat met `python -m pytest -q`. Zie ook de [handleiding](../README.md) en [architectuur](../ARCHITECTUUR.md).
