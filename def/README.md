# Van MDTO naar LDTO

[Start](../README.md) · [Architectuur](../ARCHITECTUUR.md) · [Ontologie in Turtle](ldto.ttl) · [Klassendiagram](../docs/core/model.svg)

[MDTO](https://www.nationaalarchief.nl/archiveren/mdto) is de standaard van het
Nationaal Archief voor het vastleggen en uitwisselen van metagegevens.
Het Nationaal Archief biedt ook een [RDF-ontologie voor MDTO](https://www.nationaalarchief.nl/archiveren/mdto/rdf-ontologie).
Waarom heeft het RAZU voor het e-depot dan een eigen ontologie ontwikkeld?

## Waarom een eigen ontologie?

We willen de metadata van verschillende collecties met elkaar kunnen verbinden.
Daarom maken we in LDTO onderscheid tussen **iets beschrijven** en **ernaar
verwijzen**. Een begrip dat we in meerdere collecties gebruiken, beschrijven
we één keer in een beheerde thesaurus. In de RDF-bestanden van de collecties
verwijzen we rechtstreeks naar dat begrip.

Daarvoor gebruiken we een **URI**: een unieke identificatie die we onafhankelijk
van de naam van het begrip kunnen gebruiken. In RDF kunnen we uitspraken uit
verschillende bestanden combineren zodra ze over dezelfde URI gaan. Zo kunnen
we alle informatieobjecten met hetzelfde aggregatieniveau terugvinden, ook als
de naam van dat niveau verandert of in meerdere talen beschikbaar is.

## Waarom een URI voor het aggregatieniveau?

Neem het aggregatieniveau *Serie*. In MDTO beschrijft een gegevensgroep
het gebruikte begrip en de bron ervan. In LDTO leggen we die informatie
op twee plaatsen vast:

- **In de collectie** verwijst `ldto:aggregatieniveau` rechtstreeks van het
  informatieobject naar de URI van het begrip *Serie*.
- **In de thesaurus** staat bij diezelfde URI hoe het begrip heet
  (`skos:prefLabel`) en bij welke thesaurus het hoort (`skos:inScheme`).

Een krantenserie en een serie bouwdossiers hebben elk een eigen URI. Voor
hun aggregatieniveau verwijzen ze naar **dezelfde** URI. Zo delen ze een
begrip zonder dat we de twee series aan elkaar gelijkstellen.

**[Bekijk het uitgewerkte voorbeeld: De Amerongsche Courant](../docs/core/README.md#aggregatieniveau).**
Het diagram laat zien waarom de verwijzing naar het niveau *Serie* iets
anders is dan de verwijzing naar het bovenliggende archief. De generator
leest de ontologie, de kernregels en de RDF-gegevens van de krantenpilot.

## Wanneer volstaat een lokale beschrijving?

Niet alles krijgt een eigen URI. Een [betrokken organisatie in een bouwdossier](../docs/bouwdossiers/README.md#bouwdossierorganisatieshape)
kan lokaal als blank node beschreven zijn. Een [beheerde actor](../docs/thesauri/actoren/README.md)
heeft juist een eigen URI en hoort bij de actorthesaurus.

## Hoe blijft de relatie met MDTO zichtbaar?

De [LDTO-ontologie](ldto.ttl) definieert de klassen en eigenschappen die we
gebruiken. Waar een LDTO-term inhoudelijk nauw aansluit bij een MDTO-term,
leggen we die relatie vast met `skos:closeMatch`. Daarmee geven we de
inhoudelijke overeenkomst aan zonder te veronderstellen dat beide modellen
de gegevens op dezelfde manier structureren. De [SHACL-profielen](../shacl/)
bepalen hoe we de termen in een collectie toepassen.

## Onderhoud

Wijzig definities en verwijzingen naar MDTO in [ldto.ttl](ldto.ttl).
De [modeldocumentatie](../docs/README.md) combineert deze definities met de
regels uit SHACL. Volg na een wijziging de
[instructies voor modelbeheer](../README.md#modelbeheer).

## English

The [ontology](ldto.ttl) defines LDTO terms and relates them to MDTO using
`skos:closeMatch`. The [worked example](../docs/core/README.md#aggregatieniveau)
shows how an RDF file links to a controlled term rather than repeating its
description. See the [collection profiles](../docs/README.md) for validation rules.
