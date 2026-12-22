import re
import sys
from xml.etree import ElementTree
from pathlib import Path

import pytest
from rdflib import Literal, SH

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import document, draw


@pytest.fixture(scope="module")
def pages():
    return dict(document.documents())


def test_documentation_current(pages):
    for path, content in pages.items():
        assert draw.current(path, content), (
            f"Regenerate {path.name} with python scripts/document.py"
        )


def test_links_and_anchors(pages):
    # Check both directions between the hand-written guides and generated pages.
    guides = {ROOT / name: (ROOT / name).read_text(encoding="utf-8")
              for name in ("README.md", "def/README.md", "scripts/README.md", "ARCHITECTUUR.md")}
    documents = {**guides, **pages}
    for path, content in documents.items():
        for href in re.findall(r"\]\(([^)]+)\)", content):
            if href.startswith(("http:", "https:")):
                continue
            target, _, anchor = href.partition("#")
            destination = (path.parent / target).resolve() if target else path
            assert destination.exists(), (path.name, href)
            if anchor:
                page = documents.get(destination) or destination.read_text(encoding="utf-8")
                headings = {re.sub(r"[^\w -]", "", title.lower()).replace(" ", "-")
                            for title in re.findall(r"^#+ (.+)$", page, re.MULTILINE)}
                assert f'id="{anchor}"' in page or anchor in headings, href


def test_published_diagram_links(pages):
    for page in pages:
        if page.parent == document.DOCS:
            continue
        diagram = page.with_name("model.svg")
        for element in ElementTree.parse(diagram).iter():
            href = element.get("{http://www.w3.org/1999/xlink}href")
            if href:
                assert (diagram.parent / href).is_file(), (diagram, href)


@pytest.mark.parametrize("folder", ["kranten", "bouwdossiers"])
def test_four_diagrams_before_preview(pages, folder):
    page = pages[document.DOCS / folder / "README.md"]
    guide = page.split("![Klassendiagram:", 1)[0]
    for filename, phases in [("model.svg", "A + B + C"), ("model-uitgeklapt.svg", "A + B + C"),
                             ("profiel-bestand.svg", "A"), ("profiel-collectie.svg", "A + B")]:
        assert f"]({filename}) | {phases} |" in guide
        assert f"]({folder}/{filename})" in pages[document.DOCS / "README.md"]


def test_newspaper_stage_boundaries(pages):
    page = pages[document.DOCS / "kranten/README.md"]
    local, rest = page.split("### B · Collectie")
    collection, integral = rest.split("### C · Integraal")
    assert "Aflevering en jaargang" in local
    assert "ALTO-XML" in collection and "ALTO-XML" not in local
    assert "Auteursrecht en Openbaarheid" in integral
    assert "`ldto:isOnderdeelVan` | A, B | [1] | [Serie]" in page
    assert "`ldto:dekkingInRuimte` | A, C | [1..*] | [schema:Place]" in page
    assert "[schema:Newspaper](#newspapershape) [1]" in page
    assert "[schema:PublicationVolume](#publicationvolumeshape) [0..1]" in page
    assert "`ldto:beperkingGebruik` | A, C | [2]" in page
    assert "`rdfs:label` | A | [0..*]" in page
    assert "[Waarschuwing]" in local
    assert "schema:PostalAddress" not in page
    assert "bag:Woonplaats" not in page and "BAG-koppeling" not in page
    assert "../thesauri/locaties/README.md#plaatsshape" in page


def test_only_generation_time_is_ignored(tmp_path):
    path = tmp_path / "model.md"
    marker = "Automatisch gegenereerd door scripts/document.py op "
    path.write_text(marker + "2025-01-01 10:30:00 UTC\nEis")
    assert draw.current(path, marker + "2026-02-01 12:20:59 UTC\nEis")
    assert not draw.current(path, marker + "2026-02-01 12:20:59 UTC\nAndere eis")


def test_dossier_collection_phase(pages):
    page = pages[document.DOCS / "bouwdossiers/README.md"]
    assert "### B · Collectie" in page and "bouwdossiers-collectie" in page
    assert "`ldto:beperkingGebruik` | A, C | [2..*]" in page
    assert "[Archief](#archiefshape) of [Serie](#serieshape)" in page
    assert "`schema:address` | A, C | [1] | [schema:PostalAddress]" in page
    assert "../thesauri/adressen/README.md#adresshape" in page


def test_municipal_delivery_guide(pages):
    guide = pages[document.DOCS / "bouwdossiers/aanleverspecificatie.md"]
    assert "Concept voor gemeenten" in guide
    assert "README.md" not in guide
    assert "| Dossiernummer of ander kenmerk | Nodig |" in guide
    assert "| Betrokkenen | Aanvullend |" in guide
    assert "| Rol bij het dossier | Nodig |" in guide
    assert "| Status van het gebruik | Nodig (minimaal 2) |" in guide
    assert "| Openbaarheid volgens de Archiefwet | Nodig |" in guide
    assert "| Auteursrecht | Nodig |" in guide
    assert "{{" not in guide and "ldto:" not in guide


def test_delivery_guide_follows_profile_changes():
    graph = draw.merged_shapes_graph("bouwdossiers-integraal")
    template = document.delivery_template("bouwdossiers")
    category = next(graph.subjects(SH.qualifiedValueShape, document.SHAPES.AuteursrechtShape))
    graph.set((category, SH.qualifiedMinCount, Literal(2)))
    guide = document.delivery_page(graph, template)
    assert "| Auteursrecht | Nodig (minimaal 2) |" in guide
    assert "| Openbaarheid volgens de Archiefwet | Nodig |" in guide
    graph.remove((None, SH.path, document.LDTO.dekkingInRuimte))
    with pytest.raises(ValueError, match="DossierShape ldto:dekkingInRuimte"):
        document.delivery_page(graph, template)


@pytest.mark.parametrize("variant", draw.VARIANTS)
def test_diagram_source_current(variant):
    profile, view, stem = draw.diagram_spec(variant)
    origins = {}
    graph = draw.merged_shapes_graph(profile, origins)
    source = str(draw.find_shapes_file(profile).relative_to(ROOT))
    expected = draw.generate_puml(graph, source, view=view, origins=origins)
    assert draw.current(ROOT / "uml" / f"ldto-{stem}.puml", expected), (
        "Regenerate diagrams with python scripts/draw.py"
    )
