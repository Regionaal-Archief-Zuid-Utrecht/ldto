# Van MDTO naar LDTO

[Start](../README.md) · [Architectuur](../ARCHITECTUUR.md) · [Ontologie in Turtle](ldto.ttl) · [Klassendiagram](../docs/core/model.svg)

[MDTO](https://www.nationaalarchief.nl/archiveren/mdto) is de standaard van het
Nationaal Archief voor het vastleggen en uitwisselen van metagegevens.
Het RAZU gebruikt de daarvan afgeleide LDTO-ontologie voor duurzame opslag
en toegang in een RDF-graaf. De [ontologie](ldto.ttl) definieert de klassen
en eigenschappen. Waar een LDTO-term inhoudelijk nauw aansluit bij een
MDTO-term, legt `skos:closeMatch` die relatie vast. De [SHACL-profielen](../shacl/)
bepalen hoe we de termen in een collectie toepassen.

## Waarom een URI voor het aggregatieniveau?

In MDTO beschrijft een gegevensgroep het gebruikte begrip en de bron ervan.
In LDTO verwijst het informatieobject rechtstreeks naar de URI van dat begrip.
De Nederlandse naam en de relatie met de thesaurus staan bij het begrip zelf.
Daardoor kunnen verschillende collecties hetzelfde begrip gebruiken zonder
de beschrijving steeds te herhalen.

**[Bekijk het uitgewerkte voorbeeld: De Amerongsche Courant](../docs/core/README.md#aggregatieniveau).**
Het diagram laat zien waarom de verwijzing naar het niveau *Serie* iets
anders is dan de verwijzing naar het bovenliggende archief. De generator
leest de ontologie, de kernregels en de RDF-gegevens van de krantenpilot.

Niet alles krijgt een eigen URI. Een [betrokken organisatie in een bouwdossier](../docs/bouwdossiers/README.md#bouwdossierorganisatieshape)
kan lokaal als blank node beschreven zijn. Een [beheerde actor](../docs/thesauri/actoren/README.md)
heeft juist een eigen URI en hoort bij de actorthesaurus.

## Onderhoud

Wijzig definities en verwijzingen naar MDTO in [ldto.ttl](ldto.ttl).
De [modeldocumentatie](../docs/README.md) combineert deze definities met de
regels uit SHACL. Volg na een wijziging de
[instructies voor modelbeheer](../README.md#modelbeheer).

## English

The [ontology](ldto.ttl) defines LDTO terms and relates them to MDTO using
`skos:closeMatch`. The [worked example](../docs/core/README.md#aggregatieniveau)
shows how a record links to a controlled term rather than repeating its
description. See the [collection profiles](../docs/README.md) for validation rules.
