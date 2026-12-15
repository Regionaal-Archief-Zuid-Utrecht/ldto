# Publicatiethesaurus

> Automatisch gegenereerd door scripts/document.py op 2026-12-15 14:51:14 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../../README.md) · [Thesauri](../README.md) · [Voorbeeld](../../../tests/thesauri/valid/newspaper.ttl) · [Diagram openen](model.svg)

![Klassendiagram: Publicatiethesaurus](model.svg)

## Inhoud

- [Validatieregels](#validatieregels)
- [Beheerd begrip](#conceptshape)
- [schema:Newspaper](#newspapershape)
- [skos:ConceptScheme](#conceptschemeshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

### Thesaurus

Profiel: [`thesauri-pub`](../../../shacl/thesauri/ldto-thesauri-pub.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Beheerd begrip](#conceptshape) · `skos:prefLabel` | [Eis](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |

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

<a id="newspapershape"></a>

### schema:Newspaper

[`NewspaperShape`](../../../shacl/thesauri/ldto-thesauri-pub.ttl)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `skos:Concept`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `schema:name` | [1] | `xsd:string` | — |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [pub/f9021d3b…](https://data.razu.nl/id/pub/f9021d3b9db7ec22f16ac2ecf2b2a757) |

<a id="conceptschemeshape"></a>

### skos:ConceptScheme

[`ConceptSchemeShape`](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](../begrippen/README.md#conceptschemeshape) · IRI

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `dcterms:hasFormat` | [1] | IRI | patroon `^https://context\.data\.razu\.nl/[a-z0-9]+\.json$` |
| `skos:description` | [1..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | [1..*] | `rdf:langString` of `xsd:string` | — |
