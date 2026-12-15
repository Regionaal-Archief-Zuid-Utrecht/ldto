import sys
from pathlib import Path

import pytest
import pyshacl
from rdflib import Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, SH, SKOS

# Ensure project root (containing the 'scripts' module) is on sys.path
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.validate import validate_rdf, load_shapes_with_imports, ALLOWED_EXTENSIONS


TESTS_ROOT = Path(__file__).parent


def iter_data_files(expectation: str):
    """Yield (data_file, shapes_type) pairs for tests/<shapes_type>/<expectation>/.

    - <shapes_type>  -> name of the SHACL profile (e.g. core, newspapers, all)
    - <expectation>  -> 'valid', 'invalid' or 'warning'
    """
    for shapes_dir in TESTS_ROOT.iterdir():
        if not shapes_dir.is_dir():
            continue

        data_dir = shapes_dir / expectation
        if not data_dir.is_dir():
            continue

        for data_file in data_dir.iterdir():
            if not data_file.is_file():
                continue
            if not any(str(data_file).endswith(ext) for ext in ALLOWED_EXTENSIONS):
                continue

            yield data_file, shapes_dir.name


def iter_test_cases():
    """Yield pytest parameters for all valid/invalid test files."""
    for expectation in ("valid", "invalid"):
        for data_file, shapes_type in iter_data_files(expectation):
            test_id = f"{shapes_type}-{expectation}-{data_file.name}"
            yield pytest.param(
                data_file, shapes_type, expectation == "valid", id=test_id
            )


@pytest.mark.parametrize("data_file,shapes_type,expected_conforms", list(iter_test_cases()))
def test_files_against_ldto_profiles(data_file: Path, shapes_type: str, expected_conforms: bool):
    """Validate all test files using scripts/validate.py according to directory naming.

    - tests/<shapes_type>/valid/*   -> must conform (validate.py exit code 0)
    - tests/<shapes_type>/invalid/* -> must NOT conform (validate.py exit code != 0)
    - tests/<shapes_type>/warning/* -> must conform but emit >= 1 sh:Warning
                                       (see test_warning_files)
    """
    status = validate_rdf(str(data_file), shapes_type)

    if expected_conforms:
        assert status == 0, (
            f"Expected validation to succeed for {data_file} with profile '{shapes_type}', "
            f"but validate.py returned status {status}."
        )
    else:
        assert status == 1, (
            f"Expected validation to fail for {data_file} with profile '{shapes_type}', "
            f"but validate.py returned status {status}."
        )


def iter_warning_cases():
    """Yield pytest parameters for files under tests/<shapes_type>/warning/.

    These files must conform (no sh:Violation) but produce at least one
    sh:Warning result.
    """
    for data_file, shapes_type in iter_data_files("warning"):
        test_id = f"{shapes_type}-warning-{data_file.name}"
        yield pytest.param(data_file, shapes_type, id=test_id)


@pytest.mark.parametrize("data_file,shapes_type", list(iter_warning_cases()))
def test_warning_files(data_file: Path, shapes_type: str):
    """Files in tests/<shapes_type>/warning/ must conform but emit >= 1 sh:Warning."""
    data_graph = Graph()
    data_graph.parse(str(data_file), format="turtle")
    shapes_graph = load_shapes_with_imports(shapes_type)

    _, results_graph, _ = pyshacl.validate(
        data_graph,
        shacl_graph=shapes_graph,
        inference="rdfs",
        advanced=True,
        abort_on_first=False,
        meta_shacl=False,
        debug=False,
    )

    severities = {
        results_graph.value(r, SH.resultSeverity) or SH.Violation
        for r in results_graph.subjects(RDF.type, SH.ValidationResult)
    }
    assert SH.Violation not in severities, (
        f"Expected only warnings for {data_file} with profile '{shapes_type}', "
        f"but found sh:Violation results."
    )
    assert SH.Warning in severities, (
        f"Expected at least one sh:Warning for {data_file} with profile '{shapes_type}', "
        f"but found none."
    )


EXAMPLES_DIR = PROJECT_ROOT / "examples"

# Examples are validated against the profile of their collection.
EXAMPLE_PROFILES = {
    "kranten": "newspapers",
    "bouwdossiers": "bouwdossiers",
    "thesauri": "thesauri",
}


def test_examples_conform_to_their_profile():
    """Example files must conform to the profile of their collection."""
    assert EXAMPLES_DIR.is_dir(), f"Examples directory not found: {EXAMPLES_DIR}"

    for example_file in EXAMPLES_DIR.rglob("*"):
        if not example_file.is_file():
            continue
        if not any(str(example_file).endswith(ext) for ext in ALLOWED_EXTENSIONS):
            continue

        profile = EXAMPLE_PROFILES.get(example_file.parent.name, "core")
        status = validate_rdf(str(example_file), profile)
        assert status == 0, (
            f"Expected example {example_file} to conform to '{profile}' profile, "
            f"but validate.py returned status {status}."
        )


LOCATIES = EXAMPLES_DIR / "thesauri" / "locaties.ttl"
ADRESSEN = EXAMPLES_DIR / "thesauri" / "adressen.ttl"
SCHEMA = Namespace("http://schema.org/")
BAG = Namespace("http://bag.basisregistraties.overheid.nl/def/bag#")
GEO = Namespace("http://www.opengis.net/ont/geosparql#")
LDTO = Namespace("https://data.razu.nl/def/ldto/")


