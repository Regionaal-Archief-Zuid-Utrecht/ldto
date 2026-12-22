# Werkinstructies voor agents in LDTO

Deze instructies gelden voor de hele repository van het RAZU e-depot.
Schrijf toelichtingen, validatiemeldingen en modeldocumentatie in het Nederlands.
Volg in Python de bestaande stijl. Gebruik **thesaurus** en **thesauri**. Spreek van **RDF-bestanden** voor de metadata van een collectie. Onderscheid die van de bestanden die ze beschrijven.

Schrijf README’s voor iedereen die het e-depot en de modellen ontwikkelt en
beheert. Maak aanleverspecificaties zelfstandig leesbaar voor gemeenten en
RAZU-adviseurs, zonder technische voorkennis of verwijzingen naar de README’s.
Houd afspraken per overdracht gescheiden van de algemene modeleisen.

## Begin bij de bron

1. Bekijk `git status --short`. Behoud bestaande wijzigingen en beperk de
   aanpassing tot de opdracht.
2. Lees [README.md](README.md) voor de werkwijze en de relevante delen van
   [ARCHITECTUUR.md](ARCHITECTUUR.md) voor de ontwerpkeuzes. Zoek het profiel
   via het [modeloverzicht](docs/README.md). Volg de bronlinks en `owl:imports`.
3. Bekijk een geldig voorbeeld en de bijbehorende tests. Bepaal voor welke
   collectie, welk aggregatieniveau en welke validatiefase de wijziging geldt.
   Controleer welke andere profielen dezelfde shape importeren.

| Te wijzigen | Bron |
| --- | --- |
| Betekenis van LDTO-termen en relatie met MDTO | [def/ldto.ttl](def/ldto.ttl) |
| Eisen voor alle collecties | [shacl/ldto-core.ttl](shacl/ldto-core.ttl) |
| Gedeelde, selectief geïmporteerde regels | [shacl/common/](shacl/common/) |
| Collectieregels en profielsamenstelling | [shacl/](shacl/), [collections/](shacl/collections/), [integraal/](shacl/integraal/) |
| Zelfstandige thesaurusregels | [shacl/thesauri/](shacl/thesauri/) |
| Voorbeeldgegevens en verwachte uitkomsten | [examples/](examples/) en [tests/](tests/) |

**Bewerk `docs/` en `uml/` nooit met de hand.** Corrigeer een inhoudelijke
fout in de ontologie of SHACL. Klopt de bron maar niet de weergave, corrigeer
dan de generator. Leg dezelfde modelregel niet ook in Python of proza vast.

## Kies de vroegste fase waarin een eis toetsbaar is

| Fase | Profiel | Beschikbare gegevens |
| --- | --- | --- |
| A · Bestand | `<collectie>` | Eén RDF-bestand met lokale blank nodes. Controleer structuur, aantallen, typen en URI-vorm. |
| B · Collectie | `<collectie>-collectie` | De RDF-bestanden van de collectie in samenhang. Controleer interne doelen, hiërarchie en volledigheid. |
| C · Integraal | `<collectie>-integraal` | De collectie in samenhang met de gekoppelde thesauri. Controleer lidmaatschap en eisen aan externe doelen. |

- B importeert A; C importeert B en alleen de benodigde thesaurusmodules.
  `owl:imports` laadt regels, geen gegevens. Imports voegen eisen toe en
  overschrijven ze niet. Verplaats een lokale uitzondering niet naar de kern.
- Gebruik een benoemde `sh:PropertyShape` als een latere fase dezelfde relatie
  aanscherpt. `sh:targetClass` en `sh:target` selecteren focusnodes; bij
  `sh:node` gelden alleen de constraints. Toets het vereiste doeltype of
  aggregatieniveau daarom expliciet.
- Gebruik SHACL Core waar mogelijk. Licht complexe SPARQL-controles toe met
  `sh:description`. Geef de gebruiker een concrete `sh:message`. Een niet
  genoemde eigenschap is niet verboden; gebruik `sh:maxCount 0` voor een verbod.
  `sh:Warning` blokkeert de ingest niet, `sh:Violation` wel.
