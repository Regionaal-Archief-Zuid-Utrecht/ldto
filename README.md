(! [English version below](#ldto-the-information-model-of-the-razu-e-depot))

# LDTO plus: Het informatiemodel van het RAZU e-depot

Deze repository definieert **LDTO plus**, het informatiemodel dat gehanteerd wordt in het [op RDF gebaseerde e-depot](https://viewer.razu.nl/) van het [RAZU](https://www.razu.nl/). Bovendien biedt het hulpmiddelen om te controleren of RDF-bestanden aan het model voldoen.

**[Begin hier: modellen, bestanden en werkwijze](docs/README.md)** · [Kranten](docs/kranten/README.md) · [Bouwdossiers](docs/bouwdossiers/README.md) · [Thesauri](docs/thesauri/README.md)

De drie validatiestappen zijn **A · Bestand** (`newspapers`), **B · Collectie** (`newspapers-collectie`) en **C · Integraal** (`newspapers-integraal`). De [krantenpilot](examples/kranten/README.md) laat zien hoe je ze uitvoert. Bij bouwdossiers bestaan nu A en C; er is nog geen afzonderlijk collectieprofiel.

Zie ook de [ontwerpkeuzes en het stappenplan](AANPAK.md).

### Modeldocumentatie bijwerken

Pas de regels en toelichtingen aan in SHACL, niet in de gegenereerde Markdown. De generator gebruikt `sh:name`, `sh:description`, `sh:message` en Nederlandse definities uit de [ontologie](def/ldto.ttl). Geef complexe SPARQL-controles een `sh:description` die de eis uitlegt. De generator vertaalt de query zelf niet naar proza.

```bash
python scripts/draw.py              # PlantUML en SVG
python scripts/document.py          # modelpagina's en inhoudsopgave
python scripts/document.py --check  # controleer Markdown zonder te schrijven
python -m pytest -q                 # controleer ook links, PlantUML en validatie
```

## 1. De LDTO-ontologie

De ruggengraat van het informatiemodel wordt gevormd door **LDTO** (= *Linked Duurzaam Toegankelijke Overheidsinformatie*), een RDF-ontologie die direct afgeleid is van [MDTO](https://www.nationaalarchief.nl/archiveren/mdto) , de archief-uitwisselingsstandaard van het Nationaal Archief. LDTO is opgezet met de wens MDTO nauw te volgen maar wel meer aan te sluiten bij principes uit de wereld van linked data, zoals bijvoorbeeld het werken met URIs. Bovendien is LDTO, anders dan MDTO, vooral gericht op duurzame opslag, en niet als data-uitwisselingsstandaard. De afsplitsing van MDTO biedt RAZU de mogelijkheid om de standaard zelf te beheren en het optimaal aan te laten sluiten bij de doorontwikkeling van het door RAZU opgezette e-depot.

### 1.1. Formele definities van LDTO

* De definitie van LDTO als RDF-ontologie is te vinden in [def/ldto.ttl](def/ldto.ttl)
* RDF gebaseerd op LDTO kan gevalideerd worden met de SHACL shape in [shacl/ldto-core.ttl](shacl/ldto-core.ttl)

## 2. De ‘plus’-uitbreidingen op LDTO
LDTO is als afspiegeling van MDTO op zichzelf niet toegerust voor het voldoende gedetailleerd beschrijven van archiefmateriaal. Binnen het informatiemodel van het RAZU wordt daarom aanvullend gebruik gemaakt van andere RDF-ontologiëen, zoals bijvoorbeeld schema.org of premis. Het informatiemodel legt daarom ook vast welke uitbreidingen op LDTO toegestaan zijn, én hoe deze toe te passen.

Hoewel het streven is te komen tot een stabiel model, zullen de shapes komende jaren, naar gelang er meer materiaalsoorten in het e-depot geladen gaan worden, verder uitgebreid worden om aan te sluiten bij de informatiebehoeften. In de huidige stand van zaken is het model vooral gebaseerd op experimenten met publicatie van het RAZU-bestuursarchief en van door gemeente Houten gedigitaliseerde luchtfoto’s. Het [RAZU-krantenarchief](https://viewer.razu.nl/search?q=&filters=%7B%22base%22:%7B%22archief%22:%7B%22type%22:2,%22fieldIds%22:%5B%22archief%22%5D,%22valueIds%22:%5B%22Collectie%20kranten%20RAZU%22%5D%7D%7D%7D)  is de eerste collectie die met LDTO plus gepubliceerd is.

### 2.2. Formele definities van LDTO plus

De uitbreidingen op LDTO worden beschreven in SHACL shapes. De volgende shapefiles zijn beschikbaar:

* [shacl/ldto-core.ttl](shacl/ldto-core.ttl)
De algemene shapes, die voor alle informatiesoorten gelden. Regels die afhangen van het aggregatieniveau staan hier als 'pseudoklassen' (Archief, Serie, Dossier, Archiefstuk, Component).
* [shacl/ldto-newspapers.ttl](shacl/ldto-newspapers.ttl)
Profiel voor de kranten-collectie; importeert `ldto-core` en verrijkt die met kranten-specifieke shapes.
* [shacl/ldto-newspapers-collectie.ttl](shacl/ldto-newspapers-collectie.ttl)
Controleert daarnaast de hiërarchie, de krantentitel en de volledigheid van de pagina's in de samengevoegde records. `newspapers-integraal` bouwt hierop voort. Zie de [drie fasen met uitvoerbare voorbeelden](examples/kranten/README.md#validatie-in-drie-fasen) en het [collectiediagram](docs/kranten/collectie.svg).
* [shacl/ldto-bouwdossiers.ttl](shacl/ldto-bouwdossiers.ttl)
Profiel voor bouwdossiers/bouwvergunningen; importeert `ldto-core` en verrijkt die met bouwdossier-specifieke shapes.
* [shacl/thesauri](shacl/thesauri)
Shapes voor de *inhoud* van thesaurusbegrippen, één module per lijst: `ldto-thesauri-begrippen` (skos:Concept/ConceptScheme), `-pub` (publicaties), `-adres` (adressen/BAG), `-locatie` en `-actor`. `ldto-thesauri.ttl` is een aggregator die alle modules importeert en zelfstandig een kale lijst-export kan valideren.
* [shacl/integraal](shacl/integraal)
`*-integraal`-profielen voor exports die records én thesaurusbegrippen bevatten. Kranten gebruiken `begrippen`, `pub`, `plaats` en `actor`. Bouwdossiers gebruiken `begrippen`, `adres`, `locatie` en `actor`.

De opbouw: `ldto-core` bevat de regels die altijd gelden, plus 'pseudoklassen' per aggregatieniveau — shapes die via een `sh:target` (SPARQL) alleen vuren op informatieobjecten van dat niveau. De profielen per collectie verrijken die pseudoklassen rechtstreeks met extra `sh:property`-regels: in een krantencollectie is bijvoorbeeld elke Serie een krant (dus verplichte `schema:mainEntity` naar een Newspaper) en elke Archiefstuk een aflevering. Het profiel ís daarmee de conditie; je valideert een dataset tegen één profiel, dat van de betreffende collectie.

In de class diagrams (zie §3.3) verschijnen de pseudoklassen als «conditioneel»-boxes onder `ldto:Informatieobject`, met de conditie in cursief. Verboden eigenschappen en niet-gebruikelijke-eigenschappen (warnings) worden niet getekend, zodat het diagram het basismodel van de collectie toont.

### 2.3. Voorbeeldbestanden

De [locatiethesaurus](examples/thesauri/locaties.ttl) bevat Rijsenburg, de Bommelerwaard en Ameide. Het [locatieprofiel](shacl/thesauri/ldto-thesauri-locatie.ttl) importeert de gedeelde locatiebasis, SKOS-regels en geometrieregels. Zie het [klassendiagram](docs/thesauri/locaties/model.svg).

```bash
python scripts/validate.py examples/thesauri/locaties.ttl thesauri-locatie
```

Voor `newspapers` volstaat een locatieverwijzing. `newspapers-integraal` controleert het gedeelde deel `thesauri-plaats`: het doel is een plaats of regio in de locatiethesaurus. De extra BAG-controles op woonplaatsen horen bij `thesauri-locatie` en `bouwdossiers-integraal`, niet bij kranten.

Voorbeelden van `LDTO plus` metadata zijn te vinden in de map `examples`. Elk voorbeeld is valide volgens het profiel van zijn collectie ([ldto-newspapers.ttl](shacl/ldto-newspapers.ttl), [ldto-bouwdossiers.ttl](shacl/ldto-bouwdossiers.ttl) of [ldto-core.ttl](shacl/ldto-core.ttl)).

* [examples/kranten](examples/kranten)
Verschillende voorbeeldbestanden zoals gebruik bij het beschrijven van de collectie gedigitaliseerde kranten van het RAZU.
* [examples/bouwdossiers](examples/bouwdossiers)
De [adresbeschrijving](examples/bouwdossiers/README.md) staat in een [afzonderlijke adresthesaurus](examples/thesauri/adressen.ttl). Valideer deze met `thesauri-adres`. Voor `bouwdossiers-integraal` zijn het dossier en beide lijsten in dezelfde datagraaf nodig.
* [examples/bestuursarchief.ttl](examples/bestuursarchief.ttl)
Een in de testfase gebruikte (nog experimentele) opzet voor het beschrijven van materiaal uit het RAZU-bestuursarchief.

## 3. Gebruik van de tools

De SHACL shapes zijn geschikt voor gangbare SHACL validators maar gebruik van het meegeleverde python script [scripts/validate.py](scripts/validate.py) wordt aanbevolen.

### 3.1. Installatie

Maak na het clonen van deze repository bijvoorkeur een python virtual environment aan. Laad daarna de vereiste bibliotheken. Ter illustratie de installatie via de terminal van Linux of MacOS:
   
   ```bash
   python -m venv .venv
   . .venv/bin/activate
   pip install -r requirements.txt
   ```

Ter controle van de werking van de SHACL-bestanden zelf is er een testsuite. Run de testsuite met PyTest:

```bash
pytest tests/test_shacl.py -v
```

### 3.2. Gebruik van het validatiescript

Valideer een RDF-bestand tegen de LDTO SHACL shapes met:

```bash
python scripts/validate.py path/to/file.ttl_or_directory [core|newspapers|newspapers-collectie|bouwdossiers|thesauri|newspapers-integraal|bouwdossiers-integraal|thesauri-*]
```

Het tweede argument is optioneel en bepaalt welke SHACL shapes gebruikt worden (standaard: core). Kies het profiel van de collectie waartoe de data behoort; een dataset wordt tegen één profiel gevalideerd. Het argument `thesauri` valideert een kale lijst-export; `thesauri-<lijst>` één losse lijst-module.

Een map wordt recursief gelezen (`.ttl`, `.meta.json`, `.jsonld`). Standaard wordt ieder bestand apart gevalideerd. `--merge` valideert één samengevoegde graaf. Blank nodes blijven per bronbestand gescheiden. De samengevoegde graaf moet in het geheugen passen.

```bash
python scripts/validate.py records/ newspapers-collectie --merge
python scripts/validate.py records/ newspapers --stages --thesauri thesauri/ --report-dir run-1
python scripts/validate.py records/ newspapers --stages --thesauri thesauri/ \
  --reference-manifest run-1/manifest.json --report-dir run-2
```

`--stages` gebruikt het basisprofiel, daarna `-collectie` en, met `--thesauri`, `-integraal`. Deze keten bestaat nu voor kranten. Bij een fout worden de volgende fasen overgeslagen. Zie de [uitvoerbare pilot](examples/kranten/README.md#validatie-in-drie-fasen).

`--thesauri` accepteert een bestand of map en mag herhaald worden. Lever de benodigde thesauri apart aan. De validator controleert ze eerst met de thesaurusmodules van het gekozen integraalprofiel, niet met alle modules van `thesauri`. Records mogen geen `skos:inScheme` of `skos:member` aanleveren of beschrijvingen van beheerde begrippen aanvullen. Een vooraf samengevoegde graaf zonder `--thesauri` biedt deze broncontrole niet. De oude optie `--references` blijft als alias werken.

`--report-dir` maakt een nieuwe map buiten de invoermappen met per controle een SHACL-rapport in Turtle en één `manifest.json` met de profielen, statussen, inferentie, softwareversies en SHA-256-hashes van de validator, shapes en gelezen invoer. Bewaar de invoer zelf apart. `--reference-manifest` vereist dezelfde referentiebestanden als in een eerdere run (byte voor byte, ongeacht locatie). Exitcode `0` betekent conform, `1` een afgekeurde validatie en `2` een invoer- of uitvoeringsfout.

Optioneel kunnen externe URIs gecontroleerd worden op beschikbaarheid:

```bash
python scripts/validate.py path/to/file.ttl --check-resolvable
```

Met `--ignore-pattern` kunnen specifieke URIs (bijvoorbeeld die een bepaalde substring bevatten) worden overgeslagen bij deze check. Dit argument kan meerdere keren worden opgegeven:

```bash
python scripts/validate.py path/to/file.ttl --check-resolvable --ignore-pattern "example.com" --ignore-pattern "localhost"
```

Met `--format` kan het RDF-formaat geforceerd worden. Dit is nuttig als een bestand geen standaard RDF-extensie heeft maar wel Turtle-inhoud bevat (zoals `.meta.json`):

```bash
python scripts/validate.py path/to/file.meta.json --format turtle
```

Het script rapporteert compact: één regel per schending, gegroepeerd per knooppunt. Naast echte schendingen (`sh:Violation`) kunnen de shapes ook waarschuwingen (`sh:Warning`) geven; waarschuwingen laten de validatie niet falen. De profielen gebruiken warnings voor zaken die niet fout zijn maar afwijken van de huidige praktijk, bijvoorbeeld een `ldto:beperkingGebruik` op een ander niveau dan gebruikelijk.

```bash
python scripts/validate.py path/to/file.ttl newspapers --no-warnings   # verberg waarschuwingen
python scripts/validate.py path/to/file.ttl newspapers --summary       # groepeer identieke resultaten: aantal + één voorbeeld per groep
python scripts/validate.py path/to/file.ttl newspapers --verbose       # volledige pySHACL-rapportage
```

De testsuite gebruikt een conventie op directory-niveau: `tests/<profiel>/valid/` moet valideren, `tests/<profiel>/invalid/` moet falen, en `tests/<profiel>/warning/` moet valideren én minstens één waarschuwing geven.

### 3.3. UML-diagrammen genereren

Met [scripts/draw.py](scripts/draw.py) kunnen lokaal UML-klassendiagrammen van de SHACL shapes gegenereerd worden. Het script merged de shapes eerst (de `owl:imports` in de profielbestanden worden opgelost naar de lokale bestanden), zet de gemergde graaf om naar een [PlantUML](https://plantuml.com)-klassediagram en rendert dat tot SVG. De diagrammen dienen als documentatie voor menselijke gebruikers en als hulpmiddel bij het aanscherpen van de shapes.

| Informatiemodel | Compact | Uitgeklapt | Alleen bestandsprofiel |
| --- | --- | --- | --- |
| Kranten | [Overzicht](docs/kranten/model.svg) | [Met thesauri](docs/kranten/integraal.svg) | [Fase A](docs/kranten/bestand.svg) |
| Bouwdossiers | [Overzicht](docs/bouwdossiers/model.svg) | [Met thesauri](docs/bouwdossiers/integraal.svg) | [Fase A](docs/bouwdossiers/bestand.svg) |

Het compacte en het uitgeklapte diagram zijn twee weergaven van **hetzelfde integrale profiel**. Het compacte diagram stopt bij `«referentie»`. Open de SVG rechtstreeks in een browser om vanuit zo'n eindpunt door te klikken naar de bijbehorende thesaurus als die een eigen diagram heeft. De uitgeklapte weergave volgt ook de relaties binnen die deelmodellen.

Gebruik `--view profile` om alleen de shapes van een specifiek validatieprofiel en zijn imports te tekenen. De generator leidt de archivistische hiërarchie af uit expliciete eisen aan het aggregatieniveau van de doelentiteit. Ontbreekt zo'n eis, dan blijft de relatie generiek. Diagrammen tonen de structuur, niet de volledige inhoud van SPARQL-integriteitsregels.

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

De PlantUML-bronnen staan in [uml](uml), de gerenderde SVG's in [docs](docs) — die map kan via GitHub Pages gepubliceerd worden.

-----------------------------------------------------------------------------------------

# LDTO: The information model of the RAZU e-depot

This repository documents the [RAZU](https://www.razu.nl/) (linked data) e-depot Information Model. This includes the **LDTO** (= *Linked Sustainably Accessible Government Information*) core ontology, semantically describing the sctructure of digital archive records metadata; and **LDTO plus**, the current *data application profile* extension, defining how data should be modeled to conform to LDTO and making explicit how RAZU reuses other existing RDF ontologies and vocabularies, such as [schema.org](https://schema.org/) or [PREMIS](https://id.loc.gov/ontologies/premis-3-0-0.html) to further describe the records on a content level. 

In addition, this repository provides a script and shacl shapes to check whether RDF files are up to the model.

## Index:

1. [LDTO ontology](#1-ldto-ontology)
2. [LDTO plus](#2-ldto-plus)
3. [Examples](#3-examples)
4. [Validation tools](#4-tools)

## Repository structure

- [def](def): contains the formal declaration of LDTO in turtle, further documentation on LDTO design choices.
- [shacl](shacl): contains the  formal shacl declaration of LDTO plus and other shacl shapes to validate LDTO RDF files.
- [examples](examples): contains example RDF files in turtle using LDTO Plus.
- [scripts](scripts): contains a python script to validate RDF files against LDTO SHACL shapes.

### 1. LDTO ontology

**LDTO** is an [RDF](https://www.w3.org/RDF/) ontology directly derived from [MDTO](https://www.nationaalarchief.nl/archiveren/mdto), the National Archives'standard for recording and exchanging unambiguous metadata. LDTO follows MDTO closely, but is designed to be more in line with principles from the world of [linked data](https://www.w3.org/wiki/LinkedData), such as working with resolvable URIs. Moreover LDTO domain and scope extend beyond MDTO -used mainly as an exchange standard- and defines metadata to describe long term preservation and access of digital archival records. 

The separation from MDTO offers RAZU the flexibility to manage the standard itself, adapting it to further developments of the e-depot, all while ensuring MDTO compatibility for government institutions whishing to preserve their archives at RAZU.

For a detailed overview of the differences between MDTO and LDTO, see [def/Mapping_MDTO_LDTO.xlsx](def/Mapping_MDTO_LDTO.xlsx).

#### 1.1. Formal definition of LDTO

- [def/ldto.ttl](def/ldto.ttl): the definition of LDTO as RDF ontology.Click [here](https://regionaal-archief-zuid-utrecht.github.io/ldto/def/ldto.html) for an HTML view of the ontology.
- [shacl/ldto-core.ttl](shacl/ldto-core.ttl): SHACL shapes to validate RDF files that use LDTO.


### 2. LDTO plus

As a reflection of MDTO, LDTO is not itself equipped to describe domain-specific metadata for archival material in sufficient detail. Within the information model of the RAZU, **LDTO plus** is used to describe how we use other RDF ontologies and vocabularies to describe the content of archived material. This can be considered RAZU's [application profile](https://op.europa.eu/en/web/eu-vocabularies/application-profiles) and it is formally defined in shacle shapes files determining which extensions to LDTO are permitted, and how they can be applied.

Additionally, RAZU manages its own [thesauri](https://github.com/Regionaal-Archief-Zuid-Utrecht/thesauri), minting URIs for the main entities described in the archive (ex. Places, People, Organizations, etc.). 

#### 2.1. Formal definition of LDTO plus

- [shacl/ldto-core.ttl](shacl/ldto-core.ttl): The general shapes, valid for all kinds of material. Rules that depend on the aggregation level are modelled as 'pseudo classes' (Archief, Serie, Dossier, Archiefstuk, Component).
- [shacl/ldto-newspapers.ttl](shacl/ldto-newspapers.ttl): Profile for the newspaper collection; imports `ldto-core` and enriches it with newspaper-specific shapes.
- [shacl/ldto-newspapers-collectie.ttl](shacl/ldto-newspapers-collectie.ttl): Adds hierarchy, publication and page integrity checks on merged records. `newspapers-integraal` adds thesauri. See the [three-phase example](examples/kranten/README.md#validatie-in-drie-fasen).
- [shacl/ldto-bouwdossiers.ttl](shacl/ldto-bouwdossiers.ttl): Profile for the building permit records; imports `ldto-core` and enriches it with building-dossier-specific shapes.
- [shacl/thesauri](shacl/thesauri): Shapes for the *contents* of thesaurus entries, one module per list: `ldto-thesauri-begrippen` (skos:Concept/ConceptScheme), `-pub` (publications), `-adres` (addresses/BAG), `-locatie` and `-actor`. `ldto-thesauri.ttl` is an aggregator importing all modules and can validate a bare list export on its own.
- [shacl/integraal](shacl/integraal): `*-integraal` profiles for exports containing both records and thesaurus entries. Newspapers use `begrippen`, `pub`, `plaats` and `actor`, without the BAG settlement and address rules.

The structure: `ldto-core` holds the rules that always apply, plus 'pseudo classes' per aggregation level — shapes that fire only on information objects of that level via a `sh:target` (SPARQL). The per-collection profiles enrich those pseudo classes directly with extra `sh:property` rules: in a newspaper collection, for example, every Series is a newspaper (requiring a `schema:mainEntity` to a Newspaper) and every Archiefstuk is an issue. The profile thus is the condition; a dataset is validated against a single profile, that of its collection.

In the class diagrams (see §4.3) the pseudo classes appear as «conditioneel» boxes below `ldto:Informatieobject`, with the condition in italics. Prohibited and unusual properties (warnings) are not drawn, so the diagram shows the collection's base model.

Although the aim is to arrive at a stable model, the shapes will be further expanded in the coming years as more types of material are loaded into the e-depot to meet the information needs. In the current state of affairs, the model is mainly based on experiments with the publication of the RAZU board archive and of aerial photographs digitized by the municipality of Houten. The [RAZU newspaper archive](https://viewer.razu.nl/search?q=&filters=%7B%22base%22:%7B%22archief%22:%7B%22type%22:2,%22fieldIds%22:%5B%22archief%22%5D,%22valueIds%22:%5B%22Collectie%20kranten%20RAZU%22%5D%7D%7D%7D) is the first collection published with LDTO plus.


### 3. Examples

The [location thesaurus](examples/thesauri/locaties.ttl) contains Rijsenburg, Bommelerwaard and Ameide. Run `python scripts/validate.py examples/thesauri/locaties.ttl thesauri-locatie` to validate it against the [location model](docs/thesauri/locaties/model.svg). For `newspapers-integraal`, include the referenced places and their concept scheme in the same input graph as the records. A region is a valid distribution area; newspaper validation does not check BAG settlement details. Directory input validates files separately.

Examples of RDF metadata using LDTO Plus can be found in the 'examples' folder. Each example is valid according to the profile of its collection ([ldto-newspapers.ttl](shacl/ldto-newspapers.ttl), [ldto-bouwdossiers.ttl](shacl/ldto-bouwdossiers.ttl) or [ldto-core.ttl](shacl/ldto-core.ttl)).

* [examples/kranten](examples/kranten): various example files such as use in describing the collection of digitized newspapers of the RAZU.
* [examples/bouwdossiers](examples/bouwdossiers): building permits reference a separate [address thesaurus](examples/thesauri/adressen.ttl). Validate it with `thesauri-adres`. For `bouwdossiers-integraal`, include both the address and location thesauruss in the same graph as the record.
* [examples/bestuursarchief.ttl](examples/bestuursarchief.ttl): a (still experimental) design used in the test phase to describe material from the RAZU board archive.


### 4. Validation tools

The SHACL shapes are suitable for common SHACL validators but using the supplied python script [scripts/validate.py](scripts/validate.py) is recommended.

#### 4.1. Installation

After cloning this repository, it is preferable to create a python virtual environment. After that, load the required libraries. To illustrate the installation via the terminal of Linux or MacOS:
   
   ```bash
   python -m venv .venv
   . .venv/bin/activate
   pip install -r requirements.txt
   ```

To check the operation of the SHACL files themselves, there is a test suite. Run the test suite with PyTest:

```bash
pytest tests/test_shacl.py -v
```


#### 4.2. Using the validation script

Validate an RDF file against the LDTO SHACL shapes with:

```bash
python scripts/validate.py path/to/file.ttl_or_directory [core|newspapers|newspapers-collectie|bouwdossiers|thesauri|newspapers-integraal|bouwdossiers-integraal|thesauri-*]
```

The second argument is optional and determines which SHACL shapes are used (default: core). Choose the profile of the collection the data belongs to; a dataset is validated against a single profile. `thesauri` validates a bare list export; `thesauri-<list>` a single list module.

Directories are scanned recursively (`.ttl`, `.meta.json`, `.jsonld`). Files are validated separately by default. Use `--merge` for one in-memory graph with document-scoped blank nodes. `newspapers --stages` runs individual and collection checks, then integral checks if `--thesauri` is provided. Supply managed files or directories separately with repeatable `--thesauri`. For a single integral profile this implies merging. The validator checks only the thesaurus modules imported by the selected integral profile before merging the data.

Use `--report-dir` with a new directory outside the inputs for Turtle reports and a JSON manifest. `--reference-manifest run-1/manifest.json` pins the reference contents to a previous run by SHA-256. Exit codes: `0` conforms, `1` failed validation, `2` input or execution error.

Optionally, external URIs can be checked for availability:

```bash
python scripts/validate.py path/to/file.ttl --check-resolvable
```

With '--ignore-pattern', specific URIs (e.g. containing a certain substring) can be skipped in this check. This argument can be made multiple times:

```bash
python scripts/validate.py path/to/file.ttl --check-resolvable --ignore-pattern "example.com" --ignore-pattern "localhost"
```

With `--format` the RDF format can be forced. This is useful when a file does not have a standard RDF extension but does contain Turtle content (such as `.meta.json`):

```bash
python scripts/validate.py path/to/file.meta.json --format turtle
```

The script reports compactly: one line per violation, grouped by node. Besides actual violations (`sh:Violation`), the shapes can also emit warnings (`sh:Warning`); warnings do not fail validation. Profiles use warnings for things that are not wrong but deviate from current practice, e.g. a `ldto:beperkingGebruik` on an unusual level.

```bash
python scripts/validate.py path/to/file.ttl newspapers --no-warnings   # hide warnings
python scripts/validate.py path/to/file.ttl newspapers --summary       # group identical results: count + one example per group
python scripts/validate.py path/to/file.ttl newspapers --verbose       # full pySHACL report
```

The test suite uses a directory-level convention: `tests/<profile>/valid/` must conform, `tests/<profile>/invalid/` must fail, and `tests/<profile>/warning/` must conform while producing at least one warning.

#### 4.3. Generating UML diagrams

[scripts/draw.py](scripts/draw.py) generates UML class diagrams of the SHACL shapes, fully locally. The script first merges the shapes (the `owl:imports` in the profile files are resolved to the local files), converts the merged graph to a [PlantUML](https://plantuml.com) class diagram and renders it to SVG. The diagrams serve as documentation for human users and as an aid for refining the shapes.

For `newspapers` and `bouwdossiers`, `--view compact` (default) and `--view expanded` both use the full integral profile. Compact diagrams stop at reference entries and link to standalone thesaurus diagrams where available. Open the SVG directly to follow links. `--view profile` uses only the selected validation profile and its imports, writing a separate `bestand.svg` diagram for file profiles.

```bash
python scripts/draw.py            # all variants, .puml into ./uml, .svg into ./docs
python scripts/draw.py core       # one variant
python scripts/draw.py -f TXT     # PlantUML source only (no renderer needed)
```

For rendering (SVG/PNG) the script prefers the [plantuml/plantuml](https://hub.docker.com/r/plantuml/plantuml) Docker image (`docker pull plantuml/plantuml`; override via `PLANTUML_DOCKER_IMAGE`). Without Docker, a local PlantUML is located via the `PLANTUML_JAR` environment variable, a `plantuml` executable on `PATH`, or `tools/plantuml.jar`.

The PlantUML sources are placed in [uml](uml), the rendered SVGs in [docs](docs) — a directory that can be published via GitHub Pages.
