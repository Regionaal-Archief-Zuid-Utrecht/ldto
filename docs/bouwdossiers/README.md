# Bouwdossiers

> Automatisch gegenereerd door scripts/document.py op 2026-12-22 14:43:42 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../README.md) · [Voorbeeld](../../examples/bouwdossiers/README.md) · [Diagram openen](model.svg)

**Voor het gesprek met een gemeente:** gebruik de [aanleverspecificatie (concept)](aanleverspecificatie.md) om samen de gemeentelijke bronvelden aan dit model te koppelen. De specificatie is los van deze pagina te gebruiken.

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

![Klassendiagram: Bouwdossiers](model.svg)

## Inhoud

- [Validatieregels](#validatieregels)
- [Aard betrokkenheid](#betrokkenheidshape)
- [Archief](#archiefshape)
- [Archiefstuk](#archiefstukshape)
- [Beheerd begrip](#conceptshape)
- [Betrokken actor](#bouwdossieractorshape)
- [Betrokken organisatie](#bouwdossierorganisatieshape)
- [Betrokken persoon](#bouwdossierpersoonshape)
- [Bouwdossierlocatie](#bouwdossierlocatieshape)
- [Bronbestand](#bronbestandshape)
- [Dossier](#dossiershape)
- [Historisch adres](#historischadresshape)
- [Locatie (thesaurus)](#locatieshape)
- [ObjectShape](#objectshape)
- [Openbare ruimte](#openbareruimteshape)
- [Plaatsgeometrie](#plaatsgeometrieshape)
- [Serie](#serieshape)
- [bag:Nummeraanduiding](#bagadresshape)
- [bag:Pand](#pandshape)
- [bag:Woonplaats](#woonplaatsentryshape)
- [geo:Geometry](#geometryshape)
- [ldto:Actor](#actorschemeentryshape)
- [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape)
- [ldto:Bestand](#bestandshape)
- [ldto:BetrokkeneGegevens](#betrokkenegegevensshape)
- [ldto:ChecksumGegevens](#checksumgegevensshape)
- [ldto:DekkingInTijdGegevens](#dekkingintijdgegevensshape)
- [ldto:IdentificatieGegevens](#identificatiegegevensshape)
- [ldto:Informatieobject](#informatieobjectshape)
- [ldto:TermijnGegevens](#termijngegevensshape)
- [pnv:PersonName](#personnameshape)
- [premis:File](#premisfileshape)
- [schema:Place](#plaatsshape)
- [schema:PostalAddress](#adresshape)
- [skos:ConceptScheme](#conceptschemeshape)
- [Actor (verwijzing)](#actorrefshape)
- [Aggregatieniveau (verwijzing)](#aggregatieniveaurefshape)
- [Algoritme (verwijzing)](#algoritmerefshape)
- [BeperkingGebruikType (verwijzing)](#beperkinggebruiktyperefshape)
- [Bestandsformaat (verwijzing)](#bestandsformaatrefshape)
- [Classificatie (verwijzing)](#classificatierefshape)
- [DekkingInTijdType (verwijzing)](#dekkingintijdtyperefshape)
- [Perceel (verwijzing)](#perceelrefshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

De kolom **Fase** vermeldt wanneer eisen worden toegevoegd. Elke volgende fase behoudt de eerdere eisen. Volg **Ook van toepassing** voor de geërfde eigenschappen.

### A · Bestand

Profiel: [`bouwdossiers`](../../shacl/ldto-bouwdossiers.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| ComponentShape | [Verboden](../../shacl/ldto-bouwdossiers.ttl) | Het aggregatieniveau Component is niet toegestaan bij bouwdossiers. |
| [Archiefstuk](#archiefstukshape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [Betrokken organisatie](#bouwdossierorganisatieshape) · `skos:prefLabel` | [Eis](../../shacl/ldto-bouwdossiers.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |
| [Bouwdossierlocatie](#bouwdossierlocatieshape) | [Eis](../../shacl/ldto-bouwdossiers.ttl) | Als bag:identificatie is ingevuld, moet er ook een owl:sameAs zijn. |
| [Bouwdossierlocatie](#bouwdossierlocatieshape) | [Eis](../../shacl/ldto-bouwdossiers.ttl) | owl:sameAs moet gelijk zijn aan http://bag.basisregistraties.overheid.nl/bag/id/verblijfsobject/{bag:identificatie}. |
| [Dossier](#dossiershape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [Serie](#serieshape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [bag:Pand](#pandshape) | [Eis](../../shacl/ldto-bouwdossiers.ttl) | owl:sameAs moet gelijk zijn aan http://bag.basisregistraties.overheid.nl/bag/id/pand/{bag:identificatie}. |
| [ldto:Bestand](#bestandshape) | [Eis](../../shacl/ldto-core.ttl) | Breedte en hoogte worden samen opgegeven of allebei weggelaten. |
| [ldto:IdentificatieGegevens](#identificatiegegevensshape) · `rdfs:label` | [Waarschuwing](../../shacl/ldto-core.ttl) | Een rdfs:label is niet verplicht maar wel gewenst: geef het kenmerk context voor de gebruiker, bijvoorbeeld 'Inventarisnr. 325'. |
| `bag:Verblijfsobject` · `schema:address` | [Waarschuwing](../../shacl/ldto-bouwdossiers.ttl) | Een adres-URI eindigt op een 16-cijferige nummeraanduiding of hist-{12 hex}. |

### B · Collectie

Profiel: [`bouwdossiers-collectie`](../../shacl/ldto-bouwdossiers-collectie.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Archiefstuk](#archiefstukshape) · `ldto:isOnderdeelVan` | [Eis](../../shacl/collections/bouwdossiers/relaties.ttl) | Een Archiefstuk hoort rechtstreeks bij een aanwezig Dossier. |
| [Dossier](#dossiershape) · `ldto:isOnderdeelVan` | [Eis](../../shacl/collections/bouwdossiers/relaties.ttl) | Een Dossier hoort bij een aanwezig Archief of een aanwezige Serie. |
| [Serie](#serieshape) · `ldto:isOnderdeelVan` | [Eis](../../shacl/collections/bouwdossiers/relaties.ttl) | Een Serie hoort rechtstreeks bij een aanwezig Archief. |
| [ldto:Bestand](#bestandshape) · `ldto:isRepresentatieVan` | [Eis](../../shacl/collections/bouwdossiers/relaties.ttl) | Een Bestand representeert een aanwezig Archiefstuk. |

### C · Integraal

Profiel: [`bouwdossiers-integraal`](../../shacl/integraal/ldto-bouwdossiers-integraal.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Archiefstuk](#archiefstukshape) · `ldto:beperkingGebruik` | [Eis](../../shacl/collections/bouwdossiers/koppelingen.ttl) | Minstens één beperkingstype per Archiefstuk moet behoren tot de collectie Auteursrecht. |
| [Archiefstuk](#archiefstukshape) · `ldto:beperkingGebruik` | [Eis](../../shacl/collections/bouwdossiers/koppelingen.ttl) | Minstens één beperkingstype per Archiefstuk moet behoren tot de collectie Openbaarheid (Archiefwet). |
| [Beheerd begrip](#conceptshape) · `skos:prefLabel` | [Eis](../../shacl/thesauri/ldto-thesauri-begrippen.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |
| [Historisch adres](#historischadresshape) · `skos:note` | [Waarschuwing](../../shacl/thesauri/ldto-thesauri-adres.ttl) | Licht een historisch adres toe met skos:note. |
| [Locatie (thesaurus)](#locatieshape) · `schema:name` | [Eis](../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) | Een locatie heeft een naam met taalcode, minstens in het Nederlands. |
| [Openbare ruimte](#openbareruimteshape) | [Eis](../../shacl/thesauri/ldto-thesauri-adres.ttl) | Als bag:identificatie is ingevuld, moet er ook een owl:sameAs zijn. |
| [Openbare ruimte](#openbareruimteshape) | [Eis](../../shacl/thesauri/ldto-thesauri-adres.ttl) | owl:sameAs moet gelijk zijn aan http://bag.basisregistraties.overheid.nl/bag/id/openbare-ruimte/{bag:identificatie}. |
| [bag:Nummeraanduiding](#bagadresshape) | [Eis](../../shacl/thesauri/ldto-thesauri-adres.ttl) | De adres-URI en BAG-koppeling moeten overeenkomen met bag:identificatie. |
| [bag:Woonplaats](#woonplaatsentryshape) | [Eis](../../shacl/thesauri/ldto-thesauri-locatie.ttl) | De BAG-koppeling moet overeenkomen met bag:identificatie. |
| [bag:Woonplaats](#woonplaatsentryshape) · `skos:exactMatch` | [Eis](../../shacl/thesauri/ldto-thesauri-locatie.ttl) | Een woonplaats heeft precies één BAG-woonplaatskoppeling. |
| [ldto:BetrokkeneGegevens](#betrokkenegegevensshape) · `ldto:betrokkeneTypeRelatie` | [Eis](../../shacl/collections/bouwdossiers/koppelingen.ttl) | De rol moet een bestaand begrip in de thesaurus Betrokkenheid zijn. |
| `schema:PostalAddress` · `bag:huisnummertoevoeging` | [Waarschuwing](../../shacl/thesauri/ldto-thesauri-adres.ttl) | Huisnummertoevoeging is volgens de BAG maximaal 4 tekens |

## Entiteiten en verwijzingen

<a id="betrokkenheidshape"></a>

### Aard betrokkenheid

De rol van een actor bij een informatieobject, bijvoorbeeld Aanvrager of Architect.

[`BetrokkenheidShape`](../../shacl/thesauri/ldto-thesauri-betrokkenheid.ttl) · [Thesaurus Betrokkenheid](../thesauri/betrokkenheid/README.md#betrokkenheidshape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen (C · Integraal): `skos:Concept`.

Patroon `^https://data\.razu\.nl/id/betrokkenheid/[^/]+$`

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | C | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [betrokkenheid/8e5fc881…](https://data.razu.nl/id/betrokkenheid/8e5fc8818e2acb55185b9330d81a3b53) |

<a id="archiefshape"></a>

### Archief

aggregatieniveau = Archief

[`ArchiefShape`](../../shacl/ldto-core.ttl) · [ldto-bouwdossiers.ttl](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen (A · Bestand): `ldto:Informatieobject`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | A | [0..*] | [Actor (verwijzing)](#actorrefshape) | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject. |
| Beperking gebruik<br>`ldto:beperkingGebruik` | A | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A | **Verboden** | — | — |

<a id="archiefstukshape"></a>

### Archiefstuk

aggregatieniveau = Archiefstuk

[`ArchiefstukShape`](../../shacl/ldto-core.ttl) · [koppelingen.ttl](../../shacl/collections/bouwdossiers/koppelingen.ttl) · [ldto-bouwdossiers.ttl](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen (A · Bestand): `ldto:Informatieobject`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | A | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | A, C | [2..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject.<br>Leg per Archiefstuk minstens één auteursrechtelijke en één archiefwettelijke status vast, ook als er geen beperking geldt.<br>[1..*] via `ldto:beperkingGebruikType` / ^`skos:member` naar [beperkinggebruiktype/3e82de53…](https://data.razu.nl/id/beperkinggebruiktype/3e82de530014486e637ea9257088ccea)<br>[1..*] via `ldto:beperkingGebruikType` / ^`skos:member` naar [beperkinggebruiktype/45d3fea5…](https://data.razu.nl/id/beperkinggebruiktype/45d3fea5c7895348590a22f5134fd2d7) |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A, B | [1] | [Dossier](#dossiershape) en IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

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

<a id="bouwdossieractorshape"></a>

### Betrokken actor

De actor is een blank node in het dossier, geen verwijzing naar de actorthesaurus.

[`BouwdossierActorShape`](../../shacl/ldto-bouwdossiers.ttl) · BlankNode

Vereiste typen (A · Bestand): `ldto:Actor`.


<a id="bouwdossierorganisatieshape"></a>

### Betrokken organisatie

Een bedrijf of andere organisatie zoals vermeld in dit dossier. Gebruik de organisatienaam als Nederlands voorkeurslabel, zonder persoonsvermelding of lidmaatschap van de actorthesaurus.

[`BouwdossierOrganisatieShape`](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [Betrokken actor](#bouwdossieractorshape).

Vereiste typen (A · Bestand): `schema:Organization`, `skos:Concept`.

Uitgesloten type: `pico:PersonObservation`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `skos:inScheme` | A | **Verboden** | — | — |
| `skos:prefLabel` | A | [1..*] | `rdf:langString` | [1..*] met taalcode `nl` |
| `pnv:hasName` | A | **Verboden** | — | — |

<a id="bouwdossierpersoonshape"></a>

### Betrokken persoon

Persoon zoals vermeld in dit dossier. Een aanvullende typering als pico:PersonObservation is mogelijk.

[`BouwdossierPersoonShape`](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [Betrokken actor](#bouwdossieractorshape).

Uitgesloten type: `schema:Organization`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Naam<br>`pnv:hasName` | A | [1] | [pnv:PersonName](#personnameshape) (blank node) of IRI | Alleen als de AVG niet meer speelt: een inline pnv:PersonName. Anders een URI naar de besloten persoonsnamenthesaurus. De openbare validatie controleert niet de inhoud van die thesaurus of de toepasselijkheid van de AVG. |

<a id="bouwdossierlocatieshape"></a>

### Bouwdossierlocatie

inline locatie (blank node) van een bouwdossier

[`BouwdossierLocatieShape`](../../shacl/ldto-bouwdossiers.ttl) · BlankNode

Vereiste typen: `bag:Verblijfsobject`, `ldto:Locatie`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `bag:identificatie` | A | [0..1] | `xsd:string` | patroon `^\S+$` |
| `bag:maaktDeelUitVan` | A | [0..1] | [bag:Pand](#pandshape) of IRI | — |
| `schema:address` | A, C | [1] | [schema:PostalAddress](#adresshape) en IRI | patroon `^https://data\.razu\.nl/id/adres/[^/]+$` |
| `geo:hasGeometry` | A | [1] | [geo:Geometry](#geometryshape) of IRI | — |
| `geo:sfWithin` | A | [0..*] | [Perceel (verwijzing)](#perceelrefshape) en IRI | patroon `^https://data\.razu\.nl/id/perceel/[a-z]+\d+/[a-z]{1,2}/\d+$` |
| `owl:sameAs` | A | [0..1] | IRI | — |

<a id="bronbestandshape"></a>

### Bronbestand

doel van ldto:URLBestand

[`BronbestandShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [premis:File](#premisfileshape).

Vereiste typen (A · Bestand): `premis:File`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Oorspronkelijke bestandsnaam<br>`premis:originalName` | A | [1] | `xsd:string` | Oorspronkelijke bestandsnaam, zoals gebruikt bij de overdracht van archiefvormer. |

<a id="dossiershape"></a>

### Dossier

aggregatieniveau = Dossier

[`DossierShape`](../../shacl/ldto-core.ttl) · [ldto-bouwdossiers.ttl](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen (A · Bestand): `ldto:Informatieobject`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | A | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | A | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |
| Betrokkene<br>`ldto:betrokkene` | A | [0..*] | [ldto:BetrokkeneGegevens](#betrokkenegegevensshape) | Alleen op dossierniveau. Een dossier kan nul of meer betrokkenen hebben, naast de archiefvormer. |
| Classificatie<br>`ldto:classificatie` | A | [1..*] | [Classificatie (verwijzing)](#classificatierefshape) | Ordening van informatieobjecten in een logisch verband, zoals vastgelegd in een classificatieschema.<br>vereist: [soort/83f5430a…](https://data.razu.nl/id/soort/83f5430a921350f53972970595d2790c) |
| Dekking in ruimte<br>`ldto:dekkingInRuimte` | A | [1..*] | [Bouwdossierlocatie](#bouwdossierlocatieshape) (blank node) of IRI | Beschrijf het verblijfsobject als blank node. Bij specifieke openbaarheidsbeperkingen verwijst het Dossier in plaats daarvan naar de URI van het verblijfsobject in een besloten thesaurus. Welke beperkingen dit vereisen, is nog niet bepaald. De openbare validatie controleert de besloten gegevens niet. |
| Identificatie<br>`ldto:identificatie` | A | [1..*] | [ldto:IdentificatieGegevens](#identificatiegegevensshape) | Gegevens waarmee het object geïdentificeerd kan worden. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A, B | [1] | ([Archief](#archiefshape) of [Serie](#serieshape)) en IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="historischadresshape"></a>

### Historisch adres

adres met hist-URI

[`HistorischAdresShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](../thesauri/adressen/README.md#historischadresshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:PostalAddress](#adresshape).

Uitgesloten type: `bag:Nummeraanduiding`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `bag:identificatie` | C | **Verboden** | — | — |
| `skos:exactMatch` | C | [0..*] | IRI | [0] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/nummeraanduiding/` |
| `skos:note` | C | [0..*] | `rdf:langString` of `xsd:string` | [Waarschuwing](#validatieregels) |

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

<a id="openbareruimteshape"></a>

### Openbare ruimte

[`OpenbareRuimteShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](../thesauri/adressen/README.md#openbareruimteshape) · BlankNode

Vereiste typen (C · Integraal): `bag:OpenbareRuimte`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `bag:identificatie` | C | [0..1] | `xsd:string` | patroon `^\S+$` |
| `bag:ligtIn` | C | [1] | [schema:Place](#plaatsshape) en IRI | patroon `^https://data\.razu\.nl/id/locatie/[^/]+$` |
| `bag:naam` | C | [1] | `xsd:string` | patroon `^\S+( \S+)*$` |
| `owl:sameAs` | C | [0..1] | IRI | — |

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

[`SerieShape`](../../shacl/ldto-core.ttl) · [ldto-bouwdossiers.ttl](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen (A · Bestand): `ldto:Informatieobject`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | A | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | A | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | A, B | [1] | [Archief](#archiefshape) en IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="bagadresshape"></a>

### bag:Nummeraanduiding

adres met nummeraanduiding

[`BAGAdresShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](../thesauri/adressen/README.md#bagadresshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:PostalAddress](#adresshape).

Vereiste typen (C · Integraal): `bag:Nummeraanduiding`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `bag:identificatie` | C | [1] | `xsd:string` | patroon `^[0-9]{16}$` |
| `skos:exactMatch` | C | [1..*] | IRI | [1] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/nummeraanduiding/` |

<a id="pandshape"></a>

### bag:Pand

inline (blank node) via bag:maaktDeelUitVan

[`PandShape`](../../shacl/ldto-bouwdossiers.ttl)

Vereiste typen (A · Bestand): `bag:Pand`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `bag:identificatie` | A | [1] | `xsd:string` | patroon `^\S+$` |
| `owl:sameAs` | A | [1] | IRI | — |

<a id="woonplaatsentryshape"></a>

### bag:Woonplaats

bag:Woonplaats met skos:inScheme

[`WoonplaatsEntryShape`](../../shacl/thesauri/ldto-thesauri-locatie.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](../thesauri/locaties/README.md#woonplaatsentryshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:Place](#plaatsshape).

Vereiste typen (C · Integraal): `bag:Woonplaats`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `bag:identificatie` | C | [1] | `xsd:string` | patroon `^[0-9]{4}$` |
| `schema:isPartOf` | C | [1] | IRI | patroon `^https://data\.razu\.nl/id/actor/[^/]+$` |
| `skos:exactMatch` | C | [1..*] | IRI | [1] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/woonplaats/` |

<a id="geometryshape"></a>

### geo:Geometry

inline (blank node) via geo:hasGeometry

[`GeometryShape`](../../shacl/ldto-bouwdossiers.ttl)

Vereiste typen (A · Bestand): `geo:Geometry`.

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `geo:asWKT` | A | [1] | `geo:wktLiteral` | — |
| `geo:crs` | A | [1] | — | vereist: `<http://www.opengis.net/def/crs/OGC/1.3/CRS84>` |
| `rdfs:label` | A | [1] | `rdf:langString` of `xsd:string` | — |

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

[`BestandShape`](../../shacl/ldto-core.ttl) · [ldto-bouwdossiers.ttl](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [ObjectShape](#objectshape).

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Hoogte<br>`schema:height` | A | [0..1] | `xsd:integer` | Voor afbeeldingen: de hoogte in pixels. |
| Positie<br>`schema:position` | A | [0..1] | `xsd:integer` | Als meerdere bestanden een representatie van hetzelfde informatieobject zijn, dan geeft dit de positie van het bestand binnen de set. |
| Breedte<br>`schema:width` | A | [0..1] | `xsd:integer` | Voor afbeeldingen: de breedte in pixels. |
| URL bestand<br>`ldto:URLBestand` | A | [1] | [premis:File](#premisfileshape) en IRI | Actuele verwijzing naar het bestand. |
| Bestandsformaat<br>`ldto:bestandsformaat` | A | [1] | [Bestandsformaat (verwijzing)](#bestandsformaatrefshape) | De manier waarop de informatie in een computerbestand binair gecodeerd is. |
| Checksum<br>`ldto:checksum` | A | [1..*] | [ldto:ChecksumGegevens](#checksumgegevensshape) | Gegevens om te bepalen of het bestand beschadigd of gewijzigd is. |
| Is representatie van<br>`ldto:isRepresentatieVan` | A, B | [1] | [Archiefstuk](#archiefstukshape) en IRI | Verwijzing naar het informatieobject waarvan het bestand een (deel van de) fysieke representatie van is. |
| Omvang<br>`ldto:omvang` | A | [1] | `xsd:integer` | Aantal bytes in het bestand. |

<a id="betrokkenegegevensshape"></a>

### ldto:BetrokkeneGegevens

Een betrokkene verbindt op dossierniveau één actor aan één rol. Geen specifieke rol is verplicht.

[`BetrokkeneGegevensShape`](../../shacl/ldto-bouwdossiers.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Actor<br>`ldto:betrokkeneActor` | A | [1] | [Betrokken organisatie](#bouwdossierorganisatieshape) of [Betrokken persoon](#bouwdossierpersoonshape) | De persoon of organisatie die betrokken is bij het informatieobject. |
| Type relatie<br>`ldto:betrokkeneTypeRelatie` | A, C | [1] | [Aard betrokkenheid](#betrokkenheidshape) en IRI | URI van een rol uit de thesaurus Betrokkenheid.<br>patroon `^https://data\.razu\.nl/id/betrokkenheid/[^/]+$` |

<a id="checksumgegevensshape"></a>

### ldto:ChecksumGegevens

[`ChecksumGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Algoritme<br>`ldto:checksumAlgoritme` | A | [1] | [Algoritme (verwijzing)](#algoritmerefshape) | Het algoritme dat is gebruikt om de checksum te maken. |
| Datum checksum<br>`ldto:checksumDatum` | A | [1] | `xsd:dateTime` | Datum waarop de checksum is gemaakt. |
| Waarde<br>`ldto:checksumWaarde` | A | [1] | `xsd:string` | De waarde van de checksum. |

<a id="dekkingintijdgegevensshape"></a>

### ldto:DekkingInTijdGegevens

[`DekkingInTijdGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Begindatum<br>`ldto:dekkingInTijdBeginDatum` | A | [1] | `xsd:dateTime` of `xsd:date` of `xsd:gYearMonth` of `xsd:gYear` | Datum waar de inhoud van het informatieobject betrekking op heeft. Bij een periode is dit de begindatum. |
| Einddatum<br>`ldto:dekkingInTijdEindDatum` | A | [0..1] | `xsd:dateTime` of `xsd:date` of `xsd:gYearMonth` of `xsd:gYear` | Einddatum van de periode waar de inhoud van het informatieobject betrekking op heeft. |
| Dekking in tijd type<br>`ldto:dekkingInTijdType` | A | [1] | [DekkingInTijdType (verwijzing)](#dekkingintijdtyperefshape) | — |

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

[`InformatieobjectShape`](../../shacl/ldto-core.ttl) · [ldto-bouwdossiers.ttl](../../shacl/ldto-bouwdossiers.ttl)

Ook van toepassing: [ObjectShape](#objectshape).

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| Aggregatieniveau<br>`ldto:aggregatieniveau` | A | [1] | [Aggregatieniveau (verwijzing)](#aggregatieniveaurefshape) | Het aggregatieniveau van het informatieobject.<br>keuze uit: [aggregatieniveau/62d05f1b…](https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705), [aggregatieniveau/cd4b9482…](https://data.razu.nl/id/aggregatieniveau/cd4b9482eadd1fea35dbf01c9a05b093), [aggregatieniveau/f1a7b0e4…](https://data.razu.nl/id/aggregatieniveau/f1a7b0e450eb0d62469cf223e5727b04), [aggregatieniveau/96f7399f…](https://data.razu.nl/id/aggregatieniveau/96f7399fb1c5d3b7d2acdc48dac3d71e) |
| Classificatie<br>`ldto:classificatie` | A | [1..*] | [Classificatie (verwijzing)](#classificatierefshape) | Ordening van informatieobjecten in een logisch verband, zoals vastgelegd in een classificatieschema. |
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

<a id="personnameshape"></a>

### pnv:PersonName

[`PersonNameShape`](../../shacl/ldto-bouwdossiers.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `rdfs:label` | A | [1] | `rdf:langString` of `xsd:string` | — |
| `pnv:baseSurname` | A | [0..1] | `xsd:string` | — |
| `pnv:givenName` | A | [0..1] | `xsd:string` | — |
| `pnv:literalName` | A | [1] | `xsd:string` | — |
| `pnv:surname` | A | [0..1] | `xsd:string` | — |
| `pnv:surnamePrefix` | A | [0..1] | `xsd:string` | — |

<a id="premisfileshape"></a>

### premis:File

Alles bestanden in de opslag zijn een Premis File.

[`PremisFileShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `premis:originalName` | A | [0..1] | `xsd:string` | Oorspronkelijke bestandsnaam, zoals gebruikt bij de overdracht van archiefvormer. |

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

<a id="adresshape"></a>

### schema:PostalAddress

[`AdresShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](../thesauri/adressen/README.md#adresshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape).

Vereiste typen (C · Integraal): `schema:PostalAddress`.

Patroon `^https://data\.razu\.nl/id/adres/([0-9]{16}|hist-[0-9a-f]{12})$`

| Eigenschap | Fase | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- | --- |
| `bag:huisletter` | C | [0..1] | `xsd:string` | patroon `^[a-z]$` |
| `bag:huisnummer` | C | [0..1] | `xsd:integer` | patroon `^[0-9]+$` |
| `bag:huisnummertoevoeging` | C | [0..1] | `xsd:string` | — |
| `bag:ligtAan` | C | [1] | [Openbare ruimte](#openbareruimteshape) | — |
| `bag:ligtIn` | C | [1] | [schema:Place](#plaatsshape) en IRI | patroon `^https://data\.razu\.nl/id/locatie/[^/]+$` |
| `bag:postcode` | C | [0..1] | `xsd:string` | patroon `^[1-9][0-9]{3}[A-Z]{2}$` |
| `skos:inScheme` | C | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [adres/adressen…](https://data.razu.nl/id/adres/adressenlijst) |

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

[`ActorRefShape`](../../shacl/ldto-core.ttl)

Alternatieven (A · Bestand): [ldto:Actor](#actorschemeentryshape) of `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/actor/`.


<a id="aggregatieniveaurefshape"></a>

### Aggregatieniveau (verwijzing)

Verwijzing naar een aggregatieniveau: een skos:Concept-node of een IRI uit https://data.razu.nl/id/aggregatieniveau/.

[`AggregatieniveauRefShape`](../../shacl/ldto-core.ttl)

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/aggregatieniveau/`.


<a id="algoritmerefshape"></a>

### Algoritme (verwijzing)

Verwijzing naar een checksum-algoritme: een skos:Concept-node of een IRI uit https://data.razu.nl/id/algoritme/.

[`AlgoritmeRefShape`](../../shacl/ldto-core.ttl)

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/algoritme/`.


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

[`BestandsformaatRefShape`](../../shacl/ldto-core.ttl)

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/bestandsformaat/`.


<a id="classificatierefshape"></a>

### Classificatie (verwijzing)

Verwijzing naar een classificatie ('soort'): een skos:Concept-node of een IRI uit https://data.razu.nl/id/soort/.

[`ClassificatieRefShape`](../../shacl/ldto-core.ttl)

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/soort/`.


<a id="dekkingintijdtyperefshape"></a>

### DekkingInTijdType (verwijzing)

Verwijzing naar een dekkingInTijdType: een skos:Concept-node of een IRI uit https://data.razu.nl/id/dekkingintijdtype/.

[`DekkingInTijdTypeRefShape`](../../shacl/ldto-core.ttl)

Alternatieven (A · Bestand): `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/dekkingintijdtype/`.


<a id="perceelrefshape"></a>

### Perceel (verwijzing)

Verwijzing naar een perceel uit de thesaurus: een schema:Place-node of een IRI uit https://data.razu.nl/id/perceel/.

[`PerceelRefShape`](../../shacl/ldto-bouwdossiers.ttl)

Alternatieven (A · Bestand): [schema:Place](#plaatsshape) of IRI met patroon `^https://data\.razu\.nl/id/perceel/`.
