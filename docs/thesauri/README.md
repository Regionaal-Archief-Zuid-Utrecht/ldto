# Thesauri

> Automatisch gegenereerd door scripts/document.py op 2026-12-15 14:51:14 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../README.md) · [Voorbeeld](../../examples/thesauri) · [Diagram openen](model.svg)

![Klassendiagram: Thesauri](model.svg)

## Onderdelen

- [Thesauri: gedeelde SKOS-regels](begrippen/README.md)
- [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](locaties/README.md)
- [Adresthesaurus](adressen/README.md)
- [Publicatiethesaurus](publicaties/README.md)
- [Actorthesaurus](actoren/README.md)
- [Thesaurus Betrokkenheid](betrokkenheid/README.md)

## Inhoud

- [Validatieregels](#validatieregels)
- [Aard betrokkenheid](#betrokkenheidshape)
- [Beheerd begrip](#conceptshape)
- [Historisch adres](#historischadresshape)
- [Locatie (thesaurus)](#locatieshape)
- [Openbare ruimte](#openbareruimteshape)
- [Plaatsgeometrie](#plaatsgeometrieshape)
- [bag:Nummeraanduiding](#bagadresshape)
- [bag:Woonplaats](#woonplaatsentryshape)
- [ldto:Actor](#actorschemeentryshape)
- [schema:Newspaper](#newspapershape)
- [schema:Place](#plaatsshape)
- [schema:PostalAddress](#adresshape)
- [skos:ConceptScheme](#conceptschemeshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

### Thesaurus

Profiel: [`thesauri`](../../shacl/thesauri/ldto-thesauri.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Beheerd begrip](#conceptshape) · `skos:prefLabel` | [Eis](../../shacl/thesauri/ldto-thesauri-begrippen.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |
| [Historisch adres](#historischadresshape) · `skos:note` | [Waarschuwing](../../shacl/thesauri/ldto-thesauri-adres.ttl) | Licht een historisch adres toe met skos:note. |
| [Locatie (thesaurus)](#locatieshape) · `schema:name` | [Eis](../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) | Een locatie heeft een naam met taalcode, minstens in het Nederlands. |
| [Openbare ruimte](#openbareruimteshape) | [Eis](../../shacl/thesauri/ldto-thesauri-adres.ttl) | Als bag:identificatie is ingevuld, moet er ook een owl:sameAs zijn. |
| [Openbare ruimte](#openbareruimteshape) | [Eis](../../shacl/thesauri/ldto-thesauri-adres.ttl) | owl:sameAs moet gelijk zijn aan http://bag.basisregistraties.overheid.nl/bag/id/openbare-ruimte/{bag:identificatie}. |
| [bag:Nummeraanduiding](#bagadresshape) | [Eis](../../shacl/thesauri/ldto-thesauri-adres.ttl) | De adres-URI en BAG-koppeling moeten overeenkomen met bag:identificatie. |
| [bag:Woonplaats](#woonplaatsentryshape) | [Eis](../../shacl/thesauri/ldto-thesauri-locatie.ttl) | De BAG-koppeling moet overeenkomen met bag:identificatie. |
| [bag:Woonplaats](#woonplaatsentryshape) · `skos:exactMatch` | [Eis](../../shacl/thesauri/ldto-thesauri-locatie.ttl) | Een woonplaats heeft precies één BAG-woonplaatskoppeling. |
| `schema:PostalAddress` · `bag:huisnummertoevoeging` | [Waarschuwing](../../shacl/thesauri/ldto-thesauri-adres.ttl) | Huisnummertoevoeging is volgens de BAG maximaal 4 tekens |

## Entiteiten en verwijzingen

<a id="betrokkenheidshape"></a>

### Aard betrokkenheid

De rol van een actor bij een informatieobject, bijvoorbeeld Aanvrager of Architect.

[`BetrokkenheidShape`](../../shacl/thesauri/ldto-thesauri-betrokkenheid.ttl) · [Thesaurus Betrokkenheid](betrokkenheid/README.md#betrokkenheidshape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `skos:Concept`.

Patroon `^https://data\.razu\.nl/id/betrokkenheid/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [betrokkenheid/8e5fc881…](https://data.razu.nl/id/betrokkenheid/8e5fc8818e2acb55185b9330d81a3b53) |

<a id="conceptshape"></a>

### Beheerd begrip

Beheerd begrip met eigen URI en thesauruslidmaatschap.

[`ConceptShape`](../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](begrippen/README.md#conceptshape) · IRI

Vereiste typen: `skos:Concept`.

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `skos:altLabel` | [0..*] | `rdf:langString` of `xsd:string` | — |
| `skos:description` | [0..*] | `rdf:langString` of `xsd:string` | — |
| `skos:exactMatch` | [0..*] | IRI | — |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | — |
| `skos:note` | [0..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | [1..*] | `rdf:langString` | [1..*] met taalcode `nl` |

<a id="historischadresshape"></a>

### Historisch adres

adres met hist-URI

[`HistorischAdresShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](adressen/README.md#historischadresshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:PostalAddress](#adresshape).

Uitgesloten type: `bag:Nummeraanduiding`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:identificatie` | **Verboden** | — | — |
| `skos:exactMatch` | [0..*] | IRI | [0] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/nummeraanduiding/` |
| `skos:note` | [0..*] | `rdf:langString` of `xsd:string` | [Waarschuwing](#validatieregels) |

<a id="locatieshape"></a>

### Locatie (thesaurus)

Fysieke of online plaats in de ruimte.

[`LocatieShape`](../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](locaties/README.md#locatieshape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `ldto:Locatie`, `skos:Concept`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `schema:name` | [1..*] | `rdf:langString` | [1..*] met taalcode `nl` |

<a id="openbareruimteshape"></a>

### Openbare ruimte

[`OpenbareRuimteShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](adressen/README.md#openbareruimteshape) · BlankNode

Vereiste typen: `bag:OpenbareRuimte`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:identificatie` | [0..1] | `xsd:string` | patroon `^\S+$` |
| `bag:ligtIn` | [1] | IRI | patroon `^https://data\.razu\.nl/id/locatie/[^/]+$` |
| `bag:naam` | [1] | `xsd:string` | patroon `^\S+( \S+)*$` |
| `owl:sameAs` | [0..1] | IRI | — |

<a id="plaatsgeometrieshape"></a>

### Plaatsgeometrie

[`PlaatsGeometrieShape`](../../shacl/thesauri/ldto-thesauri-plaats.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](locaties/README.md#plaatsgeometrieshape) · BlankNode

Vereiste typen: `geo:Geometry`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `schema:description` | [1] | `rdf:langString` | — |
| `geo:asWKT` | [1] | `geo:wktLiteral` | — |
| `geo:crs` | [1] | — | vereist: `<http://www.opengis.net/def/crs/OGC/1.3/CRS84>` |

<a id="bagadresshape"></a>

### bag:Nummeraanduiding

adres met nummeraanduiding

[`BAGAdresShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](adressen/README.md#bagadresshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:PostalAddress](#adresshape).

Vereiste typen: `bag:Nummeraanduiding`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:identificatie` | [1] | `xsd:string` | patroon `^[0-9]{16}$` |
| `skos:exactMatch` | [1..*] | IRI | [1] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/nummeraanduiding/` |

<a id="woonplaatsentryshape"></a>

### bag:Woonplaats

bag:Woonplaats met skos:inScheme

[`WoonplaatsEntryShape`](../../shacl/thesauri/ldto-thesauri-locatie.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](locaties/README.md#woonplaatsentryshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:Place](#plaatsshape).

Vereiste typen: `bag:Woonplaats`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:identificatie` | [1] | `xsd:string` | patroon `^[0-9]{4}$` |
| `schema:isPartOf` | [1] | IRI | patroon `^https://data\.razu\.nl/id/actor/[^/]+$` |
| `skos:exactMatch` | [1..*] | IRI | [1] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/woonplaats/` |

<a id="actorschemeentryshape"></a>

### ldto:Actor

Beheerde actor met een eigen URI in de actorthesaurus.

[`ActorSchemeEntryShape`](../../shacl/thesauri/ldto-thesauri-actor.ttl) · [Actorthesaurus](actoren/README.md#actorschemeentryshape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `ldto:Actor`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [actor/bd486712…](https://data.razu.nl/id/actor/bd4867122112bf6248d97334ea20479e) |

<a id="newspapershape"></a>

### schema:Newspaper

[`NewspaperShape`](../../shacl/thesauri/ldto-thesauri-pub.ttl) · [Publicatiethesaurus](publicaties/README.md#newspapershape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `skos:Concept`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `schema:name` | [1] | `xsd:string` | — |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [pub/f9021d3b…](https://data.razu.nl/id/pub/f9021d3b9db7ec22f16ac2ecf2b2a757) |

<a id="plaatsshape"></a>

### schema:Place

begrip in de locatiethesaurus

[`PlaatsShape`](../../shacl/thesauri/ldto-thesauri-plaats.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](locaties/README.md#plaatsshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape).

Vereiste typen: `schema:Place`.

Patroon `^https://data\.razu\.nl/id/locatie/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `geo:hasGeometry` | [1] | [Plaatsgeometrie](#plaatsgeometrieshape) | — |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [locatie/00c28ef1…](https://data.razu.nl/id/locatie/00c28ef1f380c89a94e3b00e5c865a43) |

<a id="adresshape"></a>

### schema:PostalAddress

[`AdresShape`](../../shacl/thesauri/ldto-thesauri-adres.ttl) · [Adresthesaurus](adressen/README.md#adresshape)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape).

Vereiste typen: `schema:PostalAddress`.

Patroon `^https://data\.razu\.nl/id/adres/([0-9]{16}|hist-[0-9a-f]{12})$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:huisletter` | [0..1] | `xsd:string` | patroon `^[a-z]$` |
| `bag:huisnummer` | [0..1] | `xsd:integer` | patroon `^[0-9]+$` |
| `bag:huisnummertoevoeging` | [0..1] | `xsd:string` | — |
| `bag:ligtAan` | [1] | [Openbare ruimte](#openbareruimteshape) | — |
| `bag:ligtIn` | [1] | IRI | patroon `^https://data\.razu\.nl/id/locatie/[^/]+$` |
| `bag:postcode` | [0..1] | `xsd:string` | patroon `^[1-9][0-9]{3}[A-Z]{2}$` |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [adres/adressen…](https://data.razu.nl/id/adres/adressenlijst) |

<a id="conceptschemeshape"></a>

### skos:ConceptScheme

[`ConceptSchemeShape`](../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](begrippen/README.md#conceptschemeshape) · IRI

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `dcterms:hasFormat` | [1] | IRI | patroon `^https://context\.data\.razu\.nl/[a-z0-9]+\.json$` |
| `skos:description` | [1..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | [1..*] | `rdf:langString` of `xsd:string` | — |
