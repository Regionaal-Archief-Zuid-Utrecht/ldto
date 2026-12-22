# LDTO-kern

> Automatisch gegenereerd door scripts/document.py op 2026-12-22 14:43:42 UTC. Wijzig de bron, niet dit bestand.

[Alle modellen en werkwijze](../README.md) · [Voorbeeld](../../examples/kranten/pilot/records.ttl) · [Diagram openen](model.svg)

<a id="aggregatieniveau"></a>

## Hoe werkt een aggregatieniveau?

**De Amerongsche Courant** is de titel van een krant. De beschrijving van de Serie verwijst naar twee verschillende dingen: het bovenliggende archief **Collectie kranten RAZU** en het begrip **Serie**. De pijlen hieronder volgen de richting van de RDF-relaties.

```mermaid
flowchart LR
    subgraph collectie["RDF-bestanden van de collectie"]
        krant["De Amerongsche Courant"] -->|ldto:isOnderdeelVan| archief["Collectie kranten RAZU"]
    end
    subgraph concepts["Thesaurus"]
        level["Serie"] -->|skos:inScheme| scheme["Aggregatieniveaus"]
    end
    krant -->|ldto:aggregatieniveau| level
```

In de [ontologie](../../def/ldto.ttl) is `ldto:aggregatieniveau` een `owl:ObjectProperty` met domein `ldto:Informatieobject` en bereik `rdfs:Resource`. De ontologie beschrijft de betekenis van de relatie. SHACL bepaalt welke waarden zijn toegestaan.

Het [RDF-bestand](../../examples/kranten/pilot/records.ttl) bevat de URI van het begrip, niet de tekst ‘Serie’. Het label en het lidmaatschap staan in de [thesaurusgegevens](../../examples/kranten/pilot/thesauri.ttl).

```turtle
<https://data.razu.nl/id/object/nl-wbdrazu-k50907905-689-11>
    <https://data.razu.nl/def/ldto/aggregatieniveau> <https://data.razu.nl/id/aggregatieniveau/cd4b9482eadd1fea35dbf01c9a05b093> .
```

