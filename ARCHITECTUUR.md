# Architectuur van de informatiemodellen van het RAZU e-depot

[Start](README.md) · [Van MDTO naar LDTO](def/README.md) · [Modeldocumentatie](docs/README.md)

**Eén specificatie per informatiesoort.** De validator, klassendiagrammen en
modelpagina’s gebruiken dezelfde SHACL-regels. Dit document verklaart de
ontwerpkeuzes. Raadpleeg voor een concrete eis de gegenereerde modelpagina
en de SHACL-bron waarnaar die verwijst.

```mermaid
flowchart TD
    kern[LDTO-kern] --> profiel[Validatieprofiel]
    collectie[Collectieregels] --> profiel
    modules[Thesaurusregels] -->|fase C| profiel
    profiel --> validatie[Validatie]
    records[RDF-records] --> validatie
    data[Beheerde thesaurusgegevens] -->|fase C| validatie
    profiel --> diagram[Klassendiagram]
    profiel --> pagina[Modelpagina]
    ontologie[LDTO-ontologie] -->|definities| pagina
    diagram --> pagina
```

## Wat leggen we waar vast?

| Onderdeel | Vraag | Bron |
| --- | --- | --- |
| Ontologie | Wat betekenen de klassen en eigenschappen? | [LDTO](def/ldto.ttl), afgeleid van MDTO, en aanvullende vocabularia zoals Schema.org, SKOS, BAG en PREMIS |
| Applicatieprofiel | Wat vereisen, accepteren of verbieden we voor deze informatiesoort? | Algemene en collectiespecifieke [SHACL-shapes](shacl/) |
| Thesaurus | Wat is een geldige plaats, actor, publicatie of andere referentie-entiteit? | Zelfstandige [thesaurusmodules](shacl/thesauri/) en beheerde RDF-data |
| Validatieprofiel | Welke regels kunnen we met de beschikbare gegevens toetsen? | Combinatie van modules via `owl:imports` |
| Documentatie | Hoe leggen we het model aan mensen uit? | Gegenereerde diagrammen en tabellen, met getoetste [voorbeelden](examples/) |

