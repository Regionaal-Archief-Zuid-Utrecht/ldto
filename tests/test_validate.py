import hashlib
import json
import sys
from pathlib import Path

import pytest
from rdflib import Graph, Literal, Namespace
from rdflib.namespace import RDF, SH, SKOS

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from scripts import validate

KRANTEN = ROOT / "examples" / "kranten"
PILOT = KRANTEN / "pilot"
LDTO = Namespace("https://data.razu.nl/def/ldto/")


@pytest.fixture
def delivery(tmp_path):
    records = tmp_path / "records"
    records.mkdir()
    for source in KRANTEN.glob("[012]*.meta.json"):
        (records / source.name).write_bytes(source.read_bytes())
    files = Graph().parse(PILOT / "records.ttl")
    for subject in list(files.subjects(RDF.type, LDTO.Informatieobject)):
        files.remove((subject, None, None))
    # Only export the file records, their checksums and PREMIS descriptions.
    pages = Graph()
    for file in files.subjects(RDF.type, LDTO.Bestand):
        for triple in files.triples((file, None, None)):
            pages.add(triple)
            pages += files.triples((triple[2], None, None))
    (records / "pages").mkdir()
    pages.serialize(records / "pages" / "files.ttl", format="turtle")
    return records


def test_stages_with_separate_jsonld_and_turtle(delivery, tmp_path):
    reports = tmp_path / "run"
    lists = PILOT / "thesauri.ttl"
    assert validate.main([str(delivery), "kranten", "--stages", "--references", str(lists),
                          "--report-dir", str(reports)]) == 0
    manifest = json.loads((reports / "manifest.json").read_text())
    assert manifest["generated_by"] == "scripts/validate.py"
    assert manifest["generated_at"].endswith(" UTC")
    assert len(manifest["records"]) == 4
    assert manifest["references"][str(lists)] == hashlib.sha256(lists.read_bytes()).hexdigest()
    assert "collections/kranten/relaties.ttl" in manifest["shapes"]
    assert [c["profile"] for c in manifest["checks"]] == [
        "kranten", "kranten", "kranten", "kranten",
        "kranten-collectie", "thesauri", "kranten-integraal",
    ]
    for check in manifest["checks"]:
        assert (reports / check["report"]).read_text().startswith("# Automatisch gegenereerd")
        report = Graph().parse(reports / check["report"])
        assert (None, SH.conforms, Literal(True)) in report


def test_bag_data_is_not_a_newspaper_requirement(tmp_path):
    bag = Namespace("http://bag.basisregistraties.overheid.nl/def/bag#")
    data = Graph().parse(PILOT / "thesauri.ttl")
    place = data.value(predicate=RDF.type, object=bag.Woonplaats)
    assert place is not None
    data.remove((place, bag.identificatie, None))
    thesauri = tmp_path / "thesauri.ttl"
    data.serialize(thesauri, format="turtle")
    assert validate.main([str(thesauri), "thesauri-locatie"]) == 1
    assert validate.main([str(thesauri), "bouwdossiers-integraal"]) == 1
    args = [str(PILOT / "records.ttl"), "kranten", "--stages", "--thesauri", str(thesauri)]
    assert validate.main(args) == 0
    data.remove((place, SKOS.inScheme, None))
    data.serialize(thesauri, format="turtle")
    assert validate.main(args) == 1


def test_private_name_and_dossier_location_are_not_requested(monkeypatch):
    graph = Graph().parse(ROOT / "examples/bouwdossiers/record_898_langbroek_example.ttl")
    pnv = Namespace("https://w3id.org/pnv#")
    private = Namespace("https://data.razu.nl/id/persoonsnaam/").voorbeeld
    graph.set((next(graph.subjects(pnv.hasName)), pnv.hasName, private))
    dossier = next(graph.subjects(LDTO.betrokkene))
    public_places = {str(obj) for subject, obj in graph.subject_objects(LDTO.dekkingInRuimte)
                     if subject != dossier}
    location = Namespace("https://example.org/besloten/").voorbeeld
    graph.set((dossier, LDTO.dekkingInRuimte, location))
    checked = []

    def record_request(uri):
        checked.append(uri)
        return True, ""

    monkeypatch.setattr(validate, "check_resolvability", record_request)
    shapes = validate.load_shapes_with_imports("bouwdossiers")
    assert validate.validate_graph(graph, "test", "bouwdossiers", shapes, check_resolvable=True) == 0
    assert public_places and public_places.issubset(checked)
    assert str(private) not in checked and str(location) not in checked