Door deze waarde gelden naast de eisen voor het [Informatieobject](#informatieobjectshape) ook die voor [Serie](#serieshape). Vergelijk de regels voor [kranten](../kranten/README.md#serieshape) en [bouwdossiers](../bouwdossiers/README.md#serieshape). [Meer over de vertaling van MDTO naar LDTO](../../def/README.md).

## Klassendiagram

![Klassendiagram: LDTO-kern](model.svg)

## Inhoud

- [Validatieregels](#validatieregels)
- [Archief](#archiefshape)
- [Archiefstuk](#archiefstukshape)
- [Bronbestand](#bronbestandshape)
- [Component](#componentshape)
- [Dossier](#dossiershape)
- [ObjectShape](#objectshape)
- [Serie](#serieshape)
- [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape)
- [ldto:Bestand](#bestandshape)
- [ldto:ChecksumGegevens](#checksumgegevensshape)
- [ldto:DekkingInTijdGegevens](#dekkingintijdgegevensshape)
- [ldto:IdentificatieGegevens](#identificatiegegevensshape)
- [ldto:Informatieobject](#informatieobjectshape)
- [ldto:TermijnGegevens](#termijngegevensshape)
- [premis:File](#premisfileshape)
- [Actor (verwijzing)](#actorrefshape)
- [Aggregatieniveau (verwijzing)](#aggregatieniveaurefshape)
- [Algoritme (verwijzing)](#algoritmerefshape)
- [BeperkingGebruikType (verwijzing)](#beperkinggebruiktyperefshape)
- [Bestandsformaat (verwijzing)](#bestandsformaatrefshape)
- [Classificatie (verwijzing)](#classificatierefshape)
- [DekkingInTijdType (verwijzing)](#dekkingintijdtyperefshape)

## Validatieregels

De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, `[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.

### Basis

Profiel: [`core`](../../shacl/ldto-core.ttl)

| Onderdeel | Controle | Regel |
| --- | --- | --- |
| [Archiefstuk](#archiefstukshape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [Component](#componentshape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [Dossier](#dossiershape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [Serie](#serieshape) · `ldto:archiefvormer` | [Waarschuwing](../../shacl/ldto-core.ttl) | ldto:archiefvormer hoort alleen op een informatieobject met ldto:aggregatieniveau 'archief' (<https://data.razu.nl/id/aggregatieniveau/62d05f1b8d586edb7da7f257be926705>). |
| [ldto:Bestand](#bestandshape) | [Eis](../../shacl/ldto-core.ttl) | Breedte en hoogte worden samen opgegeven of allebei weggelaten. |
| [ldto:IdentificatieGegevens](#identificatiegegevensshape) · `rdfs:label` | [Waarschuwing](../../shacl/ldto-core.ttl) | Een rdfs:label is niet verplicht maar wel gewenst: geef het kenmerk context voor de gebruiker, bijvoorbeeld 'Inventarisnr. 325'. |

## Entiteiten en verwijzingen

<a id="archiefshape"></a>

### Archief

aggregatieniveau = Archief

[`ArchiefShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen: `ldto:Informatieobject`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | [0..*] | [Actor (verwijzing)](#actorrefshape) | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject. |
| Beperking gebruik<br>`ldto:beperkingGebruik` | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |

<a id="archiefstukshape"></a>

### Archiefstuk

aggregatieniveau = Archiefstuk

[`ArchiefstukShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen: `ldto:Informatieobject`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | [1..*] | [ldto:Informatieobject](#informatieobjectshape) of IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="bronbestandshape"></a>

### Bronbestand

doel van ldto:URLBestand

[`BronbestandShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [premis:File](#premisfileshape).

Vereiste typen: `premis:File`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Oorspronkelijke bestandsnaam<br>`premis:originalName` | [1] | `xsd:string` | Oorspronkelijke bestandsnaam, zoals gebruikt bij de overdracht van archiefvormer. |

<a id="componentshape"></a>

### Component

aggregatieniveau = Component

[`ComponentShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen: `ldto:Informatieobject`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | [1..*] | [ldto:Informatieobject](#informatieobjectshape) of IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="dossiershape"></a>

### Dossier

aggregatieniveau = Dossier

[`DossierShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen: `ldto:Informatieobject`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | [1..*] | [ldto:Informatieobject](#informatieobjectshape) of IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="objectshape"></a>

### ObjectShape

Een fysiek, digitaal of conceptueel ding dat van belang is voor een organisatie.

[`ObjectShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| MetadataFileLocationShape<br>`dcterms:hasFormat` | [1] | [premis:File](#premisfileshape) | Locatie van de het bestand waar de metadata van het object te vinden is. |
| Identificatie<br>`ldto:identificatie` | [0..*] | [ldto:IdentificatieGegevens](#identificatiegegevensshape) | Gegevens waarmee het object geïdentificeerd kan worden. |
| Naam<br>`ldto:naam` | [1] | `xsd:string` | Een betekenisvolle aanduiding waaronder het object bekend is.<br>min. lengte `1`<br>patroon `\S` |

<a id="serieshape"></a>

### Serie

aggregatieniveau = Serie

[`SerieShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [ObjectShape](#objectshape), [ldto:Informatieobject](#informatieobjectshape).

Vereiste typen: `ldto:Informatieobject`.

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Archiefvormer<br>`ldto:archiefvormer` | [0..*] | — | De organisatie die verantwoordelijk is voor het opmaken en/of ontvangen van het informatieobject.<br>[Waarschuwing](#validatieregels) |
| Beperking gebruik<br>`ldto:beperkingGebruik` | [0..*] | [ldto:BeperkingGebruikGegevens](#beperkinggebruikgegevensshape) | Een beperking die gesteld is aan het gebruik van het informatieobject. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | [1..*] | [ldto:Informatieobject](#informatieobjectshape) of IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |

<a id="beperkinggebruikgegevensshape"></a>

### ldto:BeperkingGebruikGegevens

[`BeperkingGebruikGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Termijn<br>`ldto:beperkingGebruikTermijn` | [0..1] | [ldto:TermijnGegevens](#termijngegevensshape) | De termijn waarbinnen de beperking op het gebruik van toepassing is. |
| beperkingGebruikType<br>`ldto:beperkingGebruikType` | [1] | [BeperkingGebruikType (verwijzing)](#beperkinggebruiktyperefshape) | Typering van de beperking. Op grond waarvan bepaald kan worden wie toegang heeft tot het informatieobject en welke voorwaarden op het gebruik van toepassing zijn. |

<a id="bestandshape"></a>

### ldto:Bestand

Een geordende verzameling van gegevens in elektronische vorm, die door een elektronisch apparaat onder één naam kan worden behandeld en aangesproken.

[`BestandShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [ObjectShape](#objectshape).

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Hoogte<br>`schema:height` | [0..1] | `xsd:integer` | Voor afbeeldingen: de hoogte in pixels. |
| Positie<br>`schema:position` | [0..1] | `xsd:integer` | Als meerdere bestanden een representatie van hetzelfde informatieobject zijn, dan geeft dit de positie van het bestand binnen de set. |
| Breedte<br>`schema:width` | [0..1] | `xsd:integer` | Voor afbeeldingen: de breedte in pixels. |
| URL bestand<br>`ldto:URLBestand` | [1] | [premis:File](#premisfileshape) en IRI | Actuele verwijzing naar het bestand. |
| Bestandsformaat<br>`ldto:bestandsformaat` | [1] | [Bestandsformaat (verwijzing)](#bestandsformaatrefshape) | De manier waarop de informatie in een computerbestand binair gecodeerd is. |
| Checksum<br>`ldto:checksum` | [1..*] | [ldto:ChecksumGegevens](#checksumgegevensshape) | Gegevens om te bepalen of het bestand beschadigd of gewijzigd is. |
| Is representatie van<br>`ldto:isRepresentatieVan` | [1] | [ldto:Informatieobject](#informatieobjectshape) of IRI | Verwijzing naar het informatieobject waarvan het bestand een (deel van de) fysieke representatie van is. |
| Omvang<br>`ldto:omvang` | [1] | `xsd:integer` | Aantal bytes in het bestand. |

<a id="checksumgegevensshape"></a>

### ldto:ChecksumGegevens

[`ChecksumGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Algoritme<br>`ldto:checksumAlgoritme` | [1] | [Algoritme (verwijzing)](#algoritmerefshape) | Het algoritme dat is gebruikt om de checksum te maken. |
| Datum checksum<br>`ldto:checksumDatum` | [1] | `xsd:dateTime` | Datum waarop de checksum is gemaakt. |
| Waarde<br>`ldto:checksumWaarde` | [1] | `xsd:string` | De waarde van de checksum. |

<a id="dekkingintijdgegevensshape"></a>

### ldto:DekkingInTijdGegevens

[`DekkingInTijdGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Begindatum<br>`ldto:dekkingInTijdBeginDatum` | [1] | `xsd:dateTime` of `xsd:date` of `xsd:gYearMonth` of `xsd:gYear` | Datum waar de inhoud van het informatieobject betrekking op heeft. Bij een periode is dit de begindatum. |
| Einddatum<br>`ldto:dekkingInTijdEindDatum` | [0..1] | `xsd:dateTime` of `xsd:date` of `xsd:gYearMonth` of `xsd:gYear` | Einddatum van de periode waar de inhoud van het informatieobject betrekking op heeft. |
| Dekking in tijd type<br>`ldto:dekkingInTijdType` | [1] | [DekkingInTijdType (verwijzing)](#dekkingintijdtyperefshape) | — |

<a id="identificatiegegevensshape"></a>

### ldto:IdentificatieGegevens

[`IdentificatieGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `rdfs:label` | [0..*] | — | [Waarschuwing](#validatieregels) |
| Bron<br>`ldto:identificatieBron` | [1] | `xsd:string` | Herkomst van het kenmerk. |
| Kenmerk<br>`ldto:identificatieKenmerk` | [1] | `xsd:string` | Een kenmerk waarmee een object geïdentificeerd kan worden. |

<a id="informatieobjectshape"></a>

### ldto:Informatieobject

Een op zichzelf staand geheel van gegevens met een eigen identiteit.

[`InformatieobjectShape`](../../shacl/ldto-core.ttl)

Ook van toepassing: [ObjectShape](#objectshape).

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Aggregatieniveau<br>`ldto:aggregatieniveau` | [1] | [Aggregatieniveau (verwijzing)](#aggregatieniveaurefshape) | Het aggregatieniveau van het informatieobject. |
| Classificatie<br>`ldto:classificatie` | [1..*] | [Classificatie (verwijzing)](#classificatierefshape) | Ordening van informatieobjecten in een logisch verband, zoals vastgelegd in een classificatieschema. |
| Dekking in tijd<br>`ldto:dekkingInTijd` | [1..*] | [ldto:DekkingInTijdGegevens](#dekkingintijdgegevensshape) | Een tijdstip of de periode waarop de inhoud van het informatieobject betrekking heeft. |
| Is onderdeel van<br>`ldto:isOnderdeelVan` | [0..*] | [ldto:Informatieobject](#informatieobjectshape) of IRI | De direct bovenliggende aggregatie waar dit informatieobject onderdeel van is. |
| Omschrijving<br>`ldto:omschrijving` | [0..*] | `xsd:string` | Omschrijving van de inhoud van het informatieobject.<br>min. lengte `1`<br>patroon `\S` |
| Raadpleeglocatie<br>`ldto:raadpleeglocatie` | [0..*] | — | Actuele verwijzing naar de locatie waar het informatieobject ter inzage ligt. |
| Trefwoord<br>`ldto:trefwoord` | [0..*] | `xsd:string` | Trefwoord dat aan het informatieobject is toegekend.<br>min. lengte `1` |

<a id="termijngegevensshape"></a>

### ldto:TermijnGegevens

[`TermijnGegevensShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| Einddatum<br>`ldto:termijnEinddatum` | [0..1] | `xsd:date` | Datum waarop de termijn eindigt. |
| Looptijd<br>`ldto:termijnLooptijd` | [0..1] | `xsd:duration` | De hoeveelheid tijd waarin de termijnEinddatum bereikt wordt, nadat de trigger heeft plaatsgevonden. |

<a id="premisfileshape"></a>

### premis:File

Alles bestanden in de opslag zijn een Premis File.

[`PremisFileShape`](../../shacl/ldto-core.ttl)

| Eigenschap | Aantal | Waarde of doel | Toelichting en eisen |
| --- | --- | --- | --- |
| `premis:originalName` | [0..1] | `xsd:string` | Oorspronkelijke bestandsnaam, zoals gebruikt bij de overdracht van archiefvormer. |

<a id="actorrefshape"></a>

### Actor (verwijzing)

Verwijzing naar een actor (archiefvormer, betrokkene): een ldto:Actor- of skos:Concept-node, of een IRI uit https://data.razu.nl/id/actor/.

[`ActorRefShape`](../../shacl/ldto-core.ttl)

Alternatieven: `ldto:Actor` of `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/actor/`.


<a id="aggregatieniveaurefshape"></a>

### Aggregatieniveau (verwijzing)

Verwijzing naar een aggregatieniveau: een skos:Concept-node of een IRI uit https://data.razu.nl/id/aggregatieniveau/.

[`AggregatieniveauRefShape`](../../shacl/ldto-core.ttl)

Alternatieven: `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/aggregatieniveau/`.


<a id="algoritmerefshape"></a>

### Algoritme (verwijzing)

Verwijzing naar een checksum-algoritme: een skos:Concept-node of een IRI uit https://data.razu.nl/id/algoritme/.

[`AlgoritmeRefShape`](../../shacl/ldto-core.ttl)

Alternatieven: `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/algoritme/`.


<a id="beperkinggebruiktyperefshape"></a>

### BeperkingGebruikType (verwijzing)

Verwijzing naar een beperkingGebruikType: een skos:Concept-node of een IRI uit https://data.razu.nl/id/beperkinggebruiktype/.

[`BeperkingGebruikTypeRefShape`](../../shacl/ldto-core.ttl)

Alternatieven: `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/beperkinggebruiktype/`.


<a id="bestandsformaatrefshape"></a>

### Bestandsformaat (verwijzing)

Verwijzing naar een bestandsformaat: een skos:Concept-node of een IRI uit https://data.razu.nl/id/bestandsformaat/.

[`BestandsformaatRefShape`](../../shacl/ldto-core.ttl)

Alternatieven: `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/bestandsformaat/`.


<a id="classificatierefshape"></a>

### Classificatie (verwijzing)

Verwijzing naar een classificatie ('soort'): een skos:Concept-node of een IRI uit https://data.razu.nl/id/soort/.

[`ClassificatieRefShape`](../../shacl/ldto-core.ttl)

Alternatieven: `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/soort/`.


<a id="dekkingintijdtyperefshape"></a>

### DekkingInTijdType (verwijzing)

Verwijzing naar een dekkingInTijdType: een skos:Concept-node of een IRI uit https://data.razu.nl/id/dekkingintijdtype/.

[`DekkingInTijdTypeRefShape`](../../shacl/ldto-core.ttl)

Alternatieven: `skos:Concept` of IRI met patroon `^https://data\.razu\.nl/id/dekkingintijdtype/`.
