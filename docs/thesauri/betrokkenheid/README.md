# Thesaurus Betrokkenheid

> Automatisch gegenereerd door scripts/document.py op 2026-12-22 14:53:43 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../../README.md) · [Thesauri](../README.md) · [Voorbeeld](../../../examples/thesauri/betrokkenheid.ttl) · [Diagram openen](model.svg)

![Klassendiagram: Thesaurus Betrokkenheid](model.svg)

## Inhoud

- [Validatieregels](#validatieregels)
- [Aard betrokkenheid](#betrokkenheidshape)
- [Beheerd begrip](#conceptshape)
- [skos:ConceptScheme](#conceptschemeshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

### Thesaurus

Profiel: [`thesauri-betrokkenheid`](../../../shacl/thesauri/ldto-thesauri-betrokkenheid.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Beheerd begrip](#conceptshape) · `skos:prefLabel` | [Eis](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) | Een begrip heeft minstens één Nederlandstalige skos:prefLabel. |

## Entiteiten en verwijzingen

<a id="betrokkenheidshape"></a>

### Aard betrokkenheid

De rol van een actor bij een informatieobject, bijvoorbeeld Aanvrager of Architect.

[`BetrokkenheidShape`](../../../shacl/thesauri/ldto-thesauri-betrokkenheid.ttl)

Ook van toepassing: [Beheerd begrip](#conceptshape).

Vereiste typen: `skos:Concept`.

Patroon `^https://data\.razu\.nl/id/betrokkenheid/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `skos:inScheme` | [1] | [skos:ConceptScheme](#conceptschemeshape) | vereist: [betrokkenheid/8e5fc881…](https://data.razu.nl/id/betrokkenheid/8e5fc8818e2acb55185b9330d81a3b53) |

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

<a id="conceptschemeshape"></a>

### skos:ConceptScheme

[`ConceptSchemeShape`](../../../shacl/thesauri/ldto-thesauri-begrippen.ttl) · [Thesauri: gedeelde SKOS-regels](../begrippen/README.md#conceptschemeshape) · IRI

Patroon `^https://data\.razu\.nl/id/[^/]+/[^/]+$`

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `dcterms:hasFormat` | [1] | IRI | patroon `^https://context\.data\.razu\.nl/[a-z0-9]+\.json$` |
| `skos:description` | [1..*] | `rdf:langString` of `xsd:string` | — |
| `skos:prefLabel` | [1..*] | `rdf:langString` of `xsd:string` | — |