def test_reused_blank_node_labels_do_not_mix_records(tmp_path):
    # Each document describes its own volume. Merging _:b0 would give it two numbers.
    for i in (1, 2):
        (tmp_path / f"{i}.jsonld").write_text(json.dumps({
            "@id": "_:b0", "@type": "http://schema.org/PublicationVolume",
            "http://schema.org/volumeNumber": str(i),
            "http://schema.org/isPartOf": {"@id": "https://data.razu.nl/id/pub/test"},
        }))
    assert validate.main([str(tmp_path), "kranten", "--merge"]) == 0


def test_file_mode_and_collection_failure(capsys):
    title = KRANTEN / "1_titel.meta.json"
    assert validate.main([str(title), "kranten"]) == 0
    args = [str(title), "kranten", "--stages", "--references", str(PILOT / "thesauri.ttl")]
    assert validate.main(args) == 1
    output = capsys.readouterr().out
    assert "B: collection" in output and "C: collection" not in output


def test_invalid_local_record_stops_before_merge(capsys):
    invalid = ROOT / "tests" / "kranten" / "invalid" / "missing_width.meta.json"
    assert validate.main([str(invalid), "kranten", "--stages"]) == 1
    output = capsys.readouterr().out
    assert invalid.name in output and "B: collection" not in output


def test_integral_uses_only_managed_membership(tmp_path):
    lists = Graph().parse(PILOT / "thesauri.ttl")
    entry = next(lists.triples((None, SKOS.member, None)))
    lists.remove(entry)
    lists.serialize(tmp_path / "lists.ttl", format="turtle")
    args = [str(tmp_path / "records.ttl"), "kranten-integraal",
            "--references", str(tmp_path / "lists.ttl")]
    records = Graph().parse(PILOT / "records.ttl")
    records.serialize(args[0], format="turtle")
    assert validate.main(args) == 1
    records.add(entry)
    records.serialize(args[0], format="turtle")
    assert validate.main(args) == 2


def test_reference_files_are_combined_before_validation():
    examples = ROOT / "examples"
    assert validate.main([
        str(examples / "bouwdossiers"), "bouwdossiers", "--stages",
        "--references", str(examples / "thesauri" / "adressen.ttl"),
        "--references", str(examples / "thesauri" / "locaties.ttl"),
        "--thesauri", str(examples / "thesauri" / "beperkinggebruiktype.ttl"),
        "--thesauri", str(examples / "thesauri" / "betrokkenheid.ttl"),
    ]) == 0


def test_reference_version_pin(tmp_path):
    lists = tmp_path / "lists.ttl"
    lists.write_bytes((PILOT / "thesauri.ttl").read_bytes())
    args = [str(PILOT / "records.ttl"), "kranten-integraal", "--references", str(lists)]
    reports = tmp_path / "reports"
    assert validate.main([*args, "--report-dir", str(reports)]) == 0
    pinned = [*args, "--reference-manifest", str(reports / "manifest.json")]
    assert validate.main(pinned) == 0
    lists.write_bytes(lists.read_bytes() + b"\n# different version\n")
    assert validate.main(pinned) == 2


def test_empty_broken_and_overlapping_input(tmp_path, capsys):
    assert validate.main([str(tmp_path), "kranten-collectie", "--merge"]) == 2
    broken = tmp_path / "broken.ttl"
    broken.write_text("not Turtle")
    assert validate.main([str(tmp_path), "kranten", "--stages"]) == 2
    assert broken.name in capsys.readouterr().err
    assert validate.main([str(PILOT), "kranten-integraal",
                          "--references", str(PILOT / "thesauri.ttl")]) == 2


def test_missing_import_is_not_silently_skipped(monkeypatch):
    monkeypatch.delitem(validate.IMPORT_MAP, "https://data.razu.nl/def/ldto-shacl/newspapers-model")
    assert validate.main([str(PILOT / "records.ttl"), "kranten"]) == 2
