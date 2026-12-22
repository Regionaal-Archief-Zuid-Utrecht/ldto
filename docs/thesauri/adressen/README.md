# Adresthesaurus

> Automatisch gegenereerd door scripts/document.py op 2026-12-22 14:00:53 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../../README.md) · [Thesauri](../README.md) · [Voorbeeld](../../../examples/thesauri/adressen.ttl) · [Diagram openen](model.svg)

![Klassendiagram: Adresthesaurus](model.svg)

## Inhoud

- [Validatieregels](#validatieregels)
- [Beheerd begrip](#conceptshape)
- [Historisch adres](#historischadresshape)
- [Locatie (thesaurus)](#locatieshape)
- [Openbare ruimte](#openbareruimteshape)
- [bag:Nummeraanduiding](#bagadresshape)
- [schema:PostalAddress](#adresshape)
- [skos:ConceptScheme](#conceptschemeshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

### Thesaurus

Profiel: [`thesauri-adres`](../../../shacl/thesauri/ldto-thesauri-adres.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Beheerd begrip](#conceptshape) · `skos:prefLabel` | [Eis](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |
| [Historisch adres](#historischadresshape) · `skos:note` | [Waarschuwing](../../../shacl/thesauri/ldto-thesauri-adres.ttl) | Licht een historisch adres toe met skos:note. |
| [Locatie (thesaurus)](#locatieshape) · `schema:name` | [Eis](../../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) | Een locatie heeft een naam met taalcode, minstens in het Nederlands. |
| [Openbare ruimte](#openbareruimteshape) | [Eis](../../../shacl/thesauri/ldto-thesauri-adres.ttl) | Als bag:identificatie is ingevuld, moet er ook een owl:sameAs zijn. |
| [Openbare ruimte](#openbareruimteshape) | [Eis](../../../shacl/thesauri/ldto-thesauri-adres.ttl) | owl:sameAs moet gelijk zijn aan http://bag.basisregistraties.overheid.nl/bag/id/openbare-ruimte/{bag:identificatie}. |
| [bag:Nummeraanduiding](#bagadresshape) | [Eis](../../../shacl/thesauri/ldto-thesauri-adres.ttl) | De adres-URI en BAG-koppeling moeten overeenkomen met bag:identificatie. |
| `schema:PostalAddress` · `bag:huisnummertoevoeging` | [Waarschuwing](../../../shacl/thesauri/ldto-thesauri-adres.ttl) | Huisnummertoevoeging is volgens de BAG maximaal 4 tekens |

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

<a id="historischadresshape"></a>

### Historisch adres

adres met hist-URI

[`HistorischAdresShape`](../../../shacl/thesauri/ldto-thesauri-adres.ttl)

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

[`LocatieShape`](../../../shacl/thesauri/ldto-thesauri-locatie-basis.ttl) · [Locatiethesaurus: plaatsen, regio’s en woonplaatsen](../locaties/README.md#locatieshape)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `ldto:Locatie`, `skos:Concept`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `schema:name` | [1..*] | `rdf:langString` | [1..*] met taalcode `nl` |

<a id="openbareruimteshape"></a>

### Openbare ruimte

[`OpenbareRuimteShape`](../../../shacl/thesauri/ldto-thesauri-adres.ttl) · BlankNode

Vereiste typen: `bag:OpenbareRuimte`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:identificatie` | [0..1] | `xsd:string` | patroon `^\S+$` |
| `bag:ligtIn` | [1] | IRI | patroon `^https://data\.razu\.nl/id/locatie/[^/]+$` |
| `bag:naam` | [1] | `xsd:string` | patroon `^\S+( \S+)*$` |
| `owl:sameAs` | [0..1] | IRI | — |

<a id="bagadresshape"></a>

### bag:Nummeraanduiding

adres met nummeraanduiding

[`BAGAdresShape`](../../../shacl/thesauri/ldto-thesauri-adres.ttl)

Ook van toepassing: [Beheerd begrip](#conceptshape), [Locatie (thesaurus)](#locatieshape), [schema:PostalAddress](#adresshape).

Vereiste typen: `bag:Nummeraanduiding`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `bag:identificatie` | [1] | `xsd:string` | patroon `^[0-9]{16}$` |
| `skos:exactMatch` | [1..*] | IRI | [1] met patroon `^http://bag\.basisregistraties\.overheid\.nl/bag/id/nummeraanduiding/` |

<a id="adresshape"></a>

### schema:PostalAddress

[`AdresShape`](../../../shacl/thesauri/ldto-thesauri-adres.ttl)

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

[`ConceptSchemeShape`](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](../begrippen/README.md#conceptschemeshape) · IRI

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `dcterms:hasFormat` | [1] | IRI | patroon `^https://context\.data\.razu\.nl/[a-z0-9]+\.json$` |
| `skos:description` | [1..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | [1..*] | `rdf:langString` of `xsd:string` | — |