- Gebruik de validator om bestanden samen te voegen, niet `cat`. Blank nodes
  zijn documentgebonden. Lever beheerde gegevens apart aan met `--thesauri`.
  Laat RDF-bestanden van de collectie nooit zelf lidmaatschap bewijzen via `skos:member` of
  `skos:inScheme`. Een bereikbare URI bewijst geen lidmaatschap.

## Bewaak de grenzen van het model

- Kopieer geen aannames tussen collecties. Vergelijk bijvoorbeeld de
  [kranten](examples/kranten/README.md) en [bouwdossiers](examples/bouwdossiers/README.md):
  dezelfde juridische categorieën hebben verschillende cardinaliteiten.
  Importeer voor het verspreidingsgebied van kranten geen BAG-woonplaatseisen.
- Onderscheid een lokale actor als blank node van een beheerde actor met URI.
  Haal besloten persoonsnamen niet op en neem ze niet op in publieke voorbeelden,
  tests of rapporten. Gebruik fictieve gegevens en markeer die als zodanig.
- Verzin geen URI's voor beheerde begrippen, juridische termijnen, verplichte
  rollen of archivistische relaties. Raadpleeg de [open ontwerpkeuzes](ARCHITECTUUR.md#open-ontwerpkeuzes).
  Vraag bij een ontbrekend inhoudelijk besluit gericht om bevestiging.
  Maak van een voorbeeld of voorlopige conventie geen nieuwe eis.

## Een collectie of thesaurus toevoegen

1. Gebruik [kranten](shacl/collections/kranten/) als voorbeeld van een
   profielketen. Splits lokale regels, interne relaties en koppelingen. Gebruik
   unieke profielbestandsnamen `ldto-<profiel>.ttl`. Geef een nieuwe thesaurus
   een zelfstandig profiel en importeer dit in `shacl/thesauri/ldto-thesauri.ttl`
   en alleen waar nodig in de integrale profielen.
2. Registreer nieuwe import-IRI's in `IMPORT_MAP` in [validate.py](scripts/validate.py).
   Ontbrekende imports en ongedefinieerde shapes zijn fouten; onderdruk ze niet.
3. Registreer gepubliceerde modellen en weergaven in `VARIANTS` en `MODEL_DIRS`
   in [draw.py](scripts/draw.py) en `MODELS` in [document.py](scripts/document.py).
   Controleer bij een nieuwe collectie ook de fasetabel in `overview()`,
   `EXAMPLE_PROFILES` in [test_shacl.py](tests/test_shacl.py) en de hoofdnavigatie.
   Een interne hulpmodule heeft niet automatisch een eigen modelpagina nodig.

## Testen en opleveren

Werk vanuit de projectmap. Activeer de bestaande omgeving met `. .venv/bin/activate`.
Ontbreekt die, volg dan de [installatie-instructies](README.md#installatie).

- Test een gewijzigde regel met een geldig geval en een afwijking die om de
  bedoelde reden faalt. Gebruik `tests/<profiel>/valid/`, `invalid/` of
  `warning/`. Voeg voor fasegrenzen een test toe die laat zien dat de eerdere
  fase slaagt en de bedoelde fase faalt. Verzwak geen tests om ze groen te maken.
- Draai de betreffende pilot na een modelwijziging. Zonder `--thesauri` stopt
  `--stages` na B. Gebruik niet de hele map `examples/kranten` als invoer voor de collectie.

```bash
python scripts/validate.py examples/kranten/pilot/records.ttl kranten --stages --thesauri examples/kranten/pilot/thesauri.ttl
python scripts/validate.py examples/bouwdossiers bouwdossiers --stages --thesauri examples/thesauri
```

Genereer bij wijzigingen aan de modellen of generatoren de betrokken uitvoer
opnieuw. Gebruik bij gedeelde wijzigingen de volledige reeks:

```bash
python scripts/draw.py
python scripts/document.py
python scripts/document.py --check
python -m pytest -q
git diff --check
```

`draw.py -f TXT` maakt alleen PlantUML, geen SVG. Meld het als een renderer
ontbreekt. `document.py --check` controleert Markdown, niet de gerenderde
diagrammen. Behoud de generatormelding en datum/tijd. Controleer ook nieuwe
bestanden met `git status --short`. Rapporteer wat is veranderd, wat is
getest en welke aannames of beperkingen resteren.