def conforms_to(graph, profile):
    conforms, _, _ = pyshacl.validate(
        graph, shacl_graph=load_shapes_with_imports(profile),
        advanced=True, inference="rdfs", allow_warnings=True,
    )
    return conforms


@pytest.mark.parametrize("record", sorted((EXAMPLES_DIR / "bouwdossiers").glob("*.ttl")))
def test_bouwdossier_integraal(record):
    data = Graph().parse(record)
    assert not conforms_to(data, "bouwdossiers-integraal")
    data.parse(ADRESSEN)
    assert not conforms_to(data, "bouwdossiers-integraal")
    data.parse(LOCATIES)
    assert conforms_to(data, "bouwdossiers-integraal")


def test_component_only_allowed_in_core():
    data = Graph().parse(EXAMPLES_DIR / "kranten" / "1_titel.meta.json", format="json-ld")
    subject = next(data.subjects(LDTO.aggregatieniveau))
    component = URIRef("https://data.razu.nl/id/aggregatieniveau/2cb05e4bb7830be982f0922fed86b4cd")
    data.set((subject, LDTO.aggregatieniveau, component))
    assert conforms_to(data, "core")
    for profile in ("newspapers", "bouwdossiers", "newspapers-integraal", "bouwdossiers-integraal"):
        assert not conforms_to(data, profile), profile


def test_address_list_is_self_contained():
    assert conforms_to(Graph().parse(ADRESSEN), "thesauri-adres")


@pytest.mark.parametrize("defect", [
    "missing_postal_type", "wrong_list", "wrong_bag_link", "historical_bag_id",
    "missing_street_place", "unnamed_address", "historical_bag_link",
])
def test_address_list_rejects_invalid_entries(defect):
    data = Graph().parse(ADRESSEN)
    address = data.value(predicate=RDF.type, object=BAG.Nummeraanduiding)
    if defect == "missing_postal_type":
        data.remove((address, RDF.type, SCHEMA.PostalAddress))
    elif defect == "wrong_list":
        other = URIRef("https://data.razu.nl/id/adres/andere-lijst")
        scheme = data.value(address, SKOS.inScheme)
        for pred, obj in data.predicate_objects(scheme):
            data.add((other, pred, obj))
        data.set((address, SKOS.inScheme, other))
    elif defect == "wrong_bag_link":
        data.set((address, SKOS.exactMatch, URIRef(
            "http://bag.basisregistraties.overheid.nl/bag/id/nummeraanduiding/0321200000009999"
        )))
    elif defect == "historical_bag_id":
        historical = next(data.subjects(SKOS.note))
        data.add((historical, BAG.identificatie, Literal("0321200000005558")))
    elif defect == "historical_bag_link":
        historical = next(data.subjects(SKOS.note))
        data.add((historical, SKOS.exactMatch, data.value(address, SKOS.exactMatch)))
    elif defect == "missing_street_place":
        data.remove((data.value(address, BAG.ligtAan), BAG.ligtIn, None))
    else:
        data.remove((address, SCHEMA.name, None))
    assert not conforms_to(data, "thesauri-adres")


@pytest.mark.parametrize("profile", ["thesauri-locatie", "bouwdossiers-integraal"])
def test_place_geometry_does_not_require_building_label(profile):
    assert conforms_to(Graph().parse(LOCATIES), profile)


@pytest.mark.parametrize("predicate,value", [
    (RDF.type, SCHEMA.Place),
    (RDF.type, LDTO.Locatie),
    (RDF.type, SKOS.Concept),
    (SKOS.inScheme, None),
    (SCHEMA.name, None),
    (GEO.hasGeometry, None),
    (SCHEMA.isPartOf, None),
    (BAG.identificatie, None),
    (SKOS.exactMatch, URIRef("http://bag.basisregistraties.overheid.nl/bag/id/woonplaats/2106")),
])
def test_incomplete_woonplaats(predicate, value):
    data = Graph().parse(LOCATIES)
    ameide = data.value(predicate=RDF.type, object=BAG.Woonplaats)
    data.remove((ameide, predicate, value))
    assert not conforms_to(data, "thesauri-locatie")


def test_bag_link_must_match_identification():
    data = Graph().parse(LOCATIES)
    ameide = data.value(predicate=RDF.type, object=BAG.Woonplaats)
    data.set((ameide, BAG.identificatie, Literal("2107")))
    assert not conforms_to(data, "thesauri-locatie")


def test_newspaper_can_cover_a_region_but_requires_its_description_when_merged():
    data = Graph().parse(EXAMPLES_DIR / "kranten" / "1_titel.meta.json", format="json-ld")
    places = Graph().parse(LOCATIES)
    region = places.value(predicate=SCHEMA.name, object=Literal("Bommelerwaard", lang="nl"))
    serie = next(data.subjects(LDTO.dekkingInRuimte))
    data.set((serie, LDTO.dekkingInRuimte, region))
    assert conforms_to(data, "newspapers")
    assert not conforms_to(data, "newspapers-integraal")
    assert conforms_to(data + places, "newspapers-integraal")