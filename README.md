# LDTO · Informatiemodellen voor het RAZU e-depot

[Modeldocumentatie](docs/README.md) · [Architectuur](ARCHITECTUUR.md) · [Van MDTO naar LDTO](def/README.md) · [Valideren](#valideren) · [Modelbeheer](#modelbeheer) · [English](#english)

Hoe leg je vast dat een krantenaflevering bij een bepaalde titel hoort? Hoe
beschrijf je een bedrijf dat bij een bouwdossier betrokken is? Het [RAZU](https://www.razu.nl/)
legt die relaties vast in RDF. Voor het [e-depot](https://viewer.razu.nl/)
gebruiken we dezelfde SHACL-regels om records te controleren, klassendiagrammen
te tekenen en de modeldocumentatie te maken.

| Ik zoek… | Model en regels | Klassendiagram | Voorbeelden |
| --- | --- | --- | --- |
| De gedeelde structuur | [LDTO-kern](docs/core/README.md) | [Kern](docs/core/model.svg) | [Aggregatieniveau](docs/core/README.md#aggregatieniveau) |
| Titels, afleveringen en pagina’s | [Kranten](docs/kranten/README.md) | [Kranten](docs/kranten/model.svg) | [Krantenpilot](examples/kranten/README.md) |
| Dossiers, betrokkenen en adressen | [Bouwdossiers](docs/bouwdossiers/README.md) | [Bouwdossiers](docs/bouwdossiers/model.svg) | [Bouwvergunningen](examples/bouwdossiers/README.md) |
| Beheerde begrippen en hun URI’s | [Thesauri](docs/thesauri/README.md) | [Samenhang](docs/thesauri/model.svg) | [Thesaurusgegevens](examples/thesauri/) |

## Van definitie naar record

De [LDTO-ontologie](def/ldto.ttl) is afgeleid van [MDTO](https://www.nationaalarchief.nl/archiveren/mdto).
Ze beschrijft wat een klasse of eigenschap betekent. De [kern](shacl/ldto-core.ttl)
legt de gedeelde eisen vast. Collectieprofielen vullen die aan met regels voor
onder meer Schema.org, PREMIS en SKOS. In eerdere documentatie heet deze
combinatie **LDTO plus**. Je kiest bij validatie het profiel van je collectie.

**[Volg De Amerongsche Courant van record naar thesaurus](docs/core/README.md#aggregatieniveau).**
Het voorbeeld laat zien hoe één URI bepaalt welke eisen voor een Serie gelden.
Vergelijk het [krantenmodel](docs/kranten/README.md#serieshape) met de
[Serie bij bouwdossiers](docs/bouwdossiers/README.md#serieshape) of bekijk het
[RAZU-krantenarchief](https://viewer.razu.nl/search?q=&filters=%7B%22base%22:%7B%22archief%22:%7B%22type%22:2,%22fieldIds%22:%5B%22archief%22%5D,%22valueIds%22:%5B%22Collectie%20kranten%20RAZU%22%5D%7D%7D%7D) in de viewer.

## Valideren

Installeer vanuit de projectmap de Python-bibliotheken (Linux of macOS):

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

De drie fasen verschillen in **welke gegevens beschikbaar zijn**. Het model blijft hetzelfde.

1. **A · Bestand** — controleer ieder RDF-bestand afzonderlijk.
2. **B · Collectie** — voeg records samen en controleer de onderlinge relaties.
3. **C · Integraal** — controleer eerst de apart aangeleverde thesauri en toets vervolgens de verwijzingen vanuit de collectie.

[Alle profielnamen en hun SHACL-bronnen](docs/README.md#valideren-in-drie-stappen)

```bash
# A, B en C met de meegeleverde voorbeelden
python scripts/validate.py examples/kranten/pilot/records.ttl newspapers --stages --thesauri examples/kranten/pilot/thesauri.ttl
python scripts/validate.py examples/bouwdossiers bouwdossiers --stages --thesauri examples/thesauri

# Eén thesaurus onafhankelijk van een collectie
python scripts/validate.py examples/thesauri/betrokkenheid.ttl thesauri-betrokkenheid
```

<details>
<summary>Eigen levering, rapporten en opties</summary>

De [validator](scripts/validate.py) gebruikt standaard `core`. Een map wordt
recursief gelezen (`.ttl`, `.meta.json`, `.jsonld`). Standaard wordt ieder bestand
apart gevalideerd. `--merge` controleert de samengevoegde graaf. Blank nodes
blijven per bronbestand gescheiden. De graaf moet in het geheugen passen.

```bash
python scripts/validate.py records/ newspapers-collectie --merge
python scripts/validate.py records/ newspapers --stages --thesauri thesauri/ --report-dir run-1
python scripts/validate.py records/ newspapers --stages --thesauri thesauri/ \
  --reference-manifest run-1/manifest.json --report-dir run-2
```

`--stages` gebruikt het basisprofiel (`newspapers` of `bouwdossiers`), daarna `-collectie` en, met `--thesauri`, `-integraal`. Bij een fout worden de volgende fasen overgeslagen.

`--thesauri` accepteert een bestand of map en mag herhaald worden. Lever de benodigde thesauri apart aan. De validator controleert ze eerst met de thesaurusmodules van het gekozen integraalprofiel, niet met alle modules van `thesauri`. Records mogen geen `skos:inScheme` of `skos:member` aanleveren of beschrijvingen van beheerde begrippen aanvullen. Een vooraf samengevoegde graaf zonder `--thesauri` biedt deze broncontrole niet. De oude optie `--references` blijft als alias werken.

`--report-dir` maakt een nieuwe map buiten de invoermappen met per controle een SHACL-rapport in Turtle en één `manifest.json` met de profielen, statussen, inferentie, softwareversies en SHA-256-hashes van de validator, shapes en gelezen invoer. Bewaar de invoer zelf apart. `--reference-manifest` vereist dezelfde referentiebestanden als in een eerdere run (byte voor byte, ongeacht locatie). Exitcode `0` betekent conform, `1` een afgekeurde validatie en `2` een invoer- of uitvoeringsfout.

| Optie | Gebruik |
| --- | --- |
| `--summary`, `--verbose` | Groepeer identieke resultaten of toon het volledige pySHACL-rapport. |
| `--no-warnings` | Verberg waarschuwingen. Alleen `sh:Violation` blokkeert de ingest. |
| `--format turtle` | Kies het RDF-formaat expliciet bij een afwijkende extensie. |
| `--check-resolvable` | Controleer externe URI’s via het netwerk. Bij bouwdossiers worden besloten naamverwijzingen overgeslagen. |
| `--ignore-pattern` | Sla bepaalde URI’s bij de netwerkcontrole over. Deze optie mag je herhalen. |

Zie ook `python scripts/validate.py --help`.

</details>

## Modelbeheer

Pas de regels en toelichtingen aan in SHACL, niet in de gegenereerde Markdown. De generator gebruikt `sh:name`, `sh:description`, `sh:message` en Nederlandse definities uit de [ontologie](def/ldto.ttl). Geef complexe SPARQL-controles een `sh:description` die de eis uitlegt. De generator vertaalt de query zelf niet naar proza.

```bash
python scripts/draw.py              # PlantUML en SVG
python scripts/document.py          # modelpagina's en inhoudsopgave
python scripts/document.py --check  # controleer Markdown zonder te schrijven
python -m pytest -q                 # controleer ook links, PlantUML en validatie
```

De scripts volgen `owl:imports` lokaal. De [PlantUML-bronnen](uml/) en de
[modelpagina’s en SVG’s](docs/) zijn uitvoer. Het [architectuurdocument](ARCHITECTUUR.md)
beschrijft de ontwerpprincipes, de samenhang tussen de modules en de validatiefasen.

<details>
<summary>Diagrammen genereren en testen</summary>

De compacte en uitgeklapte diagrammen van een collectie zijn twee weergaven
van hetzelfde integrale profiel. Open de compacte SVG rechtstreeks om door te
klikken naar thesauri. De modelpagina bevat ook de eisen die niet in een
klassendiagram passen, zoals SPARQL-controles.

```bash
python scripts/draw.py            # alle varianten, .puml naar ./uml, .svg naar ./docs
python scripts/draw.py core       # één variant
python scripts/draw.py newspapers --view compact
python scripts/draw.py newspapers --view expanded
python scripts/draw.py newspapers --view profile
python scripts/draw.py thesauri-locatie thesauri-adres
python scripts/draw.py -f TXT     # alleen PlantUML-broncode (geen renderer nodig)
```

Voor de rendering (SVG/PNG) gebruikt het script bij voorkeur de [plantuml/plantuml](https://hub.docker.com/r/plantuml/plantuml) Docker-image (`docker pull plantuml/plantuml`; aan te passen via `PLANTUML_DOCKER_IMAGE`). Zonder Docker wordt een lokale PlantUML gezocht via de omgevingsvariabele `PLANTUML_JAR`, `plantuml` op `PATH`, of `tools/plantuml.jar`.

De tests gebruiken `tests/<profiel>/valid/` voor geldige gegevens, `invalid/`
voor overtredingen en `warning/` voor geldige gegevens met een waarschuwing.

</details>

<a id="ldto-the-information-model-of-the-razu-e-depot"></a>

## English

The [RAZU e-depot](https://viewer.razu.nl/) uses LDTO, an RDF ontology derived
from [MDTO](https://www.nationaalarchief.nl/archiveren/mdto), for long-term
preservation and access. See [how LDTO relates to MDTO](def/README.md#english)
and the [worked example](docs/core/README.md#aggregatieniveau).

The [core shapes](shacl/ldto-core.ttl) provide shared rules. The application
profiles for [newspapers](docs/kranten/README.md) and [building permits](docs/bouwdossiers/README.md)
add collection-specific rules. The [model documentation](docs/README.md)
is generated from those same shapes and is currently in Dutch.

Run the [setup and example commands](#valideren) from the repository root.
`--stages` checks individual files (A), then the merged collection (B).
Supply managed RDF separately with `--thesauri` to validate it independently
before checking the combined graph (C). Use `--report-dir` for Turtle reports
and a manifest, and `--reference-manifest` to pin thesaurus file hashes.
Warnings do not block ingest. See `python scripts/validate.py --help` for all options.

After editing the ontology or SHACL, run the [generation and test commands](#modelbeheer).
SVG rendering requires PlantUML (Docker, `PLANTUML_JAR`, `plantuml` on `PATH`,
or `tools/plantuml.jar`). Use `python scripts/draw.py -f TXT` for PlantUML sources only.
