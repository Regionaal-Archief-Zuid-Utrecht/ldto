import sys
from pathlib import Path

import pytest
from rdflib import URIRef

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import draw


def diagram(variant, view=None):
    profile, projection, _ = draw.diagram_spec(variant, view)
    origins = {}
    graph = draw.merged_shapes_graph(profile, origins)
    return draw.generate_puml(graph, profile, view=projection, origins=origins)


@pytest.mark.parametrize("view", ["compact", "expanded"])
def test_newspaper_relations(view):
    text = diagram("kranten", view)
    assert '"Serie" --> "Archief" : ldto:isOnderdeelVan [1]' in text
    assert '"Archiefstuk" --> "Serie" : ldto:isOnderdeelVan [1]' in text
    assert '"ldto:Bestand" --> "Archiefstuk" : ldto:isRepresentatieVan [1]' in text
    assert text.count("ldto:isOnderdeelVan") == 2
    assert text.count("ldto:dekkingInRuimte") == 1
    assert '"Serie" --> "schema:Place" : ldto:dekkingInRuimte [1..*]' in text
    assert '"schema:PublicationIssue" --> "schema:Newspaper" : schema:isPartOf [1]' in text
    assert '"schema:PublicationIssue" --> "schema:PublicationVolume" : schema:isPartOf [0..1]' in text
    assert '"Component"' not in text and '"Dossier"' not in text


def test_hierarchy_follows_the_constraint_not_the_profile_name():
    graph = draw.merged_shapes_graph("kranten-collectie")
    prop = URIRef("https://data.razu.nl/def/ldto-shacl/KrantRepresentatieShape")
    node = graph.value(prop, draw.SH.node)
    level = graph.value(node, draw.SH.property)
    graph.set((level, draw.SH.hasValue,
               URIRef("https://data.razu.nl/id/aggregatieniveau/cd4b9482eadd1fea35dbf01c9a05b093")))
    assert '"ldto:Bestand" --> "Serie" : ldto:isRepresentatieVan [1]' in draw.generate_puml(graph, "test")


def test_compact_links_and_expansion():
    compact = diagram("kranten")
    expanded = diagram("kranten-integraal")
    assert '<<referentie>> [[../thesauri/locaties/model.svg]]' in compact
    assert '<<referentie>> [[../thesauri/publicaties/model.svg]]' in compact
    assert "bag:Woonplaats" not in compact
    assert "bag:Woonplaats" not in expanded
    assert '"schema:Place" <|-- "bag:Woonplaats"' in diagram("thesauri-locatie")
    assert "schema:PostalAddress" not in expanded
    assert "Locatie (verwijzing)" not in expanded
    assert 'class "ldto:Actor"' in diagram("thesauri-actor")


def test_building_address_boundary():
    compact = diagram("bouwdossiers")
    expanded = diagram("bouwdossiers-integraal")
    assert '"schema:PostalAddress" <<referentie>> [[../thesauri/adressen/model.svg]]' in compact
    assert "bag:ligtIn" not in compact
    assert expanded.count("bag:ligtIn") == 2
    assert '"Component"' not in expanded
    for parent in ("Archief", "Serie"):
        assert f'"Dossier" --> "{parent}" : ldto:isOnderdeelVan [1] (alternatief, totaal)' in compact
    assert '"Archiefstuk" --> "Dossier" : ldto:isOnderdeelVan [1]' in compact
    assert '"Dossier" --> "Bouwdossierlocatie" : ldto:dekkingInRuimte [1..*] (blank node of IRI)' in compact


def test_profile_does_not_borrow_integral_rules():
    local = diagram("kranten", "profile")
    assert '"Newspaper (verwijzing)"' in local
    assert 'class "schema:Place"' not in local
    assert '"Serie" --> "Archief"' not in local
    assert draw.diagram_spec("kranten", "profile")[2] != draw.diagram_spec("kranten")[2]
