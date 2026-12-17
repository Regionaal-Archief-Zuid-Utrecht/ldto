# Locatiethesaurus: plaatsen, regio’s en woonplaatsen

> Automatisch gegenereerd door scripts/document.py op 2026-12-17 09:36:58 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../../README.md) · [Thesauri](../README.md) · [Voorbeeld](../../../examples/thesauri/locaties.ttl) · [Diagram openen](model.svg)

![Klassendiagram: Locatiethesaurus: plaatsen, regio’s en woonplaatsen](model.svg)

## Inhoud

- [Validatieregels](#validatieregels)
- [Beheerd begrip](#conceptshape)
- [Locatie (thesaurus)](#locatieshape)
- [Plaatsgeometrie](#plaatsgeometrieshape)
- [bag:Woonplaats](#woonplaatsentryshape)
- [schema:Place](#plaatsshape)
- [skos:ConceptScheme](#conceptschemeshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

### Thesaurus

Profiel: [`thesauri-locatie`](../../../shacl/thesauri/ldto-thesauri-locatie.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Beheerd begrip](#conceptshape) · `skos:prefLabel` | [Eis](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |
| [Locatie (thesaurus)](#locatieshape) · `schema:name` | [Eis](../../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) | Een locatie heeft een naam met taalcode, minstens in het Nederlands. |
| [bag:Woonplaats](#woonplaatsentryshape) | [Eis](../../../shacl/thesauri/ldto-thesauri-locatie.ttl) | De BAG-koppeling moet overeenkomen met bag:identificatie. |
| [bag:Woonplaats](#woonplaatsentryshape) · `skos:exactMatch` | [Eis](../../../shacl/thesauri/ldto-thesauri-locatie.ttl) | Een woonplaats heeft precies één BAG-woonplaatskoppeling. |

## Entiteiten en verwijzingen

<a id="conceptshape"></a>

### Beheerd begrip

Beheerd begrip met eigen URI en thesauruslidmaatschap.

[`ConceptShape`](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](../begrippen/README.md#conceptshape) · IRI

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

<a id="locatieshape"></a>

### Locatie (thesaurus)

Fysieke of online plaats in de ruimte.

[`LocatieShape`](../../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `ldto:Locatie`, `skos:Concept`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `schema:name` | [1..*] | `rdf:langString` | [1..*] met taalcode `nl` |

<a id="plaatsgeometrieshape"></a>

### Plaatsgeometrie

[`PlaatsGeometrieShape`](../../../shacl/thesauri/ldto-thesauri-plaats.ttl) · BlankNode

Vereiste typen: `geo:Geometry`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `schema:description` | [1] | `rdf:langString` | — |
| `geo:asWKT` | [1] | `geo:wktLiteral` | — |
| `geo:crs` | [1] | — | vereist: `<http://www.opengis.net/def/crs/OGC/1.3/CRS84>` |

<a id="woonplaatsentryshape"></a>

### bag:Woonplaats

bag:Woonplaats met skos:inScheme

[`WoonplaatsEntryShape`](../../../shacl/thesauri/ldto-thesauri-locatie.ttl)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:Place](#plaatsshape).

Vereiste typen: `bag:Woonplaats`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:identificatie` | [1] | `xsd:string` | patroon `^[0-9]{4}$` |
| `schema:isPartOf` | [1] | IRI | patroon `^https://data\.razu\.nl/id/actor/[^/]+$` |
| `skos:exactMatch` | [1..*] | IRI | [1] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/woonplaats/` |

<a id="plaatsshape"></a>

### schema:Place

begrip in de locatiethesaurus

[`PlaatsShape`](../../../shacl/thesauri/ldto-thesauri-plaats.ttl)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape).

Vereiste typen: `schema:Place`.

Patroon `^https://data\.razu\.nl/id/locatie/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `geo:hasGeometry` | [1] | [Plaatsgeometrie](#plaatsgeometrieshape) | — |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [locatie/00c28ef1…](https://data.razu.nl/id/locatie/00c28ef1f380c89a94e3b00e5c865a43) |

<a id="conceptschemeshape"></a>

### skos:ConceptScheme

[`ConceptSchemeShape`](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](../begrippen/README.md#conceptschemeshape) · IRI

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `dcterms:hasFormat` | [1] | IRI | patroon `^https://context\.data\.razu\.nl/[a-z0-9]+\.json$` |
| `skos:description` | [1..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | [1..*] | `rdf:langString` of `xsd:string` | — |
