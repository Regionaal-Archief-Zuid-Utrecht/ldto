import sys
from pathlib import Path

import pytest
import pyshacl
from rdflib import BNode, Graph, Literal, Namespace, URIRef
from rdflib.namespace import RDF, SH, SKOS

# Ensure project root (containing the 'scripts' module) is on sys.path
PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.validate import validate_rdf, load_shapes_with_imports, ALLOWED_EXTENSIONS


TESTS_ROOT = Path(__file__).parent


def iter_data_files(expectation: str):
    """Yield (data_file, shapes_type) pairs for tests/<shapes_type>/<expectation>/.

    - <shapes_type>  -> name of the SHACL profile (e.g. core, kranten, all)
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
    "kranten": "kranten",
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
        if example_file.parent == PILOT:
            profile = "kranten-collectie" if example_file.name == "records.ttl" else "thesauri"
        status = validate_rdf(str(example_file), profile)
        assert status == 0, (
            f"Expected example {example_file} to conform to '{profile}' profile, "
            f"but validate.py returned status {status}."
        )


LOCATIES = EXAMPLES_DIR / "thesauri" / "locaties.ttl"
PILOT = EXAMPLES_DIR / "kranten" / "pilot"
ADRESSEN = EXAMPLES_DIR / "thesauri" / "adressen.ttl"
BEPERKINGEN = EXAMPLES_DIR / "thesauri" / "beperkinggebruiktype.ttl"
BETROKKENHEID = EXAMPLES_DIR / "thesauri" / "betrokkenheid.ttl"
PNV = Namespace("https://w3id.org/pnv#")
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
    if record.name == "example.ttl":
        assert conforms_to(data, "bouwdossiers")
        assert not conforms_to(data, "bouwdossiers-collectie")
        data.parse(record.with_name("record_1036572 example.ttl"))
    assert conforms_to(data, "bouwdossiers-collectie")
    assert not conforms_to(data, "bouwdossiers-integraal")
    data.parse(ADRESSEN)
    assert not conforms_to(data, "bouwdossiers-integraal")
    data.parse(LOCATIES)
    assert not conforms_to(data, "bouwdossiers-integraal")
    data.parse(BEPERKINGEN)
    if (None, LDTO.betrokkene, None) in data:
        assert not conforms_to(data, "bouwdossiers-integraal")
        data.parse(BETROKKENHEID)
    assert conforms_to(data, "bouwdossiers-integraal")


@pytest.fixture
def bouwdata():
    return Graph().parse(EXAMPLES_DIR / "bouwdossiers" / "record_1036572 example.ttl")


@pytest.fixture
def langbroek():
    return Graph().parse(EXAMPLES_DIR / "bouwdossiers" / "record_898_langbroek_example.ttl")


@pytest.mark.parametrize("defect", ["concept", "organization", "label", "person", "name", "scheme"])
def test_bouwdossier_company(defect):
    data = Graph().parse(EXAMPLES_DIR / "bouwdossiers" / "example.ttl")
    company = next(data.objects(None, LDTO.betrokkeneActor))
    if defect == "concept":
        data.remove((company, RDF.type, SKOS.Concept))
    elif defect == "organization":
        data.remove((company, RDF.type, SCHEMA.Organization))
    elif defect == "label":
        data.remove((company, SKOS.prefLabel, None))
    elif defect == "person":
        data.add((company, RDF.type, URIRef("https://personsincontext.org/model#PersonObservation")))
    elif defect == "name":
        data.add((company, PNV.hasName, URIRef("https://data.razu.nl/id/persoonsnaam/voorbeeld")))
    else:
        data.add((company, SKOS.inScheme, URIRef("https://data.razu.nl/id/actor/bd4867122112bf6248d97334ea20479e")))
    assert not conforms_to(data, "bouwdossiers")


def test_actor_thesaurus_does_not_accept_a_local_company():
    data = Graph().parse(PILOT / "thesauri.ttl")
    assert conforms_to(data, "thesauri-actor")
    entry = next(data.subjects(RDF.type, LDTO.Actor))
    local = BNode()
    for p, o in list(data.predicate_objects(entry)):
        data.add((local, p, o))
    assert not conforms_to(data, "thesauri-actor")
    data.remove((local, None, None))
    data.remove((entry, SKOS.inScheme, None))
    assert not conforms_to(data, "thesauri-actor")


def test_private_dossier_location(langbroek):
    dossier = next(langbroek.subjects(LDTO.betrokkene))
    location = langbroek.value(dossier, LDTO.dekkingInRuimte)
    langbroek.remove((location, None, None))
    langbroek.set((dossier, LDTO.dekkingInRuimte, URIRef("https://example.org/besloten/voorbeeld")))
    assert conforms_to(langbroek, "bouwdossiers")
    assert conforms_to(langbroek, "bouwdossiers-collectie")
    # No private location, address or geometry is supplied to public validation.
    langbroek.parse(BEPERKINGEN).parse(BETROKKENHEID)
    assert conforms_to(langbroek, "bouwdossiers-integraal")


def test_dossier_location_still_required_and_validated(langbroek):
    dossier = next(langbroek.subjects(LDTO.betrokkene))
    location = langbroek.value(dossier, LDTO.dekkingInRuimte)
    langbroek.remove((location, SCHEMA.address, None))
    assert not conforms_to(langbroek, "bouwdossiers")
    langbroek.set((dossier, LDTO.dekkingInRuimte, Literal("besloten")))
    assert not conforms_to(langbroek, "bouwdossiers")
    langbroek.remove((dossier, LDTO.dekkingInRuimte, None))
    assert not conforms_to(langbroek, "bouwdossiers")


def test_private_name_and_unrestricted_role(langbroek):
    relation, actor = next(langbroek.subject_objects(LDTO.betrokkeneActor))
    langbroek.remove((langbroek.value(actor, PNV.hasName), None, None))
    langbroek.set((actor, PNV.hasName, URIRef("https://data.razu.nl/id/persoonsnaam/voorbeeld")))
    roles = Graph().parse(BETROKKENHEID)
    maker = roles.value(predicate=SKOS.prefLabel, object=Literal("Maker", lang="nl"))
    langbroek.set((relation, LDTO.betrokkeneTypeRelatie, maker))
    assert conforms_to(langbroek, "bouwdossiers")
    langbroek.parse(ADRESSEN).parse(LOCATIES).parse(BEPERKINGEN)
    assert conforms_to(langbroek + roles, "bouwdossiers-integraal")
    roles.set((maker, SKOS.inScheme, next(langbroek.subjects(RDF.type, SKOS.ConceptScheme))))
    assert not conforms_to(langbroek + roles, "bouwdossiers-integraal")


@pytest.mark.parametrize("defect", ["piece", "actor_iri", "missing_type", "missing_name",
                                   "untyped_name", "literal_name", "invalid_inline", "wrong_role", "two_roles"])
def test_bouwdossier_participation_local(langbroek, defect):
    dossier, relation = next(langbroek.subject_objects(LDTO.betrokkene))
    actor = langbroek.value(relation, LDTO.betrokkeneActor)
    name = langbroek.value(actor, PNV.hasName)
    if defect == "piece":
        piece = next(langbroek.subjects(LDTO.isOnderdeelVan, dossier))
        langbroek.add((piece, LDTO.betrokkene, relation))
    elif defect == "actor_iri":
        uri = URIRef("https://data.razu.nl/id/actor/voorbeeld")
        for p, o in list(langbroek.predicate_objects(actor)):
            langbroek.add((uri, p, o))
        langbroek.set((relation, LDTO.betrokkeneActor, uri))
    elif defect == "missing_type":
        langbroek.remove((actor, RDF.type, LDTO.Actor))
    elif defect == "missing_name":
        langbroek.remove((actor, PNV.hasName, None))
    elif defect == "untyped_name":
        langbroek.remove((name, RDF.type, PNV.PersonName))
    elif defect == "literal_name":
        langbroek.set((actor, PNV.hasName, Literal("voorbeeld")))
    elif defect == "invalid_inline":
        langbroek.remove((name, PNV.literalName, None))
    elif defect == "wrong_role":
        langbroek.set((relation, LDTO.betrokkeneTypeRelatie, URIRef("https://data.razu.nl/id/actor/rol")))
    else:
        langbroek.add((relation, LDTO.betrokkeneTypeRelatie, URIRef("https://data.razu.nl/id/betrokkenheid/rol")))
    assert not conforms_to(langbroek, "bouwdossiers")


def test_bouwdossier_restrictions_cannot_be_inherited(bouwdata):
    piece, restriction = next(bouwdata.subject_objects(LDTO.beperkingGebruik))
    dossier = bouwdata.value(piece, LDTO.isOnderdeelVan)
    bouwdata.remove((piece, LDTO.beperkingGebruik, restriction))
    bouwdata.add((dossier, LDTO.beperkingGebruik, restriction))
    assert not conforms_to(bouwdata, "bouwdossiers")


@pytest.mark.parametrize("category", ["Auteursrecht", "Openbaarheid"])
def test_bouwdossier_requires_both_categories_per_piece(bouwdata, category):
    types = Graph().parse(BEPERKINGEN)
    group = types.value(predicate=SKOS.prefLabel, object=Literal(category, lang="nl"))
    first, second = types.objects(group, SKOS.member)
    piece = next(bouwdata.subjects(LDTO.beperkingGebruik))
    a, b = bouwdata.objects(piece, LDTO.beperkingGebruik)
    bouwdata.set((a, LDTO.beperkingGebruikType, first))
    bouwdata.set((b, LDTO.beperkingGebruikType, second))
    assert conforms_to(bouwdata, "bouwdossiers-collectie")
    data = bouwdata.parse(ADRESSEN).parse(LOCATIES) + types
    assert not conforms_to(data, "bouwdossiers-integraal")
    other = next(s for s in types.subjects(RDF.type, SKOS.Collection) if s != group)
    data.add((other, SKOS.member, first))
    assert not conforms_to(data, "bouwdossiers-integraal")


def test_bouwdossier_accepts_additional_restriction(bouwdata):
    piece = next(bouwdata.subjects(LDTO.beperkingGebruik))
    types = Graph().parse(BEPERKINGEN)
    unused = next(t for t in types.objects(None, SKOS.member)
                  if t not in bouwdata.objects(piece, LDTO.beperkingGebruik / LDTO.beperkingGebruikType))
    extra = BNode()
    bouwdata.add((piece, LDTO.beperkingGebruik, extra))
    bouwdata.add((extra, RDF.type, LDTO.BeperkingGebruikGegevens))
    bouwdata.add((extra, LDTO.beperkingGebruikType, unused))
    assert conforms_to(bouwdata.parse(ADRESSEN).parse(LOCATIES) + types, "bouwdossiers-integraal")


def test_bouwdossier_optional_series(bouwdata):
    data = bouwdata
    dossier, archive = next((s, o) for s, o in data.subject_objects(LDTO.isOnderdeelVan)
                            if not data.value(o, LDTO.isOnderdeelVan))
    series = URIRef("https://data.example.org/id/doc/serie")
    for p, o in list(data.predicate_objects(archive)):
        if p not in (LDTO.archiefvormer, LDTO.aggregatieniveau):
            data.add((series, p, o))
    data.add((series, LDTO.aggregatieniveau, URIRef(
        "https://data.razu.nl/id/aggregatieniveau/cd4b9482eadd1fea35dbf01c9a05b093")))
    data.add((series, LDTO.isOnderdeelVan, archive))
    data.add((dossier, LDTO.isOnderdeelVan, series))
    assert not conforms_to(data, "bouwdossiers")  # Two parents
    data.remove((dossier, LDTO.isOnderdeelVan, archive))
    assert conforms_to(data, "bouwdossiers-collectie")
    data.parse(ADRESSEN).parse(LOCATIES).parse(BEPERKINGEN)
    assert conforms_to(data, "bouwdossiers-integraal")
    data.set((series, LDTO.isOnderdeelVan, dossier))
    assert not conforms_to(data, "bouwdossiers-collectie")


@pytest.mark.parametrize("skip", ["dossier", "archiefstuk"])
def test_bouwdossier_required_levels(bouwdata, skip):
    file, piece = next(bouwdata.subject_objects(LDTO.isRepresentatieVan))
    dossier = bouwdata.value(piece, LDTO.isOnderdeelVan)
    if skip == "dossier":
        bouwdata.set((piece, LDTO.isOnderdeelVan, bouwdata.value(dossier, LDTO.isOnderdeelVan)))
    else:
        bouwdata.set((file, LDTO.isRepresentatieVan, dossier))
    assert conforms_to(bouwdata, "bouwdossiers")
    assert not conforms_to(bouwdata, "bouwdossiers-collectie")


def test_bouwdossier_place_cannot_replace_address(bouwdata):
    data = bouwdata
    obj = next(data.subjects(RDF.type, BAG.Verblijfsobject))
    address = data.value(obj, SCHEMA.address)
    entries = Graph().parse(ADRESSEN).parse(LOCATIES).parse(BEPERKINGEN)
    place = entries.value(address, BAG.ligtIn)
    assert (place, RDF.type, SCHEMA.Place) in entries

    # A rejects a location URI even if the target is a valid place.
    data.set((obj, SCHEMA.address, place))
    assert not conforms_to(data, "bouwdossiers")

    # A valid address URI is not proof that its target describes an address.
    data.set((obj, SCHEMA.address, address))
    assert conforms_to(data, "bouwdossiers")
    entries.remove((address, None, None))
    for predicate, value in list(entries.predicate_objects(place)):
        entries.add((address, predicate, value))
    assert not conforms_to(data + entries, "bouwdossiers-integraal")


def test_component_only_allowed_in_core():
    data = Graph().parse(EXAMPLES_DIR / "kranten" / "1_titel.meta.json", format="json-ld")
    subject = next(data.subjects(LDTO.aggregatieniveau))
    component = URIRef("https://data.razu.nl/id/aggregatieniveau/2cb05e4bb7830be982f0922fed86b4cd")
    data.set((subject, LDTO.aggregatieniveau, component))
    assert conforms_to(data, "core")
    for profile in ("kranten", "bouwdossiers", "kranten-integraal", "bouwdossiers-integraal"):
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
    data = Graph().parse(PILOT / "records.ttl").parse(PILOT / "thesauri.ttl")
    places = Graph().parse(LOCATIES)
    region = places.value(predicate=SCHEMA.name, object=Literal("Bommelerwaard", lang="nl"))
    serie = next(data.subjects(LDTO.dekkingInRuimte))
    data.set((serie, LDTO.dekkingInRuimte, region))
    assert conforms_to(data, "kranten")
    assert not conforms_to(data, "kranten-integraal")
    for triple in places.triples((region, None, None)):
        data.add(triple)
    geometry = places.value(region, GEO.hasGeometry)
    data += places.triples((geometry, None, None))
    assert conforms_to(data, "kranten-integraal")


@pytest.fixture
def records():
    return Graph().parse(PILOT / "records.ttl")


DEMO = Namespace("https://example.org/krant/")
IMAGE = DEMO["pagina-1.jp2-record"]
ALTO = DEMO["pagina-1.alto.xml-record"]


@pytest.mark.parametrize("count", [1, 3])
def test_exactly_two_restrictions_only_for_newspapers(records, count):
    issue, restriction = next(records.subject_objects(LDTO.beperkingGebruik))
    if count == 1:
        records.remove((issue, LDTO.beperkingGebruik, restriction))
    else:
        extra = DEMO.extra
        records.add((issue, LDTO.beperkingGebruik, extra))
        for pred, obj in list(records.predicate_objects(restriction)):
            records.add((extra, pred, obj))
    assert conforms_to(records, "core")
    assert not conforms_to(records, "kranten")


@pytest.mark.parametrize("defect", [
    "named_issue", "named_volume", "missing_volume_number", "wrong_volume_title",
    "missing_position", "zero_position", "two_parents", "archive_parent", "unknown_level",
])
def test_invalid_newspaper_record(records, defect):
    issue = records.value(predicate=RDF.type, object=SCHEMA.PublicationIssue)
    volume = records.value(predicate=RDF.type, object=SCHEMA.PublicationVolume)
    serie = next(records.subjects(LDTO.dekkingInRuimte))
    archive = records.value(serie, LDTO.isOnderdeelVan)
    if defect in ("named_issue", "named_volume"):
        node = issue if defect == "named_issue" else volume
        for subject, pred, obj in list(records):
            if node in (subject, obj):
                records.remove((subject, pred, obj))
                records.add((DEMO.named if subject == node else subject, pred,
                             DEMO.named if obj == node else obj))
    elif defect == "missing_volume_number":
        records.remove((volume, SCHEMA.volumeNumber, None))
    elif defect == "wrong_volume_title":
        records.set((volume, SCHEMA.isPartOf, URIRef("https://data.razu.nl/id/pub/other")))
    elif defect == "missing_position":
        records.remove((IMAGE, SCHEMA.position, None))
    elif defect == "zero_position":
        records.set((IMAGE, SCHEMA.position, Literal(0)))
    elif defect == "two_parents":
        records.add((serie, LDTO.isOnderdeelVan, DEMO.other))
    elif defect == "archive_parent":
        records.add((archive, LDTO.isOnderdeelVan, serie))
    else:
        records.set((archive, LDTO.aggregatieniveau, URIRef("https://data.razu.nl/id/aggregatieniveau/other")))
    assert not conforms_to(records, "kranten")


@pytest.mark.parametrize("defect", [
    "missing_archive", "missing_series", "wrong_level", "cycle", "orphan_file",
    "wrong_title", "no_files", "gap", "wrong_count", "missing_image", "missing_alto",
    "duplicate_alto", "plain_xml",
])
def test_only_collection_detects_broken_relationships(records, defect):
    issue = records.value(IMAGE, LDTO.isRepresentatieVan)
    serie = records.value(issue, LDTO.isOnderdeelVan)
    archive = records.value(serie, LDTO.isOnderdeelVan)
    if defect == "missing_archive":
        records.remove((archive, None, None))
    elif defect == "missing_series":
        records.remove((serie, None, None))
    elif defect == "wrong_level":
        records.set((issue, LDTO.isOnderdeelVan, archive))
    elif defect == "cycle":
        records.set((serie, LDTO.isOnderdeelVan, issue))
    elif defect == "orphan_file":
        records.set((IMAGE, LDTO.isRepresentatieVan, DEMO.missing))
    elif defect == "wrong_title":
        records.set((serie, SCHEMA.mainEntity, URIRef("https://data.razu.nl/id/pub/other")))
    elif defect == "no_files":
        for file in list(records.subjects(RDF.type, LDTO.Bestand)):
            records.remove((file, None, None))
    elif defect == "gap":
        for file in (IMAGE, ALTO):
            records.set((file, SCHEMA.position, Literal(5)))
    elif defect == "wrong_count":
        records.set((records.value(issue, SCHEMA.mainEntity), SCHEMA.numberOfPages, Literal(5)))
    elif defect == "missing_image":
        records.remove((IMAGE, None, None))
    elif defect == "missing_alto":
        records.remove((ALTO, None, None))
    elif defect == "duplicate_alto":
        for pred, obj in list(records.predicate_objects(ALTO)):
            records.add((DEMO.second, pred, obj))
    else:
        records.set((ALTO, LDTO.naam, Literal("pagina-1.xml")))
    assert conforms_to(records, "kranten")
    assert not conforms_to(records, "kranten-collectie")


def test_multiple_images_no_volume_and_external_lists(records):
    volume = records.value(predicate=RDF.type, object=SCHEMA.PublicationVolume)
    records.remove((None, SCHEMA.isPartOf, volume))
    records.remove((volume, None, None))
    for pred, obj in list(records.predicate_objects(IMAGE)):
        records.add((DEMO.extra, pred, obj))
    assert conforms_to(records, "kranten-collectie")
    assert not conforms_to(records, "kranten-integraal")
    records.parse(PILOT / "thesauri.ttl")
    assert conforms_to(records, "kranten-integraal")


@pytest.mark.parametrize("defect", [
    "wrong_scheme", "missing_publication", "missing_actor", "wrong_format",
    "same_category", "overlap", "missing_membership", "untyped_collection",
])
def test_only_integral_profile_detects_invalid_references(records, defect):
    records.parse(PILOT / "thesauri.ttl")
    first, second = list(records.subjects(RDF.type, SKOS.Collection))
    member = records.value(first, SKOS.member)
    if defect == "wrong_scheme":
        fmt = records.value(IMAGE, LDTO.bestandsformaat)
        records.set((fmt, SKOS.inScheme, records.value(member, SKOS.inScheme)))
    elif defect == "missing_publication":
        records.remove((None, RDF.type, SCHEMA.Newspaper))
    elif defect == "missing_actor":
        records.remove((None, RDF.type, LDTO.Actor))
    elif defect == "wrong_format":
        records.set((records.value(IMAGE, LDTO.bestandsformaat), SKOS.notation, Literal("pdf")))
    elif defect == "same_category":
        records.remove((first, SKOS.member, member))
        records.add((second, SKOS.member, member))
    elif defect == "overlap":
        records.add((second, SKOS.member, member))
    elif defect == "missing_membership":
        records.remove((first, SKOS.member, member))
    else:
        records.remove((first, RDF.type, SKOS.Collection))
    assert conforms_to(records, "kranten-collectie")
    assert not conforms_to(records, "kranten-integraal")