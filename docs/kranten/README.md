# Kranten

> Automatisch gegenereerd door scripts/document.py op 2026-12-22 14:00:52 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../README.md) · [Voorbeeld](../../examples/kranten/README.md) · [Diagram openen](model.svg)

## Welk diagram kies je?

**Vier diagrammen, drie validatiefasen.** De twee modeldiagrammen gebruiken hetzelfde integrale profiel. Alleen het detailniveau verschilt. De twee profieldiagrammen tonen wat je al kunt toetsen zonder thesauri.

| Diagram | Fasen | Wat zie je? |
| --- | --- | --- |
| [Compact model](model.svg) | A + B + C | De collectie met verwijzingen naar thesauri. Begin hier voor het overzicht. |
| [Uitgeklapt model](model-uitgeklapt.svg) | A + B + C | Ook de eigenschappen en relaties van de relevante thesaurusbegrippen. |
| [Bestandsprofiel](profiel-bestand.svg) | A | De structuur van één RDF-bestand, inclusief lokale blank nodes. |
| [Collectieprofiel](profiel-collectie.svg) | A + B | De RDF-bestanden van de collectie in samenhang, inclusief de archivistische hiërarchie. |

Open de compacte SVG rechtstreeks om via `«referentie»` door te klikken naar een beschikbaar thesaurusdiagram. Raadpleeg de tabellen voor regels die niet in het diagram passen, zoals SPARQL-controles.

## Compact model

![Klassendiagram: Kranten](model.svg)

## Inhoud

