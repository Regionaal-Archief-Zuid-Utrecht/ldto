# Architectuur van de informatiemodellen van het RAZU e-depot

[Start](README.md) · [Van MDTO naar LDTO](def/README.md) · [Modeldocumentatie](docs/README.md)

Wat hebben een krantenaflevering en een bouwtekening gemeen? Van beide
willen we bijvoorbeeld weten welke gebruiksbeperkingen gelden. Maar alleen
bij de krantenaflevering willen we vastleggen bij welke krantentitel die hoort.

Voor iedere **informatiesoort**, hier ook wel **collectie** genoemd, maken we
daarom een eigen informatiemodel. De modellen voor [kranten](docs/kranten/README.md)
en [bouwdossiers](docs/bouwdossiers/README.md) bouwen voort op dezelfde
[LDTO-kern](docs/core/README.md). Daarin leggen we de gemeenschappelijke eisen
vast. Per collectie voegen we de eisen toe die specifiek zijn voor die
informatiesoort.

**Wat hetzelfde betekent, beschrijven we op dezelfde manier.** Zo gebruiken
beide collecties dezelfde begrippen voor Auteursrecht en Openbaarheid.
Hoeveel beperkingen we per Archiefstuk vastleggen, verschilt per collectie.
We hergebruiken dus waar mogelijk dezelfde [thesauri](docs/thesauri/README.md).
Voor de thesauri zelf hebben we ook informatiemodellen.

Zowel de metadata als de informatiemodellen leggen we vast in RDF.
De [LDTO-ontologie](def/ldto.ttl), [afgeleid van MDTO](def/README.md),
beschrijft wat de termen betekenen. In [SHACL](shacl/) leggen we vast aan
welke eisen de metadata moeten voldoen. Diezelfde regels gebruiken we om
de RDF-bestanden te valideren en de modelpagina’s en klassendiagrammen te
genereren.

## Van informatiemodel naar validatieprofielen

Voor elke informatiesoort beschrijven en valideren we eerst de afzonderlijke
RDF-bestanden van een collectie, daarna die bestanden in onderlinge samenhang
en ten slotte de collectie in samenhang met de gekoppelde thesauri.

Met **RDF-bestand** bedoelen we hier het bestand met de metadata.
Lees het schema van boven naar beneden. Elk volgend **validatieprofiel** neemt
de regels van het vorige profiel over en voegt daar controles aan toe.

```mermaid
flowchart TD
    kern[LDTO-kern] --> bestand[Bestandsprofiel]
    lokaal[Bestandsregels] --> bestand

    bestand --> collectie[Collectieprofiel]
    relaties[Collectieregels] --> collectie

    collectie --> integraal[Integraal profiel]
    modules[Thesaurusregels en koppelingen] --> integraal

    style bestand fill:#d9ead3,stroke:#38761d,color:#18351a
    style collectie fill:#cfe2f3,stroke:#0b5394,color:#103451
    style integraal fill:#fce5cd,stroke:#b45f06,color:#542e08
```

## Wat beschrijven en valideren we per fase?

