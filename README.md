# LDTO · Informatiemodellen voor het RAZU e-depot

[Documentatie](#documentatie) · [Architectuur](ARCHITECTUUR.md) · [Van MDTO naar LDTO](def/README.md) · [Installatie](#installatie) · [Modelbeheer](#modelbeheer) · [RDF valideren](#rdf-valideren)

Hoe leg je vast dat een krantenaflevering bij een bepaalde krantentitel hoort?
Hoe beschrijf je een bedrijf dat bij een bouwdossier betrokken is? Hoe verwijs
je naar het adres waarop een bouwdossier betrekking heeft?

Hoe we dit soort informatie vastleggen, beschrijven we in **informatiemodellen**.
Voor iedere informatiesoort (noemen we hier ook wel 'collectie'), zoals kranten of bouwdossiers, ontwikkelen we een
passend informatiemodel. Ook voor de thesauri hebben we eigen modellen. Voor het vastleggen van metadata gebruiken we [RDF](https://www.w3.org/RDF/).
De informatiemodellen zijn gebaseerd op LDTO, dat op zijn beurt is afgeleid
van MDTO, de metadatastandaard
van het Nationaal Archief. De modellen delen een gemeenschappelijke basis en
maken waar mogelijk gebruik van dezelfde thesauri. Ook de informatiemodellen zelf leggen we vast in RDF. Hiervoor gebruiken we
[SHACL](https://www.w3.org/TR/shacl/) (Shapes Constraint Language). Met SHACL
beschrijven we de structuur van de metadata en de eisen waaraan ze moeten voldoen.

**Dezelfde specificatie in SHACL vormt de basis voor zowel de validatie als de
documentatie van de informatiemodellen.**

## Documentatie

De README’s in deze repository zijn bedoeld voor iedereen die meewerkt aan
de ontwikkeling en het beheer van het RAZU e-depot en de onderliggende
informatiemodellen.

Omdat SHACL-bestanden voor mensen niet altijd gemakkelijk leesbaar zijn,
genereren we daaruit automatisch tekstuele beschrijvingen (Markdown) en
klassendiagrammen (SVG). We beheren de informatiemodellen en de bijbehorende
documentatie bij de bron: in de SHACL-bestanden en de [LDTO-ontologie](def/README.md).
Zo voorkomen we dat de documentatie en de formele specificatie van elkaar afwijken.

- [Architectuur](ARCHITECTUUR.md) — lees wat de modellen delen, waarin ze verschillen en hoe we de validatie per collectie opbouwen.
- [Modeldocumentatie](docs/README.md) — bekijk de eisen, klassendiagrammen en voorbeelden per informatiesoort.
- [Formele specificaties](shacl/) — raadpleeg de SHACL-bestanden voor de LDTO-kern, collecties en thesauri.

### In gesprek met een gemeente

Een RAZU-adviseur kan de [aanleverspecificatie voor bouwdossiers (concept)](docs/bouwdossiers/aanleverspecificatie.md)
afzonderlijk meenemen naar een gemeente. Aan de hand van een voorbeelddossier
bespreken ze welke velden in het gemeentelijke systeem overeenkomen met de
gegevens in het LDTO-model. De gemeente heeft daarvoor de technische
documentatie niet nodig.

## Installatie

Installeer vanuit de projectmap de versies uit [requirements.txt](requirements.txt).
De volgende opdrachten zijn getest met Python 3.12.3 op Linux:

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Dit volstaat voor RDF-validatie, tests, Markdown en het genereren van
PlantUML-bronbestanden (`.puml`). De bestaande SVG’s kun je zonder installatie
in een browser bekijken.

### Klassendiagrammen tekenen

Om zelf SVG- of PNG-afbeeldingen te maken heb je ook **PlantUML** nodig.
Dat programma wordt niet door `pip` geïnstalleerd. Kies een van deze opties:

- **Met Docker:** start Docker en voer eenmalig `docker pull plantuml/plantuml:1.2026.10`
  uit. De image bevat ook Java en de software voor de grafische indeling.
- **Zonder Docker:** installeer Java, PlantUML 1.2026.10 en Graphviz (`dot`). Zorg dat
  `plantuml` op het zoekpad staat of stel `PLANTUML_JAR` in op het volledige
  pad naar het JAR-bestand.

Controleer de installatie met `python scripts/draw.py core`. Dit genereert
het [klassendiagram van de LDTO-kern](docs/core/model.svg) opnieuw.
Gebruik `python scripts/draw.py -f TXT` als je alleen de PlantUML-bronnen
wilt maken, zonder afbeeldingen.

## Modelbeheer

Pas de regels en toelichtingen aan in SHACL, niet in de gegenereerde Markdown. De generator gebruikt `sh:name`, `sh:description`, `sh:message` en Nederlandse definities uit de [ontologie](def/ldto.ttl). Geef complexe SPARQL-controles een `sh:description` die de eis uitlegt. De generator vertaalt de query zelf niet naar proza.

Genereer na een wijziging de diagrammen en modelpagina’s opnieuw. Test ook de
modelspecificaties zelf met geldige en opzettelijk ongeldige voorbeeldbestanden.

```bash
python scripts/draw.py              # PlantUML en SVG
python scripts/document.py          # modelpagina's en inhoudsopgave
python scripts/document.py --check  # controleer Markdown zonder te schrijven
python -m pytest -q                 # controleer ook links, PlantUML en validatie
```

De scripts volgen `owl:imports` lokaal. De [PlantUML-bronnen](uml/) en de
[modelpagina’s en SVG’s](docs/) zijn uitvoer.

<details>
<summary>Diagrammen genereren en testen</summary>

De compacte en uitgeklapte diagrammen van een collectie zijn twee weergaven
van hetzelfde integrale profiel. Open de compacte SVG rechtstreeks om door te
klikken naar thesauri. De modelpagina bevat ook de eisen die niet in een
klassendiagram passen, zoals SPARQL-controles.

```bash
python scripts/draw.py            # alle varianten, .puml naar ./uml, .svg naar ./docs
python scripts/draw.py core       # één variant
python scripts/draw.py kranten --view compact
python scripts/draw.py kranten --view expanded
python scripts/draw.py kranten --view profile
python scripts/draw.py thesauri-locatie thesauri-adres
python scripts/draw.py -f TXT     # alleen PlantUML-broncode (geen renderer nodig)
```

Het script zoekt eerst naar de lokale Docker-image `plantuml/plantuml:1.2026.10`
(aan te passen via `PLANTUML_DOCKER_IMAGE`). Is die niet beschikbaar, dan
probeert het achtereenvolgens `PLANTUML_JAR`, `plantuml` op `PATH` en
`tools/plantuml.jar`. Zie [Klassendiagrammen tekenen](#klassendiagrammen-tekenen).

De tests gebruiken `tests/<profiel>/valid/` voor geldige gegevens, `invalid/`
voor overtredingen en `warning/` voor geldige gegevens met een waarschuwing.

</details>

## RDF Valideren

We beschrijven en valideren elke collectie in drie fasen. Elke volgende fase
neemt de eisen van de vorige fase over en voegt nieuwe controles toe.

1. **A · Bestand** — elk RDF-bestand van de collectie afzonderlijk.
2. **B · Collectie** — de RDF-bestanden van de informatiesoort of collectie in onderlinge samenhang.
3. **C · Integraal** — de collectie in samenhang met de gekoppelde thesauri.

[Alle profielnamen en hun SHACL-bronnen](docs/README.md#valideren-in-drie-stappen) · [Welk diagram hoort bij welke fase?](docs/README.md#welk-diagram-kies-je)

```bash
# A, B en C met de meegeleverde voorbeelden
python scripts/validate.py examples/kranten/pilot/records.ttl kranten --stages --thesauri examples/kranten/pilot/thesauri.ttl
python scripts/validate.py examples/bouwdossiers bouwdossiers --stages --thesauri examples/thesauri

# Eén thesaurus onafhankelijk van een collectie
python scripts/validate.py examples/thesauri/betrokkenheid.ttl thesauri-betrokkenheid
```

[Een eigen levering valideren: rapporten en opties](scripts/README.md)