De historische namen **LDTO-core**, **LDTO-plus** en **LDTO-razu** beschreven
respectievelijk een MDTO-afgeleide basis, aanvullend gebruik van andere
vocabularia en verdere RAZU-eisen. Dat zijn geen stappen in de ingest.
Kies het [profiel van de collectie](docs/README.md#valideren-in-drie-stappen).
Een bestand dat alleen tegen `core` valideert, is daarmee nog niet geschikt
voor ingest in een specifieke collectie.

## RDF en identiteit

- **Hiërarchie.** Leg de relatie van kind naar ouder vast met
  `ldto:isOnderdeelVan` en van bestand naar informatieobject met
  `ldto:isRepresentatieVan`. De omgekeerde richting is afleidbaar.
- **Typering.** Beschrijf entiteiten met `rdf:type`. Meerdere typen kunnen
  samen één entiteit beschrijven. Een aggregatieniveau is geen extra RDF-klasse:
  de waarde van `ldto:aggregatieniveau` selecteert de toepasselijke shape.
  `ldto:classificatie` beschrijft de soort. Zie het
  [voorbeeld van een Serie](docs/core/README.md#aggregatieniveau).
- **URI of blank node.** Verwijs naar een zelfstandig beheerde entiteit met
  een URI. Beschrijf een lokale deelstructuur in hetzelfde record als blank
  node. Vervang die niet zomaar door een gegenereerde URI: `sh:BlankNode`
  en `sh:IRI` zijn verschillende eisen. Geef waar passend een betekenisvol
  `rdfs:label`; het profiel bepaalt wanneer dat verplicht is.
- **Taal en datatype.** Een taalcode geeft aan in welke taal een tekst staat.
  Gebruik die waar het profiel dat toelaat. `"tekst"@nl` is een
  `rdf:langString`, niet de `xsd:string` die sommige LDTO-eigenschappen vragen.
- **Externe koppelingen.** Gebruik waar mogelijk een passende bestaande
  woordenschat. Leg verwijzingen naar equivalente begrippen in bijvoorbeeld
  het NDE Termennetwerk of Wikidata bij het beheerde begrip vast, niet
  opnieuw in elk record.

## Validatie bij ingest

Een levering bestaat uit RDF-bestanden met elk een entiteit met een eigen URI
en eventueel bijbehorende blank nodes. Een verwijzing naar een URI zegt op
zichzelf niets over het bestaan of type van de doelentiteit.

| Fase | Beschikbare data | Wat toetsen we aanvullend? |
| --- | --- | --- |
| A. Bestand | Eén bestand met zijn blank nodes | Verplichte en verboden eigenschappen, cardinaliteiten, datatypes, classificaties, inline structuren en vorm van verwijzingen |
| B. Collectie | De samengevoegde records | Bestaan en type van interne doelen, aggregatieniveaus, hiërarchie en ongewenste cycli |
| C. Integraal | De collectie met de relevante versies van beheerde thesauri | Lidmaatschap van de juiste thesaurus en de vereiste eigenschappen van de doelentiteiten |

Elke fase neemt de regels van de vorige fase mee. Een bestand dat A doorstaat
is dus nog niet goedgekeurd voor ingest. Rapporteer fouten in A per bronbestand.
Gebruik voor B de samengevoegde RDF die ook voor de triplestore wordt gemaakt.
Houd blank nodes uit verschillende bestanden bij het samenvoegen gescheiden.
Bij een deellevering moeten we vooraf bepalen welke bestaande records ook
beschikbaar moeten zijn om interne verwijzingen te controleren.

Met `--stages` stopt de validator na een afgekeurde fase. Zonder afzonderlijke
thesaurusgegevens eindigt de keten na B. Alleen `sh:Violation` blokkeert
validatie; `sh:Warning` signaleert een afwijking. Zie de
[uitvoerbare voorbeelden](README.md#valideren).

## Regels hergebruiken met benoemde shapes

Geef een relatie die in meerdere fasen wordt gecontroleerd een eigen
`sh:PropertyShape` met een stabiele IRI. Een volgende module kan dan eisen
toevoegen aan **dezelfde** property shape. Voor lokale eigenschappen die
nergens anders worden uitgebreid volstaat een blank node.

Voorbeeld: het [krantenmodel](shacl/collections/newspapers/model.ttl) legt in
fase A vast hoe een Serie naar haar verspreidingsgebied verwijst. In fase C
voegt de [koppelmodule](shacl/collections/newspapers/koppelingen.ttl) aan
dezelfde `KrantDekkingInRuimteShape` een controle met `PlaatsShape` toe.
Voor interne relaties gebeurt dit in fase B, bijvoorbeeld bij de
[ouder van een aflevering](shacl/collections/newspapers/relaties.ttl).

Een paar ontwerpregels:

- Imports voegen eisen toe; ze overschrijven geen bestaande eisen. Zet alleen
  gemeenschappelijke regels in de kern. Gebruik een eigen property shape als
  de eisen per relatie of collectie verschillen.
- `sh:targetClass` en `sh:target` selecteren welke nodes zelfstandig worden
  gevalideerd. Bij een aanroep via `sh:node` gelden de **constraints** van de
  doelshape, niet haar selectiecriteria. Toets dus bijvoorbeeld het vereiste
  aggregatieniveau ook als constraint, niet uitsluitend in een SPARQL-target.
- Gebruik `sh:class` voor de vereiste klasse en `sh:node` voor hergebruik van
  een volledige shape. Houd zelfstandige targets zo nodig in een aparte module
  om onbedoelde validatie in andere contexten te voorkomen.
- Niet genoemd betekent in SHACL standaard niet verboden. Gebruik `sh:maxCount 0`
  voor een verbod en `sh:Warning` voor een geaccepteerde afwijking. Onderzoek
  `sh:closed` alleen waar de volledige verzameling toegestane eigenschappen
  bekend is, inclusief uitbreidingen.
- Gebruik SHACL Core waar mogelijk en SHACL-SPARQL waar complexere selecties
  of controles dat vereisen.

## Thesauri als zelfstandige deelmodellen

Valideer [thesauri](docs/thesauri/README.md) ook los van collecties. De
thesaurus beschrijft een soort entiteit. Het collectieprofiel bepaalt welke
eisen aan het doel van een specifieke relatie worden gesteld.

De [locatiethesaurus](docs/thesauri/locaties/README.md) en de
[adresthesaurus](docs/thesauri/adressen/README.md) delen `LocatieShape`, maar
hebben elk hun eigen URI-ruimte en `skos:ConceptScheme`. Een adres is daardoor
niet automatisch een geldig verspreidingsgebied van een krant. Een woonplaats
is een specialisatie binnen de locatiethesaurus, geen aparte thesaurus.

## Bouwdossiers

De [archivistische hiërarchie](docs/bouwdossiers/collectie.svg) laat een
Serie tussen Archief en Dossier toe, zonder die tussenlaag op te leggen.
Het Dossier verbindt de beschrijving van het bouwwerk met de betrokkenen;
de afzonderlijke Archiefstukken kunnen verschillende gebruiksvoorwaarden hebben.

### Betrokkenen bij bouwdossiers

De rol hoort bij de relatie met het Dossier, niet bij de actor of de naam.
Valideer de rol tegen de [thesaurus Betrokkenheid](examples/thesauri/betrokkenheid.ttl)
zonder een collectiespecifieke selectie van rollen. De actor is een blank node.

- **Persoon:** de naam is een inline `pnv:PersonName` als de AVG niet meer
  speelt, anders een verwijzing naar de besloten persoonsnamenthesaurus.
- **Bedrijf:** de actor is tevens `schema:Organization` en `skos:Concept`.
  De naam staat in `skos:prefLabel`, net als in de actorthesaurus. Een
  lokale vermelding is geen beheerde thesaurusentry: ze heeft geen URI of
  `skos:inScheme`. PiCo-persoonsvermeldingen en `pnv:hasName` zijn uitgesloten.

Zie de [voorbeelden van beide actorvarianten](examples/bouwdossiers/README.md).

### Gebruiksbeperkingen bij bouwdossiers

Ieder Archiefstuk vermeldt minstens één status voor Auteursrecht en minstens
één voor Openbaarheid (Archiefwet). Er is geen bovengrens. De twee collecties
zijn [gedeeld met kranten](shacl/common/ldto-gebruiksbeperkingen.ttl), de
[minima per categorie](shacl/collections/bouwdossiers/koppelingen.ttl) niet.
### Grens tussen bouwdossier en adres

Het record beschrijft een `bag:Verblijfsobject` als blank node. Via
`schema:address` verwijst het naar een adres in de adresthesaurus. Dat adres
verwijst via `bag:ligtIn` naar de locatiethesaurus. Historische adressen
hoeven geen actuele BAG-identificatie te hebben. Zie de
[normalisatie van adres-URI’s](examples/bouwdossiers/README.md#normalisatieregel-en-hash).

## Kranten

De [Serie](docs/kranten/README.md#serieshape) groepeert de afleveringen die
het RAZU bewaart. Zij **gaat over** een krantentitel (`schema:Newspaper`) via
`schema:mainEntity`. De bewaarde periode hoeft niet gelijk te zijn aan de
volledige verschijningsperiode. Het verspreidingsgebied hoort bij de Serie.

Een Archiefstuk gaat op dezelfde manier over een `schema:PublicationIssue`.
De aflevering en de eventuele `schema:PublicationVolume` zijn lokale blank
nodes. De titel zelf heeft een URI in de publicatiethesaurus.

Een pagina is geen zelfstandig informatieobject. De combinatie van
`ldto:isRepresentatieVan` en `schema:position` groepeert de bestanden per
pagina, onafhankelijk van de gedrukte nummering. Een zoekindex kan de
combinatie als fragment `#paginanummer` weergeven zonder een nieuwe
RDF-entiteit te introduceren. De [krantenpilot](examples/kranten/README.md)
laat zien hoe afbeeldingen en ALTO bij elkaar horen.

De [juridische categorieën](shacl/common/ldto-gebruiksbeperkingen.ttl) zijn
voor beide collecties hetzelfde. `skos:member` verwijst naar een beperkingstype,
niet naar de vastlegging op een Archiefstuk. De [krantenregels](shacl/collections/newspapers/koppelingen.ttl)
stellen andere aantalseisen dan de bouwdossierregels. Die verschillen horen
niet in de kern.

## Modules en imports

De [profielen per fase](docs/README.md#valideren-in-drie-stappen) zijn de
ingangen voor validatie. De kern en de modules in [common](shacl/common/)
bevatten gedeelde regels. De [krantenmodules](shacl/collections/newspapers/)
en [bouwdossiermodules](shacl/collections/bouwdossiers/) vullen deze aan.
De lokale bouwdossierregels staan rechtstreeks in het [bestandsprofiel](shacl/ldto-bouwdossiers.ttl).
`relaties.ttl` voegt interne controles toe, `koppelingen.ttl` de eisen aan
verwijzingen naar beheerde begrippen.

`thesauri-plaats` is het gedeelde deel van de locatiethesaurus, geen tweede
thesaurus. `thesauri-locatie` voegt de BAG-eisen voor woonplaatsen toe.
Alleen de volledige locatiethesaurus en bouwdossiers toetsen die extra eisen.

De [validator](scripts/validate.py), [diagramgenerator](scripts/draw.py) en
[documentgenerator](scripts/document.py) volgen dezelfde lokale `owl:imports`.
Ontbrekende imports en ongedefinieerde doelshapes zijn fouten.

## Thesaurusgegevens en reproduceerbaarheid

`owl:imports` laadt regels, geen gegevens. Lever met `--thesauri` de beheerde
gegevens apart aan. De validator controleert deze eerst met de relevante
thesaurusmodules. Een record mag geen `skos:inScheme` of `skos:member`
aanleveren of de beschrijving van een beheerd begrip aanvullen. Een vooraf
samengevoegde graaf biedt die broncontrole niet. Een bereikbare URI bewijst
ook geen lidmaatschap van een thesaurus.

Bewaar de oorspronkelijke invoer en de gebruikte codeversie naast de
Turtle-rapporten en het manifest van `--report-dir`. Het manifest legt
profielen, hashes, softwareversies en inferentie vast. `--reference-manifest`
controleert bij herhaling de hashes van de aangeleverde thesaurusbestanden.

## Documentatie uit dezelfde specificatie

De [modeldocumentatie](docs/README.md) wordt gegenereerd uit het volledige
applicatieprofiel, niet uit de beperktere bestandsvalidatie. De weergave
is onafhankelijk van de validatiefase:

1. **Collectiediagram:** begin bij de collectie-entiteiten en volg de relaties.
   Toon een externe doelshape als benoemd eindpunt, bijvoorbeeld
   `Serie → PlaatsShape`, met een link naar het betreffende deelmodel.
2. **Thesaurusdiagram:** toon de interne structuur van een thesaurus,
   inclusief gedeelde regels en specialisaties.
3. **Uitgeklapt diagram:** volg de relaties verder naar de relevante
   doelshapes voor analyse van het geheel.

Gebruik de moduleherkomst of `rdfs:isDefinedBy` om deelmodellen te herkennen.
Combineer eisen op één relatie in de presentatie en onderscheid alternatieve
doelen (`sh:or`) van gelijktijdige eisen. Teken niet iedere geïmporteerde
shape als losse klasse. Pas bij een onduidelijk diagram de generator aan,
niet de inhoudelijke regels.

[De documentgenerator](scripts/document.py) maakt tabellen per entiteit met
eigenschappen, cardinaliteiten, doelshapes en voorwaarden. De pagina's linken
naar voorbeelden en onderscheiden verboden van waarschuwingen. De fase volgt
uit de eerste import van de module die een regel toevoegt. De beschrijvingen
komen uit SHACL en de LDTO-ontologie. Licht complexe SPARQL-regels toe in de
shape zelf: `sh:description` heeft voorrang op de foutmelding `sh:message`.

De tests controleren de actualiteit van Markdown en PlantUML en de lokale
documentatielinks. Voor gewijzigde SVG's blijft lokaal renderen nodig.

## Open ontwerpkeuzes

- **Deelleveringen:** welke al opgeslagen records moeten bij fase B beschikbaar zijn?
- **Persoonsnamen:** bepaal de URI-systematiek, toegangsregels en afzonderlijke
  validatie van de besloten thesaurus. Publieke validatie beslist niet of een
  naam openbaar mag zijn.
- **AVG:** voeg de afzonderlijke categorie toe zodra de thesaurus die bevat.
  De archiefwettelijke grond ‘Eerbiediging persoonlijke levenssfeer’ is geen
  vervanging voor deze categorie.
- **Bestandsrollen:** bevestig de conventie `.alto.xml` en de gebruikte
  afbeeldingsextensies. Het generieke XML-formaat (`fmt/101`) bewijst niet dat
  een bestand ALTO bevat. Inhoudelijke XML-validatie valt buiten SHACL.
- **MDTO-uitwisseling:** documenteer waar conversie van taalgebonden teksten
  en overerving van metadata tussen aggregatieniveaus nog afspraken vereisen.