- [Validatieregels](#validatieregels)
- [Archief](#archiefshape)
- [Archiefstuk](#archiefstukshape)
- [Beheerd begrip](#conceptshape)
- [Bronbestand](#bronbestandshape)
- [Locatie (thesaurus)](#locatieshape)
- [ObjectShape](#objectshape)
- [Plaatsgeometrie](#plaatsgeometrieshape)
- [Serie](#serieshape)
- [ldto:Actor](#actorschemeentryshape)
- [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape)
- [ldto:Bestand](#bestandshape)
- [ldto:ChecksumGegevens](#checksumgegevensshape)
- [ldto:DekkingInTijdGegevens](#dekkingintijdgegevensshape)
- [ldto:IdentificatieGegevens](#identificatiegegevensshape)
- [ldto:Informatieobject](#informatieobjectshape)
- [ldto:TermijnGegevens](#termijngegevensshape)
- [premis:File](#premisfileshape)
- [schema:Newspaper](#newspapershape)
- [schema:Place](#plaatsshape)
- [schema:PublicationIssue](#publicationissueshape)
- [schema:PublicationVolume](#publicationvolumeshape)
- [skos:ConceptScheme](#conceptschemeshape)
- [Actor (verwijzing)](#actorrefshape)
- [Aggregatieniveau (verwijzing)](#aggregatieniveaurefshape)
- [Algoritme (verwijzing)](#algoritmerefshape)
- [BeperkingGebruikType (verwijzing)](#beperkinggebruiktyperefshape)
- [Bestandsformaat (verwijzing)](#bestandsformaatrefshape)
- [Classificatie (verwijzing)](#classificatierefshape)
- [DekkingInTijdType (verwijzing)](#dekkingintijdtyperefshape)
- [Locatie (verwijzing)](#locatierefshape)
- [Newspaper (verwijzing)](#newspaperrefshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

De kolom **Fase** vermeldt wanneer eisen worden toegevoegd. Elke volgende fase behoudt de eerdere eisen. Volg **Ook van toepassing** voor de geërfde eigenschappen.

### A · Bestand

Profiel: [`kranten`](../../shacl/ldto-kranten.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| ComponentShape | [Verboden](../../shacl/collections/kranten/model.ttl) | Het aggregatieniveau Component is niet toegestaan bij kranten. |
| DossierShape | [Verboden](../../shacl/collections/kranten/model.ttl) | Een krantencollectie heeft geen dossierniveau. |
| [Archief](#archiefshape) · `ldto:beperkingGebruik` | [Waarschuwing](../../shacl/collections/kranten/model.ttl) | beperkingGebruik hoort in een krantencollectie alleen bij de aflevering (Archiefstuk). |
| [Archiefstuk](#archiefstukshape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [Serie](#serieshape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [Serie](#serieshape) · `ldto:beperkingGebruik` | [Waarschuwing](../../shacl/collections/kranten/model.ttl) | beperkingGebruik hoort in een krantencollectie alleen bij de aflevering (Archiefstuk). |
| [ldto:Bestand](#bestandshape) | [Eis](../../shacl/ldto-core.ttl) | Breedte en hoogte worden samen opgegeven of allebei weggelaten. |
| [ldto:IdentificatieGegevens](#identificatiegegevensshape) · `rdfs:label` | [Waarschuwing](../../shacl/ldto-core.ttl) | Een rdfs:label is niet verplicht maar wel gewenst: geef het kenmerk context voor de gebruiker, bijvoorbeeld 'Inventarisnr. 325'. |
| [schema:PublicationIssue](#publicationissueshape) | [Eis](../../shacl/collections/kranten/model.ttl) | Aflevering en jaargang moeten naar dezelfde krant verwijzen. |
| [schema:PublicationIssue](#publicationissueshape) · `schema:isPartOf` | [Eis](../../shacl/collections/kranten/model.ttl) | Een aflevering hoort bij een krant (publicatie-IRI) en eventueel bij een jaargang. |

### B · Collectie

Profiel: [`kranten-collectie`](../../shacl/ldto-kranten-collectie.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Archiefstuk](#archiefstukshape) | [Eis](../../shacl/collections/kranten/relaties.ttl) | Bestanden bij dezelfde aflevering en positie vormen één pagina. Per pagina is precies één ALTO-XML en minstens één afbeelding vereist. De controle gebruikt de bestandsnaam en het geregistreerde formaat, niet de inhoud. |
| [Archiefstuk](#archiefstukshape) | [Eis](../../shacl/collections/kranten/relaties.ttl) | De publicatie-URI van de Serie is dezelfde als die van de aflevering. |
| [Archiefstuk](#archiefstukshape) | [Eis](../../shacl/collections/kranten/relaties.ttl) | Tel de verschillende paginaposities per aflevering. Ze vormen de reeks van 1 tot en met schema:numberOfPages, ongeacht de gedrukte paginanummers. |
| [Archiefstuk](#archiefstukshape) · `ldto:isOnderdeelVan` | [Eis](../../shacl/collections/kranten/relaties.ttl) | De ouder van een aflevering moet een aanwezige Serie zijn. |
| [Serie](#serieshape) · `ldto:isOnderdeelVan` | [Eis](../../shacl/collections/kranten/relaties.ttl) | De ouder van een krantentitel moet een aanwezig Archief zijn. |
| [ldto:Bestand](#bestandshape) · `ldto:isRepresentatieVan` | [Eis](../../shacl/collections/kranten/relaties.ttl) | Een krantenbestand moet een aanwezige aflevering representeren. |

### C · Integraal

Profiel: [`kranten-integraal`](../../shacl/integraal/ldto-kranten-integraal.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Archiefstuk](#archiefstukshape) · `ldto:beperkingGebruik` | [Eis](../../shacl/collections/kranten/koppelingen.ttl) | Een aflevering heeft precies één archiefwettelijke beperking. |
| [Archiefstuk](#archiefstukshape) · `ldto:beperkingGebruik` | [Eis](../../shacl/collections/kranten/koppelingen.ttl) | Een aflevering heeft precies één auteursrechtelijke beperking. |
| [Archiefstuk](#archiefstukshape) · `ldto:beperkingGebruik` | [Eis](../../shacl/collections/kranten/koppelingen.ttl) | Het beperkingstype is via skos:member rechtstreeks lid van precies één van de collecties Auteursrecht en Openbaarheid. |
| [Beheerd begrip](#conceptshape) · `skos:prefLabel` | [Eis](../../shacl/thesauri/ldto-thesauri-begrippen.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |
| [Locatie (thesaurus)](#locatieshape) · `schema:name` | [Eis](../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) | Een locatie heeft een naam met taalcode, minstens in het Nederlands. |
| [ldto:Bestand](#bestandshape) | [Eis](../../shacl/collections/kranten/koppelingen.ttl) | De extensie van het paginabestand past niet bij skos:notation van het bestandsformaat. |

## Entiteiten en verwijzingen

<a id="archiefshape"></a>

### Archief

aggregatieniveau = Archief

[`ArchiefShape`](../../shacl/ldto-core.ttl) · [model.ttl](../../shacl/collections/kranten/model.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen (A · Bestand): `ldto:Informatieobject`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | A, C | [0..*] | [ldto:Actor](#actorschemeentryshape) | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>Verwijzing: [Actor (verwijzing)](#actorrefshape) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | A | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Dekking in ruimte<br>`ldto:dekkingInRuimte` | A | **Verboden** | — | Alleen een Serie heeft een verspreidingsgebied. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A | **Verboden** | — | — |

<a id="archiefstukshape"></a>

### Archiefstuk

aggregatieniveau = Archiefstuk

[`ArchiefstukShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl) · [model.ttl](../../shacl/collections/kranten/model.ttl) · [relaties.ttl](../../shacl/collections/kranten/relaties.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen (A · Bestand): `ldto:Informatieobject`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Hoofdonderwerp<br>`schema:mainEntity` | A | [1] | [schema:PublicationIssue](#publicationissueshape) | — |
| Archiefvormer<br>`ldto:archiefvormer` | A | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | A, C | [2] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject.<br>Het beperkingstype is via skos:member rechtstreeks lid van precies één van de collecties Auteursrecht en Openbaarheid.<br>[1] via `ldto:beperkingGebruikType` / ^`skos:member` naar [beperkinggebruiktype/3e82de53…](https://data.razu.nl/id/beperkinggebruiktype/3e82de530014486e637ea9257088ccea)<br>[1] via `ldto:beperkingGebruikType` / ^`skos:member` naar [beperkinggebruiktype/45d3fea5…](https://data.razu.nl/id/beperkinggebruiktype/45d3fea5c7895348590a22f5134fd2d7) |
| Betrokkene<br>`ldto:betrokkene` | A | **Verboden** | — | Betrokkene wordt bij kranten niet gebruikt. |
| Classificatie<br>`ldto:classificatie` | A | [1..*] | [Classificatie (verwijzing)](#classificatierefshape) | Ordening van informatieobjecten in een logisch verband, zoals vastgelegd in een classificatieschema.<br>vereist: [soort/30d2cbfa…](https://data.razu.nl/id/soort/30d2cbfabc5d7cf795d3ddb00b1e8260) |
| Dekking in ruimte<br>`ldto:dekkingInRuimte` | A | **Verboden** | — | Alleen een Serie heeft een verspreidingsgebied. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A, B | [1] | [Serie](#serieshape) en IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="conceptshape"></a>

### Beheerd begrip

Beheerd begrip met eigen URI en thesauruslidmaatschap.

[`ConceptShape`](../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](../thesauri/begrippen/README.md#conceptshape) · IRI

Vereiste typen (C · Integraal): `skos:Concept`.

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:altLabel` | C | [0..*] | `rdf:langString` of `xsd:string` | — |
| `skos:description` | C | [0..*] | `rdf:langString` of `xsd:string` | — |
| `skos:exactMatch` | C | [0..*] | IRI | — |
| `skos:inScheme` | C | [1] | [skos:ConceptScheme](#conceptschemeshape) | — |
| `skos:note` | C | [0..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | C | [1..*] | `rdf:langString` | [1..*] met taalcode `nl` |

<a id="bronbestandshape"></a>

### Bronbestand

doel van ldto:URLBestand

[`BronbestandShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [premis:File](#premisfileshape).

Vereiste typen (A · Bestand): `premis:File`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Oorspronkelijke bestandsnaam<br>`premis:originalName` | A | [1] | `xsd:string` | Oorspronkelijke bestandsnaam, zoals gebruikt bij de overdracht van archiefvormer. |

<a id="locatieshape"></a>

### Locatie (thesaurus)

Fysieke of online plaats in de ruimte.

[`LocatieShape`](../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](../thesauri/locaties/README.md#locatieshape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen (C · Integraal): `ldto:Locatie`, `skos:Concept`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `schema:name` | C | [1..*] | `rdf:langString` | [1..*] met taalcode `nl` |

<a id="objectshape"></a>

### ObjectShape

Een fysiek, digitaal of conceptueel ding dat van belang is voor een organisatie.

[`ObjectShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| MetadataFileLocationShape<br>`dcterms:hasFormat` | A | [1] | [premis:File](#premisfileshape) | Locatie van de het bestand waar de metadata van het object te vinden is. |
| Identificatie<br>`ldto:identificatie` | A | [0..*] | [ldto:IdentificatieGegevens](#identificatiegegevensshape) | Gegevens waarmee het object geïdentificeerd kan worden. |
| Naam<br>`ldto:naam` | A | [1] | `xsd:string` | Een betekenisvolle aanduiding waaronder het object bekend is.<br>min. lengte `1`<br>patroon `\S` |

<a id="plaatsgeometrieshape"></a>

### Plaatsgeometrie

[`PlaatsGeometrieShape`](../../shacl/thesauri/ldto-thesauri-plaats.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](../thesauri/locaties/README.md#plaatsgeometrieshape) · BlankNode

Vereiste typen (C · Integraal): `geo:Geometry`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `schema:description` | C | [1] | `rdf:langString` | — |
| `geo:asWKT` | C | [1] | `geo:wktLiteral` | — |
| `geo:crs` | C | [1] | — | vereist: `<http://www.opengis.net/def/crs/OGC/1.3/CRS84>` |

<a id="serieshape"></a>

### Serie

aggregatieniveau = Serie

[`SerieShape`](../../shacl/ldto-core.ttl) · [model.ttl](../../shacl/collections/kranten/model.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen (A · Bestand): `ldto:Informatieobject`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Hoofdonderwerp<br>`schema:mainEntity` | A, C | [1] | [schema:Newspaper](#newspapershape) | Verwijzing: [Newspaper (verwijzing)](#newspaperrefshape) |
| Archiefvormer<br>`ldto:archiefvormer` | A | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | A | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Betrokkene<br>`ldto:betrokkene` | A | **Verboden** | — | Betrokkene wordt bij kranten niet gebruikt. |
| Classificatie<br>`ldto:classificatie` | A | [1..*] | [Classificatie (verwijzing)](#classificatierefshape) | Ordening van informatieobjecten in een logisch verband, zoals vastgelegd in een classificatieschema.<br>vereist: [soort/e7f8935f…](https://data.razu.nl/id/soort/e7f8935f15730273e0b9ab9a0f74b2f8) |
| Dekking in ruimte<br>`ldto:dekkingInRuimte` | A, C | [1..*] | [schema:Place](#plaatsshape) en IRI | Het verspreidingsgebied van de krant.<br>Verwijzing: [Locatie (verwijzing)](#locatierefshape) |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A, B | [1] | [Archief](#archiefshape) en IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="actorschemeentryshape"></a>

### ldto:Actor

Beheerde actor met een eigen URI in de actorthesaurus.

[`ActorSchemeEntryShape`](../../shacl/thesauri/ldto-thesauri-actor.ttl) · [Actorthesaurus](../thesauri/actoren/README.md#actorschemeentryshape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen (C · Integraal): `ldto:Actor`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [actor/bd486712…](https://data.razu.nl/id/actor/bd4867122112bf6248d97334ea20479e) |

<a id="beperkinggebruikgegevensshape"></a>

### ldto:BeperkingGebruikGegevens

[`BeperkingGebruikGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Termijn<br>`ldto:beperkingGebruikTermijn` | A | [0..1] | [ldto:TermijnGegevens](#termijngegevensshape) | De termijn waarbinnen de beperking op het gebruik van toepassing is. |
| beperkingGebruikType<br>`ldto:beperkingGebruikType` | A, C | [1] | [BeperkingGebruikType (verwijzing)](#beperkinggebruiktyperefshape) | Typering van de beperking. Op grond waarvan bepaald kan worden wie toegang heeft tot het informatieobject en welke voorwaarden op het gebruik van toepassing zijn. |

<a id="bestandshape"></a>

### ldto:Bestand

Een geordende verzameling van gegevens in elektronische vorm, die door een elektronisch apparaat onder één naam kan worden behandeld en aangesproken.

[`BestandShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl) · [model.ttl](../../shacl/collections/kranten/model.ttl)

Ook van toepassing: [ObjectShape](#objectshape).

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Hoogte<br>`schema:height` | A | [0..1] | `xsd:integer` | Voor afbeeldingen: de hoogte in pixels. |
| Positie<br>`schema:position` | A | [1] | `xsd:integer` | Als meerdere bestanden een representatie van hetzelfde informatieobject zijn, dan geeft dit de positie van het bestand binnen de set.<br>minimum `1` |
| Breedte<br>`schema:width` | A | [0..1] | `xsd:integer` | Voor afbeeldingen: de breedte in pixels. |
| URL bestand<br>`ldto:URLBestand` | A | [1] | [premis:File](#premisfileshape) en IRI | Actuele verwijzing naar het bestand. |
| Bestandsformaat<br>`ldto:bestandsformaat` | A, C | [1] | [Bestandsformaat (verwijzing)](#bestandsformaatrefshape) | De manier waarop de informatie in een computerbestand binair gecodeerd is. |
| Checksum<br>`ldto:checksum` | A | [1..*] | [ldto:ChecksumGegevens](#checksumgegevensshape) | Gegevens om te bepalen of het bestand beschadigd of gewijzigd is. |
| Is representatie van<br>`ldto:isRepresentatieVan` | A, B | [1] | [Archiefstuk](#archiefstukshape) en IRI | Verwijzing naar het informatieobject waarvan het bestand een (deel van de) fysieke representatie van is. |
| Omvang<br>`ldto:omvang` | A | [1] | `xsd:integer` | Aantal bytes in het bestand. |

<a id="checksumgegevensshape"></a>

### ldto:ChecksumGegevens

[`ChecksumGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Algoritme<br>`ldto:checksumAlgoritme` | A, C | [1] | [Algoritme (verwijzing)](#algoritmerefshape) | Het algoritme dat is gebruikt om de checksum te maken. |
| Datum checksum<br>`ldto:checksumDatum` | A | [1] | `xsd:dateTime` | Datum waarop de checksum is gemaakt. |
| Waarde<br>`ldto:checksumWaarde` | A | [1] | `xsd:string` | De waarde van de checksum. |

<a id="dekkingintijdgegevensshape"></a>

### ldto:DekkingInTijdGegevens

[`DekkingInTijdGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Begindatum<br>`ldto:dekkingInTijdBeginDatum` | A | [1] | `xsd:dateTime` of `xsd:date` of `xsd:gYearMonth` of `xsd:gYear` | Datum waar de inhoud van het informatieobject betrekking op heeft. Bij een periode is dit de begindatum. |
| Einddatum<br>`ldto:dekkingInTijdEindDatum` | A | [0..1] | `xsd:dateTime` of `xsd:date` of `xsd:gYearMonth` of `xsd:gYear` | Einddatum van de periode waar de inhoud van het informatieobject betrekking op heeft. |
| Dekking in tijd type<br>`ldto:dekkingInTijdType` | A, C | [1] | [DekkingInTijdType (verwijzing)](#dekkingintijdtyperefshape) | — |

<a id="identificatiegegevensshape"></a>

### ldto:IdentificatieGegevens

[`IdentificatieGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `rdfs:label` | A | [0..*] | — | [Waarschuwing](#validatieregels) |
| Bron<br>`ldto:identificatieBron` | A | [1] | `xsd:string` | Herkomst van het kenmerk. |
| Kenmerk<br>`ldto:identificatieKenmerk` | A | [1] | `xsd:string` | Een kenmerk waarmee een object geïdentificeerd kan worden. |

<a id="informatieobjectshape"></a>

### ldto:Informatieobject

Een op zichzelf staand geheel van gegevens met een eigen identiteit.

[`InformatieobjectShape`](../../shacl/ldto-core.ttl) · [model.ttl](../../shacl/collections/kranten/model.ttl)

Ook van toepassing: [ObjectShape](#objectshape).

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Aggregatieniveau<br>`ldto:aggregatieniveau` | A, C | [1] | [Aggregatieniveau (verwijzing)](#aggregatieniveaurefshape) | Het aggregatieniveau van het informatieobject.<br>keuze uit: [aggregatieniveau/62d05f1b…](https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705), [aggregatieniveau/cd4b9482…](https://data.razu.nl/id/aggregatieniveau/cd4b9482eadd1fea35dbf01c9a05b093), [aggregatieniveau/96f7399f…](https://data.razu.nl/id/aggregatieniveau/96f7399fb1c5d3b7d2acdc48dac3d71e) |
| Classificatie<br>`ldto:classificatie` | A, C | [1..*] | [Classificatie (verwijzing)](#classificatierefshape) | Ordening van informatieobjecten in een logisch verband, zoals vastgelegd in een classificatieschema. |
| Dekking in tijd<br>`ldto:dekkingInTijd` | A | [1..*] | [ldto:DekkingInTijdGegevens](#dekkingintijdgegevensshape) | Een tijdstip of de periode waarop de inhoud van het informatieobject betrekking heeft. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A | [0..*] | [ldto:Informatieobject](#informatieobjectshape) of IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |
| Omschrijving<br>`ldto:omschrijving` | A | [0..*] | `xsd:string` | Omschrijving van de inhoud van het informatieobject.<br>min. lengte `1`<br>patroon `\S` |
| Raadpleeglocatie<br>`ldto:raadpleeglocatie` | A | [0..*] | — | Actuele verwijzing naar de locatie waar het informatieobject ter inzage ligt. |
| Trefwoord<br>`ldto:trefwoord` | A | [0..*] | `xsd:string` | Trefwoord dat aan het informatieobject is toegekend.<br>min. lengte `1` |

<a id="termijngegevensshape"></a>

### ldto:TermijnGegevens

[`TermijnGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Einddatum<br>`ldto:termijnEinddatum` | A | [0..1] | `xsd:date` | Datum waarop de termijn eindigt. |
| Looptijd<br>`ldto:termijnLooptijd` | A | [0..1] | `xsd:duration` | De hoeveelheid tijd waarin de termijnEinddatum bereikt wordt, nadat de trigger heeft plaatsgevonden. |

<a id="premisfileshape"></a>

### premis:File

Alles bestanden in de opslag zijn een Premis File.

[`PremisFileShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `premis:originalName` | A | [0..1] | `xsd:string` | Oorspronkelijke bestandsnaam, zoals gebruikt bij de overdracht van archiefvormer. |

<a id="newspapershape"></a>

### schema:Newspaper

[`NewspaperShape`](../../shacl/thesauri/ldto-thesauri-pub.ttl) · [Publicatiethesaurus](../thesauri/publicaties/README.md#newspapershape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen (C · Integraal): `skos:Concept`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `schema:name` | C | [1] | `xsd:string` | — |
| `skos:inScheme` | C | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [pub/f9021d3b…](https://data.razu.nl/id/pub/f9021d3b9db7ec22f16ac2ecf2b2a757) |

<a id="plaatsshape"></a>

### schema:Place

begrip in de locatiethesaurus

[`PlaatsShape`](../../shacl/thesauri/ldto-thesauri-plaats.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](../thesauri/locaties/README.md#plaatsshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape).

Vereiste typen (C · Integraal): `schema:Place`.

Patroon `^https://data\.razu\.nl/id/locatie/[^/]+$`

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `geo:hasGeometry` | C | [1] | [Plaatsgeometrie](#plaatsgeometrieshape) | — |
| `skos:inScheme` | C | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [locatie/00c28ef1…](https://data.razu.nl/id/locatie/00c28ef1f380c89a94e3b00e5c865a43) |

<a id="publicationissueshape"></a>

### schema:PublicationIssue

Bibliografische beschrijving van één aflevering binnen het Archiefstuk.

[`PublicationIssueShape`](../../shacl/collections/kranten/model.ttl) · BlankNode

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Publicatiedatum<br>`schema:datePublished` | A | [1] | `xsd:date` | — |
| Is deel van<br>`schema:isPartOf` | A, C | [1..2] | [schema:Newspaper](#newspapershape) [1]<br>[schema:PublicationVolume](#publicationvolumeshape) [0..1] | Verwijzing: [Newspaper (verwijzing)](#newspaperrefshape) |
| Naam<br>`schema:name` | A | [1] | `xsd:string` | — |
| Omvang in pagina's<br>`schema:numberOfPages` | A | [1] | `xsd:integer` | minimum `1` |

<a id="publicationvolumeshape"></a>

### schema:PublicationVolume

Optionele jaargang binnen de aflevering, met het jaargangnummer zoals vermeld in de publicatie.

[`PublicationVolumeShape`](../../shacl/collections/kranten/model.ttl) · BlankNode

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `schema:isPartOf` | A, C | [1] | [schema:Newspaper](#newspapershape) | Verwijzing: [Newspaper (verwijzing)](#newspaperrefshape) |
| Nummer jaargang<br>`schema:volumeNumber` | A | [1] | Literal | — |

<a id="conceptschemeshape"></a>

### skos:ConceptScheme

[`ConceptSchemeShape`](../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](../thesauri/begrippen/README.md#conceptschemeshape) · IRI

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `dcterms:hasFormat` | C | [1] | IRI | patroon `^https://context\.data\.razu\.nl/[a-z0-9]+\.json$` |
| `skos:description` | C | [1..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | C | [1..*] | `rdf:langString` of `xsd:string` | — |

<a id="actorrefshape"></a>

### Actor (verwijzing)

Verwijzing naar een actor (archiefvormer, betrokkene): een ldto:Actor- of skos:Concept-node, of een IRI uit https://data.razu.nl/id/actor/.

[`ActorRefShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl)

Vereiste typen (C · Integraal): `ldto:Actor`, `skos:Concept`.

Alternatieven (A · Bestand): [ldto:Actor](#actorschemeentryshape) of `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/actor/`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1..*] | — | vereist: [actor/bd486712…](https://data.razu.nl/id/actor/bd4867122112bf6248d97334ea20479e) |

<a id="aggregatieniveaurefshape"></a>

### Aggregatieniveau (verwijzing)

Verwijzing naar een aggregatieniveau: een skos:Concept-node of een IRI uit https://data.razu.nl/id/aggregatieniveau/.

[`AggregatieniveauRefShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl)

Vereiste typen (C · Integraal): `skos:Concept`.

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/aggregatieniveau/`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1..*] | — | vereist: [aggregatieniveau/37b10081…](https://data.razu.nl/id/aggregatieniveau/37b10081ed00e0e430c071ed04c99aee) |

<a id="algoritmerefshape"></a>

### Algoritme (verwijzing)

Verwijzing naar een checksum-algoritme: een skos:Concept-node of een IRI uit https://data.razu.nl/id/algoritme/.

[`AlgoritmeRefShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl)

Vereiste typen (C · Integraal): `skos:Concept`.

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/algoritme/`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1..*] | — | vereist: [algoritme/15eda032…](https://data.razu.nl/id/algoritme/15eda032483eb222b6992b55bc0e50ea) |

<a id="beperkinggebruiktyperefshape"></a>

### BeperkingGebruikType (verwijzing)

Verwijzing naar een beperkingGebruikType: een skos:Concept-node of een IRI uit https://data.razu.nl/id/beperkinggebruiktype/.

[`BeperkingGebruikTypeRefShape`](../../shacl/ldto-core.ttl) · [ldto-gebruiksbeperkingen.ttl](../../shacl/common/ldto-gebruiksbeperkingen.ttl)

Vereiste typen (C · Integraal): `skos:Concept`.

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/beperkinggebruiktype/`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1..*] | — | vereist: [beperkinggebruiktype/eec50697…](https://data.razu.nl/id/beperkinggebruiktype/eec50697074c187a5e279dbd44252ad1) |

<a id="bestandsformaatrefshape"></a>

### Bestandsformaat (verwijzing)

Verwijzing naar een bestandsformaat: een skos:Concept-node of een IRI uit https://data.razu.nl/id/bestandsformaat/.

[`BestandsformaatRefShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl)

Vereiste typen (C · Integraal): `skos:Concept`.

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/bestandsformaat/`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1..*] | — | vereist: [bestandsformaat/21b73c5c…](https://data.razu.nl/id/bestandsformaat/21b73c5c25b191625d98b2b9bd5826ba) |

<a id="classificatierefshape"></a>

### Classificatie (verwijzing)

Verwijzing naar een classificatie ('soort'): een skos:Concept-node of een IRI uit https://data.razu.nl/id/soort/.

[`ClassificatieRefShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl)

Vereiste typen (C · Integraal): `skos:Concept`.

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/soort/`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1..*] | — | vereist: [soort/bbc3a670…](https://data.razu.nl/id/soort/bbc3a6702c26cc0f1ca33eb5e80c9d4a) |

<a id="dekkingintijdtyperefshape"></a>

### DekkingInTijdType (verwijzing)

Verwijzing naar een dekkingInTijdType: een skos:Concept-node of een IRI uit https://data.razu.nl/id/dekkingintijdtype/.

[`DekkingInTijdTypeRefShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl)

Vereiste typen (C · Integraal): `skos:Concept`.

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/dekkingintijdtype/`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1..*] | — | vereist: [dekkingintijdtype/21002589…](https://data.razu.nl/id/dekkingintijdtype/21002589a45f08117d01f556b9defa6e) |

<a id="locatierefshape"></a>

### Locatie (verwijzing)

Verwijzing naar een locatie: een ldto:Locatie-node (bijv. met bag-typering) of een IRI uit https://data.razu.nl/id/locatie/.

[`LocatieRefShape`](../../shacl/ldto-core.ttl)

Alternatieven (A · Bestand): `ldto:Locatie` of IRI met patroon `^https://data\.razu\.nl/id/locatie/`.


<a id="newspaperrefshape"></a>

### Newspaper (verwijzing)

[`NewspaperRefShape`](../../shacl/collections/kranten/model.ttl) · [koppelingen.ttl](../../shacl/collections/kranten/koppelingen.ttl) · IRI

Ook van toepassing: [Beheerd begrip](#conceptshape), [schema:Newspaper](#newspapershape).

Vereiste typen (C · Integraal): `schema:Newspaper`.

Patroon `^https://data\.razu\.nl/id/pub/[^/]+$`
