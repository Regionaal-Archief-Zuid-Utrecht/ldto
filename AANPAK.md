# Voorstel: informatiemodellen, validatie en documentatie van het RAZU e-depot

**Status: ontwerpvoorstel.** Dit document beschrijft de beoogde werkwijze en
het [stappenplan](#stappenplan). De [README](README.md) beschrijft de huidige
gereedschappen. De namen en SHACL-fragmenten hieronder zijn voorbeelden, geen
tweede specificatie van het model.

**Uitgangspunt: één informatiemodel per informatiesoort.** Leg iedere eis
één keer vast. Gebruik diezelfde specificatie voor validatie en voor het
genereren van klassendiagrammen en leesbare documentatie. Bij het valideren
van een los bestand verandert niet het model, maar wat we ervan kunnen toetsen.

## Wat leggen we waar vast?

| Onderdeel | Vraag | Bron |
| --- | --- | --- |
| Ontologie | Wat betekenen de klassen en eigenschappen? | [LDTO](def/ldto.ttl), afgeleid van MDTO, en aanvullende vocabularia zoals Schema.org, SKOS, BAG en PREMIS |
| Applicatieprofiel | Wat vereisen, accepteren of verbieden we voor deze informatiesoort? | Algemene en collectiespecifieke [SHACL-shapes](shacl/) |
| Thesaurus | Wat is een geldige plaats, actor, publicatie of andere referentie-entiteit? | Zelfstandige [thesaurusmodules](shacl/thesauri/) en beheerde RDF-data |
| Validatieprofiel | Welke regels kunnen we met de beschikbare gegevens toetsen? | Combinatie van modules via `owl:imports` |
| Documentatie | Hoe leggen we het model aan mensen uit? | Gegenereerde diagrammen en tabellen, met getoetste [voorbeelden](examples/) |

Het voorstel gaat over de beschikbaarheid van gegevens bij validatie.
Dat is een andere vraag dan de conformiteitsniveaus in [PRINCIPLES.md](PRINCIPLES.md).

## Validatie bij ingest

Een levering bestaat uit RDF-bestanden met elk een entiteit met een eigen URI
en eventueel bijbehorende blank nodes. Een verwijzing naar een URI zegt op
zichzelf niets over het bestaan of type van de doelentiteit.

| Fase | Beschikbare data | Wat toetsen we aanvullend? |
| --- | --- | --- |
| A. Bestand | Eén bestand met zijn blank nodes | Verplichte en verboden eigenschappen, cardinaliteiten, datatypes, classificaties, inline structuren en vorm van verwijzingen |
| B. Collectie | De samengevoegde records | Bestaan en type van interne doelen, aggregatieniveaus, hiërarchie en ongewenste cycli |
| C. Integraal | De collectie met de relevante versies van beheerde thesauri | Lidmaatschap van de juiste lijst en de vereiste eigenschappen van de doelentiteiten |

Elke fase neemt de regels van de vorige fase mee. Een bestand dat A doorstaat
is dus nog niet goedgekeurd voor ingest. Rapporteer fouten in A per bronbestand.
Gebruik voor B de samengevoegde RDF die ook voor de triplestore wordt gemaakt.
Houd blank nodes uit verschillende bestanden bij het samenvoegen gescheiden.
Bij een deellevering moeten we vooraf bepalen welke bestaande records ook
beschikbaar moeten zijn om interne verwijzingen te controleren.

B en C kunnen in één ronde draaien als alle benodigde gegevens beschikbaar
zijn. Houd wel zichtbaar of een fout in een record, een interne relatie of
een externe verwijzing zit.

## Regels hergebruiken met benoemde shapes

Geef een relatie die in meerdere fasen wordt gecontroleerd een eigen
`sh:PropertyShape` met een stabiele IRI. Een volgende module kan dan eisen
toevoegen aan **dezelfde** property shape. Voor lokale eigenschappen die
nergens anders worden uitgebreid volstaat een blank node.

Voorbeeld voor fase A, in het krantenmodel:

```turtle
ldto_sh:SerieShape
    sh:property ldto_sh:KrantDekkingInRuimteShape .

ldto_sh:KrantDekkingInRuimteShape
    a sh:PropertyShape ;
    sh:name "Dekking in ruimte"@nl ;
    sh:description "Het verspreidingsgebied van de krant."@nl ;
    sh:path ldto:dekkingInRuimte ;
    sh:minCount 1 ;
    sh:nodeKind sh:IRI ;
    sh:pattern "^https://data\\.razu\\.nl/id/locatie/" .
```

Voorbeeld voor fase C, in de module voor externe verwijzingen:

```turtle
ldto_sh:KrantDekkingInRuimteShape
    sh:node ldto_sh:PlaatsShape .
```

De validator voegt beide grafen samen. Pad, cardinaliteit en beschrijving
hoeven niet opnieuw te worden vastgelegd. De controle van de doelshape wordt
pas geladen als ook die shape en de thesaurusgegevens beschikbaar zijn.
Voor interne relaties werkt dit in fase B op dezelfde manier, bijvoorbeeld
voor `ldto:isOnderdeelVan` van een aflevering naar een Serie.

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
  bekend is, inclusief uitbreidingen. Leg vast welke ernst de ingest blokkeert.
- Gebruik SHACL Core waar mogelijk en SHACL-SPARQL waar complexere selecties
  of controles dat vereisen.

## Thesauri als zelfstandige deelmodellen

Beheer en valideer elke lijst ook los van de collecties. De thesaurus
definieert de soorten entiteiten; de collectie bepaalt welke soort voor een
bepaalde relatie geschikt is. Gebruik algemene SKOS-regels alleen voor
entiteiten die daadwerkelijk SKOS-concepten zijn.

### Locatiemodel: plaatsen en adressen

Plaatsen en adressen krijgen elk een eigen `skos:ConceptScheme` en behouden
hun eigen URI-ruimte (`/id/locatie/` en `/id/adres/`). Ze delen de basis
`LocatieShape`. Een adres is daarmee niet automatisch een `schema:Place` en
kan niet als verspreidingsgebied van een krant dienen.

| Shape | Hergebruik en aanvullende eisen |
| --- | --- |
| `ConceptShape` | Algemene regels voor begrippen, waaronder label en lijstlidmaatschap |
| `LocatieShape` | `ConceptShape` plus `skos:Concept`, `ldto:Locatie` en `schema:name` naast `skos:prefLabel` |
| `PlaatsShape` | `LocatieShape` plus `schema:Place`, lidmaatschap van de locatiethesaurus en een representatieve geometrie |
| `WoonplaatsEntryShape` | `PlaatsShape` plus `bag:Woonplaats`, BAG-identificatie, bijbehorende `skos:exactMatch` en `schema:isPartOf` |
| `AdresShape` | `LocatieShape` plus `schema:PostalAddress`, lidmaatschap van de adresthesaurus, `bag:ligtAan` en `bag:ligtIn` |
| `BAGAdresShape` | `AdresShape` plus `bag:Nummeraanduiding`, BAG-identificatie en bijbehorende `skos:exactMatch` |
| `HistorischAdresShape` | `AdresShape` zonder BAG-nummeraanduiding, met een aanbevolen toelichting in `skos:note` |

### Grens tussen bouwdossier en adresthesaurus

Het dossier bevat het verblijfsobject als **blank node**. De geometrie van
het verblijfsobject blijft in het dossier. `schema:address` verwijst met een
IRI naar de adresthesaurus; de adresbeschrijving staat uitsluitend daar.

```turtle
# Fragment van het bouwdossier
<urn:voorbeeld:dossier> ldto:dekkingInRuimte [
    a ldto:Locatie, bag:Verblijfsobject ;
    schema:address <https://data.razu.nl/id/adres/0321200000005558>
    # Overige gegevens van het verblijfsobject, waaronder geo:hasGeometry
] .
```

De adresthesaurus bevat ook de openbare ruimte als blank node. Zowel het
adres als de openbare ruimte verwijst via `bag:ligtIn` naar de locatiethesaurus.
Bij een historisch adres kan dat een historische plaats zonder BAG-typering
zijn. Behoud de [URI-systematiek voor BAG-adressen en historische adressen](examples/bouwdossiers/README.md#normalisatieregel-en-hash).

Bij bestandsvalidatie controleren we de blank node en de vorm van de
adresverwijzing. Bij integrale validatie controleren we of het adres in de
beheerde adresthesaurus voorkomt en voldoet aan de juiste adresvariant.

## Krantenpilot: inhoudelijke besluiten

Deze besluiten zijn de basis voor de uitwerking in SHACL en testdata. Ze
beschrijven niet wat de huidige validator al afdwingt. Zodra de specificatie
deze keuzes vastlegt, vervangen we de uitwerking hier door links naar de
gegenereerde modeldocumentatie.

### Hiërarchie en dekking

- Alleen Archief (collectie), Serie (krantentitel) en Archiefstuk (aflevering)
  zijn toegestaan. Het Archief heeft geen ouder. Elke Serie hoort bij precies
  één Archief en elk Archiefstuk bij precies één Serie.
- Alleen de Serie heeft `ldto:dekkingInRuimte`. Die verwijst naar een of meer
  plaatsen in het verspreidingsgebied. Een plaats uit de locatiethesaurus
  (`PlaatsShape`) volstaat; een BAG-woonplaats is niet vereist.
- `ldto:dekkingInTijd` beschrijft het materiaal dat het RAZU in de collectie
  heeft, niet noodzakelijk de volledige verschijningsperiode van de krant.

### Gebruiksbeperkingen per aflevering

Elke krantenaflevering vermeldt precies twee gebruiksbeperkingen: één
auteursrechtelijke en één archiefwettelijke. Deze aantallen horen in het
krantenprofiel, niet in de LDTO-kern. Andere informatiesoorten kunnen andere
eisen stellen. De thesaurus groepeert de typen per `skos:Collection`.
De collectie verwijst met `skos:member` naar het **type** van de beperking,
niet naar de `ldto:BeperkingGebruikGegevens` van de aflevering.

| Categorie | URI van de beheerde `skos:Collection` |
| --- | --- |
| Auteursrecht | `https://data.razu.nl/id/beperkinggebruiktype/3e82de530014486e637ea9257088ccea` |
| Archiefwet (`Openbaarheid`) | `https://data.razu.nl/id/beperkinggebruiktype/45d3fea5c7895348590a22f5134fd2d7` |

In fase A controleren we het aantal beperkingen (`[2]`) en de vorm van hun
`ldto:beperkingGebruikType`. In fase C moet elke beperking via haar type aan
precies één van beide collecties toe te wijzen zijn, met één beperking per
collectie. Controleer rechtstreeks lidmaatschap via `skos:member` zonder de
ledenlijsten over te nemen in de SHACL.

### Pagina's en bestanden

Een pagina is geen apart informatieobject op niveau Component. De combinatie
van de aflevering (`ldto:isRepresentatieVan`) en `schema:position` op de
bestanden duidt de pagina aan. De volgorde begint per aflevering bij 1 en
staat los van de gedrukte paginanummers.

Elke pagina heeft één of meer afbeeldingen en precies één ALTO-XML-bestand.
Meerdere bestanden op dezelfde positie zijn dus normaal. Controleer in fase A
de positie op het bestand en in fase B de volgorde en de aantallen per
aflevering en positie. Gebruik `schema:numberOfPages` van de aflevering om
ook geheel ontbrekende pagina's te kunnen signaleren.

De bestandsformatenlijst registreert ALTO als generiek XML:
`https://data.razu.nl/id/bestandsformaat/63e8775df9a69fa0aadbb461fafe4c1e`
(PRONOM `fmt/101`, `skos:notation "xml"`). Het formaat alleen bewijst dus
niet dat een bestand ALTO bevat. De [pilot](examples/kranten/README.md#validatie-in-drie-fasen)
gebruikt voorlopig ook de uitgang `.alto.xml`. Bevestig deze naamconventie
en de gebruikte afbeeldingsextensies voordat we ze als definitief beschouwen.
Voor controle van de inhoud is toegang tot het XML-bestand zelf nodig.

### Bibliografische beschrijving

`schema:PublicationIssue` en de optionele `schema:PublicationVolume` blijven
blank nodes binnen de beschrijving van de aflevering. Ze krijgen geen eigen
URI en worden niet als zelfstandige thesaurus-entiteiten beheerd. De
`PublicationVolume` is optioneel (`[0..1]`), maar heeft indien aanwezig
precies één `schema:volumeNumber` (`[1]`). De krant zelf (`schema:Newspaper`)
heeft wel een beheerde URI.

## Modules en imports

Huidige indeling. Open voor de uitvoerbare profielen het [overzicht per fase](docs/README.md).

```text
shacl/
  ldto-core.ttl                 algemene LDTO-regels
  ldto-newspapers.ttl           A: bestand
  ldto-newspapers-collectie.ttl B: collectie
  ldto-bouwdossiers.ttl         A: bestand
  common/                       gedeelde geometrie
  thesauri/                     begrippen, locaties, adressen, actoren, publicaties, ...
  collections/
    newspapers/
      model.ttl                 lokaal toetsbare regels
      relaties.ttl              aanvullende interne relatie-eisen
      koppelingen.ttl           koppelingen naar doelshapes in thesauri
  integraal/                    C: integraal
    ldto-newspapers-integraal.ttl
    ldto-bouwdossiers-integraal.ttl
```

Voor kranten is de keten van `owl:imports` geïmplementeerd met de bestaande
profielpaden en de [drie modules](shacl/collections/newspapers/):

| Profiel | Importeert |
| --- | --- |
| `newspapers` | Kern en krantenmodel |
| `newspapers-collectie` | `newspapers` en interne relaties |
| `newspapers-integraal` | `newspapers-collectie`, koppelingen en de thesaurusmodules voor begrippen, publicaties, plaatsen en actoren |

`thesauri-plaats` is het gedeelde deel van de locatiethesaurus, geen tweede
thesaurus. `thesauri-locatie` voegt de BAG-eisen voor woonplaatsen toe.
Alleen de volledige locatiethesaurus en bouwdossiers toetsen die extra eisen.

Elke module importeert haar eigen afhankelijkheden. Zo kan de locatiemodule
de begrippenmodule hergebruiken. Laat [de validator](scripts/validate.py)
en [de diagramgenerator](scripts/draw.py) dezelfde imports recursief en
lokaal oplossen. Meld ontbrekende imports en ongedefinieerde doelshapes als
fout. Genereer zo nodig een samengevoegd SHACL-bestand voor andere validators.

## Thesaurusgegevens en reproduceerbaarheid

`owl:imports` voegt **regels** toe aan de shapes graph, niet de **gegevens**
aan de data graph. Voor fase C moeten we de bijbehorende thesaurusgegevens
afzonderlijk aanbieden. Valideer de beheerde lijsten voor gebruik en leg vast
welke versie de ingest gebruikt.

Een aangeleverd record kan zelf typeringen en `skos:inScheme` bevatten.
Een controle op de samengevoegde graaf bewijst daarom niet dat een URI in de
beheerde bron voorkomt. Controleer dit bijvoorbeeld met een URI-index per
beheerde lijst of met afzonderlijke named graphs en een geschikte query.
Een HTTP-bereikbaarheidscontrole vervangt deze controle niet.

Bewaar per ingest het profiel, de modelversie of Git-revisie, de versies van
de thesaurusgegevens, de validatorversie, de inferentie-instellingen en het
validatierapport, bij voorkeur ook als RDF.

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

## Stappenplan

Start met kranten als pilot. Toets de aanpak daarna aan bouwdossiers voordat
we haar verder uitrollen.

1. **Krantenmodel vaststellen.** Toets de [inhoudelijke besluiten](#krantenpilot-inhoudelijke-besluiten)
   aan de huidige shapes en voorbeelden. Vul de URI van de archiefwettelijke
   collectie aan en bepaal welke formaten als afbeelding tellen en hoe we
   ALTO onderscheiden van andere XML-bestanden.
2. **Locatiethesaurus modelleren.** Werk plaats, woonplaats en adres uit als
   zelfstandig valideerbare shapes met herbruikbare eisen.
3. **Validatieprofielen samenstellen.** Splits lokale eisen, interne relaties
   en externe verwijzingen met benoemde property shapes en imports.
4. **Samenhangende voorbeelddata maken.** Neem een collectie, titel, aflevering,
   bestand en bijbehorende lijstgegevens op. Voeg negatieve gevallen toe:
   ontbrekende Serie, verkeerd aggregatieniveau, verkeerde lijst en ongeschikte
   doelentiteit. Leg vast in welke fase elk geval moet falen.
5. **Validator uitbreiden.** Ondersteun afzonderlijke bestanden, samengevoegde
   records en versiegebonden thesaurusgegevens. Controleer dat een kale verwijzing
   in A mag slagen maar bij een ontbrekend doel in B of C faalt.
6. **Diagramgenerator aanpassen.** Maak de compacte, zelfstandige en uitgeklapte
   weergaven. Controleer dat één relatie niet onbedoeld dubbel wordt getekend.
7. **Leesbare documentatie genereren.** Publiceer tabellen, diagrammen en
   voorbeelden samen en automatiseer controles op actualiteit.
8. **Toetsen aan bouwdossiers.** Hergebruik de deelmodellen en controleer met
   onder meer een verblijfsobject dat een gewone plaats niet volstaat waar een
   BAG-adres vereist is.