Neem de [Serie van *De Amerongsche Courant*](docs/core/README.md#aggregatieniveau).
Het RDF-bestand van de Serie verwijst naar het archief waar de Serie bij hoort
en naar de plaatsen waar de krant werd verspreid. In dat bestand zien we
**hoe** de verwijzingen zijn vastgelegd, maar niet **waar ze uitkomen**.

| Fase | Wat beschrijven we? | Wat kunnen we controleren? |
| --- | --- | --- |
| **A · Bestand** | De inhoud van elk afzonderlijk RDF-bestand van de collectie | Zijn alle verplichte eigenschappen aanwezig? Heeft de verwijzing naar het verspreidingsgebied de vorm van een locatie-URI? |
| **B · Collectie** | De samenhang tussen de RDF-bestanden van de collectie | Is het RDF-bestand van het bovenliggende informatieobject aanwezig? Heeft dat object het aggregatieniveau Archief? |
| **C · Integraal** | De collectie in samenhang met de gekoppelde thesauri | Verwijst de Serie naar een plaats of regio in de locatiethesaurus? |

Het model blijft hetzelfde. Elk volgend profiel bevat ook de regels van het
vorige. Een geldig bestand kan dus alsnog worden afgekeurd als het bijbehorende
archief ontbreekt. Zie de [profielen per fase](docs/README.md#valideren-in-drie-stappen)
en de [opdrachten voor validatie](README.md#rdf-valideren).

## Wat staat in het RDF-bestand en waarnaar verwijzen we?

Bij een bouwdossier is het verschil goed te zien. We beschrijven een
verblijfsobject met een adres en de archiefstukken die bij het dossier horen.
Die gegevens leggen we op drie verschillende manieren vast:

| Voorbeeld | Waar staat de beschrijving? | Waarom? |
| --- | --- | --- |
| Verblijfsobject | Gewoonlijk in het dossier als *blank node*. Bij specifieke openbaarheidsbeperkingen alleen een URI naar een besloten thesaurus. | In fase A controleren we de lokale beschrijving of de vorm van de verwijzing, niet de besloten gegevens. |
| Archiefstuk | In een eigen RDF-bestand. Het Archiefstuk verwijst met `ldto:isOnderdeelVan` naar de URI van het Dossier. | Beide RDF-bestanden horen bij de collectie. Hun samenhang is in fase B te controleren. |
| Adres | In de adresthesaurus. Het verblijfsobject verwijst met `schema:address` naar de adres-URI. | Verschillende dossiers kunnen dezelfde adresbeschrijving gebruiken. De validator controleert die in fase C. |

De keuze hangt af van wat we zelfstandig beheren. Zo kan een aannemer
uitsluitend als lokale vermelding in een dossier voorkomen, terwijl de
rol *Aannemer* een eigen URI heeft in de thesaurus Betrokkenheid.
Zie het [voorbeeld met een bedrijf](examples/bouwdossiers/README.md#organisatie).

Bij het samenvoegen blijven blank nodes uit verschillende bestanden gescheiden,
ook als ze toevallig dezelfde lokale naam hebben.

## Thesauri als zelfstandige deelmodellen

Valideer [thesauri](docs/thesauri/README.md) ook los van collecties. De
thesaurus beschrijft een soort entiteit. Het collectieprofiel bepaalt welke
eisen aan het doel van een specifieke relatie worden gesteld.

De [locatiethesaurus](docs/thesauri/locaties/README.md) en de
[adresthesaurus](docs/thesauri/adressen/README.md) delen `LocatieShape`, maar
hebben elk hun eigen URI-ruimte en `skos:ConceptScheme`. Een adres is daardoor
niet automatisch een geldig verspreidingsgebied van een krant. Een woonplaats
is een specialisatie binnen de locatiethesaurus, geen aparte thesaurus.

Bij een krant willen we weten of het verspreidingsgebied een geldige plaats
of regio is. Daarvoor volstaat `thesauri-plaats`. Bij bouwdossiers en bij
zelfstandige validatie van de locatiethesaurus controleren we daarnaast de
BAG-gegevens van woonplaatsen met `thesauri-locatie`.

### Waarom leveren we thesauri apart aan?

Een dossier mag niet zelf bewijzen dat *Aannemer* een geldige rol is.
Dat bewijs moet uit de beheerde thesaurus komen. Daarom controleert de
validator eerst de apart aangeleverde thesauri en voegt hij die pas daarna
aan de collectie toe. In een vooraf samengevoegde graaf is niet meer te zien
wie welke uitspraak heeft gedaan. Ook een bereikbare URI bewijst geen
lidmaatschap van een thesaurus.

## Hoe leggen we een validatie vast?

Met `--stages` stopt de validator na een afgekeurde fase. Zonder afzonderlijke
thesaurusgegevens eindigt de keten na B. Een `sh:Violation` blokkeert de
validatie; een `sh:Warning` signaleert een afwijking.

Bewaar de oorspronkelijke invoer en de gebruikte codeversie naast de
Turtle-rapporten en het manifest van `--report-dir`. Het manifest legt
profielen, hashes, softwareversies en inferentie vast. `--reference-manifest`
controleert bij herhaling de hashes van de aangeleverde thesaurusbestanden.

## Documentatie uit dezelfde specificatie

```mermaid
flowchart TD
    profiel[Gekozen validatieprofiel] --> validatie[Validatie]
    bestanden[RDF-bestanden van de collectie] --> validatie
    data[Beheerde thesaurusgegevens] -->|alleen bij integrale validatie| validatie

    integraal[Integraal profiel] --> diagram[Klassendiagram van het model]
    integraal --> pagina[Modelpagina]
    ontologie[LDTO-ontologie] -->|definities| pagina
    diagram --> pagina

    style integraal fill:#fce5cd,stroke:#b45f06,color:#542e08
```

De [vier diagrammen per collectie](docs/README.md#welk-diagram-kies-je)
verschillen in bronprofiel of detailniveau. Beide modeldiagrammen gebruiken het
integrale profiel. Het compacte model stopt bij een verwijzing naar een
thesaurus; het uitgeklapte model volgt ook de relaties binnen de relevante
deelmodellen. De profieldiagrammen gebruiken alleen de imports van het
bestandsprofiel (A) of het collectieprofiel (A en B). Een zelfstandig
thesaurusdiagram toont de structuur van die thesaurus, los van een collectie.

[De documentgenerator](scripts/document.py) maakt tabellen per entiteit met
eigenschappen, cardinaliteiten, doelshapes en voorwaarden. De pagina's linken
naar voorbeelden en onderscheiden verboden van waarschuwingen. De fase volgt
uit de eerste import van de module die een regel toevoegt. De beschrijvingen
komen uit SHACL en de LDTO-ontologie.

### Aanleverspecificaties voor gemeenten

De README’s ondersteunen de ontwikkeling en het beheer van het e-depot en de
informatiemodellen. Een aanleverspecificatie moet juist **zonder die README’s**
te gebruiken zijn. In de [aanleverspecificatie voor bouwdossiers](docs/bouwdossiers/aanleverspecificatie.md)
staan daarom herkenbare gegevens en voorbeelden in plaats van technische veldnamen.

Een RAZU-adviseur en de gemeente brengen samen in kaart welke bronvelden bij
welke gegevens in de aanleverspecificatie horen. Zo ontstaat de mapping naar
het LDTO-model. Welke velden een gemeente gebruikt en wie ontbrekende gegevens
aanvult, leggen ze per overdracht vast, niet als algemene eisen in het model.

De [tekst voor gemeenten](scripts/bouwdossiers.aanlevering.md.in) bepaalt de
selectie, volgorde, toelichting en voorbeelden. De documentgenerator vult
de kolom *In het e-depot* in vanuit het integrale profiel. Zo verwijst
`{{DossierShape ldto:identificatie}}` naar het kenmerk op dossierniveau.
Een derde term, zoals `AuteursrechtShape`, selecteert het minimum voor die
categorie. Ontbreekt een gekoppelde regel, dan stopt de generatie. Controleer
bij nieuwe modeleisen ook of ze in de gemeentelijke lijst thuishoren.

## Hoe verschillen de collectiemodellen?

### Bouwdossiers

De [archivistische hiërarchie](docs/bouwdossiers/profiel-collectie.svg) laat een
Serie tussen Archief en Dossier toe, zonder die tussenlaag op te leggen.
Het Dossier verbindt de beschrijving van het bouwwerk met de betrokkenen;
de afzonderlijke Archiefstukken kunnen verschillende gebruiksvoorwaarden hebben.

#### Betrokkenen bij bouwdossiers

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

#### Gebruiksbeperkingen bij bouwdossiers

Bij de overdracht vragen we afzonderlijk naar beperkingen op grond van de
Auteurswet, de AVG en de Archiefwet. Per beperking moet duidelijk zijn of
die geldt voor het hele Dossier of voor specifieke Archiefstukken. De
aanleverspecificatie vraagt ook naar de grond, voorwaarden en termijn.

De automatische controles dekken deze uitvraag nog niet volledig. De SHACL
staat beperkingen op dossierniveau toe, maar vereist daar geen minimum.
Een beperking bij het Dossier vervangt de vastlegging per Archiefstuk niet.
Voor de AVG ontbreekt nog een afzonderlijke categorie in de thesaurus.

Ieder Archiefstuk vermeldt minstens één status voor Auteursrecht en minstens
één voor Openbaarheid (Archiefwet). Er is geen bovengrens. De twee collecties
zijn [gedeeld met kranten](shacl/common/ldto-gebruiksbeperkingen.ttl), de
[minima per categorie](shacl/collections/bouwdossiers/koppelingen.ttl) niet.

#### Grens tussen bouwdossier en adres

Doorgaans beschrijft het Dossier via `ldto:dekkingInRuimte` een
`bag:Verblijfsobject` als blank node. Via
`schema:address` verwijst het naar een adres in de adresthesaurus. Dat adres
verwijst via `bag:ligtIn` naar de locatiethesaurus. Historische adressen
hoeven geen actuele BAG-identificatie te hebben. Zie de
[normalisatie van adres-URI’s](examples/bouwdossiers/README.md#normalisatieregel-en-hash).

Bij specifieke openbaarheidsbeperkingen staat de hele locatiebeschrijving
in een besloten thesaurus. `ldto:dekkingInRuimte` verwijst dan naar de URI
van het verblijfsobject, niet naar de adres-URI. De adreskoppeling en de
geometrie staan dus niet in het openbare dossier. Ook bij integrale validatie
haalt de publieke validator deze locatie niet op.

### Kranten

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
niet naar de vastlegging op een Archiefstuk. De [krantenregels](shacl/collections/kranten/koppelingen.ttl)
stellen andere aantalseisen dan de bouwdossierregels. Die verschillen horen
niet in de kern.

## Technische afspraken voor modelbeheer

### Metadata vastleggen in RDF

- **Relaties.** Leg de richting van kind naar ouder vast met
  `ldto:isOnderdeelVan` en van bestand naar informatieobject met
  `ldto:isRepresentatieVan`. De omgekeerde richting is afleidbaar.
- **Type, niveau en soort.** `rdf:type` geeft aan wat een entiteit is, bijvoorbeeld
  een `ldto:Informatieobject`. `ldto:aggregatieniveau` bepaalt waar het in de
  hiërarchie staat en welke aanvullende regels gelden. `ldto:classificatie`
  beschrijft de soort. Een entiteit kan meerdere RDF-typen hebben.
- **Lokale beschrijvingen.** Geef een blank node waar passend een betekenisvol
  `rdfs:label`. Vervang een blank node niet zonder meer door een URI:
  `sh:BlankNode` en `sh:IRI` zijn verschillende eisen.
- **Tekstwaarden.** Gebruik een taalcode waar het profiel dat toelaat.
  `"tekst"@nl` is een `rdf:langString`, niet de `xsd:string` die sommige
  eigenschappen vragen.
- **Externe koppelingen.** Gebruik waar mogelijk een bestaande woordenschat.
  Leg koppelingen met bijvoorbeeld het NDE Termennetwerk of Wikidata bij het
  beheerde begrip vast, niet opnieuw in elk RDF-bestand.

### Modules en imports

De [profielen per fase](docs/README.md#valideren-in-drie-stappen) zijn de
ingangen voor validatie. De kern en de modules in [common](shacl/common/)
bevatten gedeelde regels. De [krantenmodules](shacl/collections/kranten/)
en [bouwdossiermodules](shacl/collections/bouwdossiers/) vullen deze aan.
De lokale bouwdossierregels staan rechtstreeks in het [bestandsprofiel](shacl/ldto-bouwdossiers.ttl).
`relaties.ttl` voegt interne controles toe, `koppelingen.ttl` de eisen aan
verwijzingen naar beheerde begrippen.

De [validator](scripts/validate.py), [diagramgenerator](scripts/draw.py) en
[documentgenerator](scripts/document.py) volgen dezelfde lokale `owl:imports`.
Ontbrekende imports en ongedefinieerde doelshapes zijn fouten.

`owl:imports` laadt regels, geen gegevens. Lever de beheerde gegevens apart
aan met `--thesauri`. De RDF-bestanden van de collectie mogen geen `skos:inScheme` of `skos:member`
aanleveren of de beschrijving van een beheerd begrip aanvullen.

### Regels hergebruiken met benoemde shapes

Geef een relatie die in meerdere fasen wordt gecontroleerd een eigen
`sh:PropertyShape` met een stabiele IRI. Een volgende module kan dan eisen
toevoegen aan **dezelfde** property shape. Voor lokale eigenschappen die
nergens anders worden uitgebreid volstaat een blank node.

Voorbeeld: het [krantenmodel](shacl/collections/kranten/model.ttl) legt in
fase A vast hoe een Serie naar haar verspreidingsgebied verwijst. In fase C
voegt de [koppelmodule](shacl/collections/kranten/koppelingen.ttl) aan
dezelfde `KrantDekkingInRuimteShape` een controle met `PlaatsShape` toe.
Voor interne relaties gebeurt dit in fase B, bijvoorbeeld bij de
[ouder van een aflevering](shacl/collections/kranten/relaties.ttl).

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

### Documentatie onderhouden

Licht complexe SPARQL-regels toe in de shape zelf: `sh:description` heeft
voorrang op de foutmelding `sh:message`. Combineer in een diagram eisen op
dezelfde relatie en onderscheid alternatieve doelen (`sh:or`) van gelijktijdige
eisen. Pas bij een onduidelijke weergave de generator aan, niet de inhoudelijke
regels.

De tests controleren de actualiteit van Markdown en PlantUML en de lokale
documentatielinks. Voor gewijzigde SVG’s blijft [lokaal renderen](README.md#modelbeheer) nodig.

## Open ontwerpkeuzes

- **Deelleveringen:** welke al opgeslagen RDF-bestanden moeten bij fase B beschikbaar zijn?
- **Besloten bouwdossierlocaties:** welke openbaarheidsbeperkingen vereisen
  een URI in plaats van een blank node? Hoe identificeren en valideren we de
  verblijfsobjecten in de besloten thesaurus?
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
