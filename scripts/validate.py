#!/usr/bin/env python3

import argparse
import hashlib
import json
import re
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path

import pyshacl
import rdflib
from rdflib import BNode, Graph, OWL, URIRef
from rdflib.namespace import RDF, RDFS, SH, SKOS
from rdflib.util import guess_format

ALLOWED_EXTENSIONS = {".ttl", ".meta.json", ".jsonld"}
INFERENCE = "rdfs"

SHACL_DIR = Path(__file__).parent.parent / "shacl"


def timestamp():
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

IMPORT_MAP = {
    # Map ontology IRIs used in owl:imports to local SHACL files
    # (paths relative to SHACL_DIR, which may contain subdirectories)
    "https://data.razu.nl/def/ldto-shacl/core": "ldto-core.ttl",
    "https://data.razu.nl/def/ldto-shacl/geometrie": "common/ldto-geometrie.ttl",
    "https://data.razu.nl/def/ldto-shacl/voorkeurslabel": "common/ldto-voorkeurslabel.ttl",
    "https://data.razu.nl/def/ldto-shacl/gebruiksbeperkingen": "common/ldto-gebruiksbeperkingen.ttl",
    "https://data.razu.nl/def/ldto-shacl/bouwdossiers-koppelingen": "collections/bouwdossiers/koppelingen.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-locatie-basis": "thesauri/ldto-thesauri-locatie-basis.ttl",
    "https://data.razu.nl/def/ldto-shacl/plus": "ldto-core.ttl",  # plus is opgeheven; verwees naar core
    "https://data.razu.nl/def/ldto-shacl/newspapers": "ldto-kranten.ttl",
    "https://data.razu.nl/def/ldto-shacl/newspapers-collectie": "ldto-kranten-collectie.ttl",
    "https://data.razu.nl/def/ldto-shacl/newspapers-model": "collections/kranten/model.ttl",
    "https://data.razu.nl/def/ldto-shacl/newspapers-relaties": "collections/kranten/relaties.ttl",
    "https://data.razu.nl/def/ldto-shacl/newspapers-referenties": "collections/kranten/koppelingen.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-plaats": "thesauri/ldto-thesauri-plaats.ttl",
    "https://data.razu.nl/def/ldto-shacl/bouwdossiers": "ldto-bouwdossiers.ttl",
    "https://data.razu.nl/def/ldto-shacl/bouwdossiers-collectie": "ldto-bouwdossiers-collectie.ttl",
    "https://data.razu.nl/def/ldto-shacl/bouwdossiers-relaties": "collections/bouwdossiers/relaties.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri": "thesauri/ldto-thesauri.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-begrippen": "thesauri/ldto-thesauri-begrippen.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-betrokkenheid": "thesauri/ldto-thesauri-betrokkenheid.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-pub": "thesauri/ldto-thesauri-pub.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-adres": "thesauri/ldto-thesauri-adres.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-locatie": "thesauri/ldto-thesauri-locatie.ttl",
    "https://data.razu.nl/def/ldto-shacl/thesauri-actor": "thesauri/ldto-thesauri-actor.ttl",
}


def profile_name(name: str) -> str:
    """Keep existing CLI commands working after the Dutch filename migration."""
    if name in ("newspapers", "newspapers-collectie", "newspapers-integraal"):
        return name.replace("newspapers", "kranten", 1)
    return name


def find_shapes_file(shapes_type: str) -> Path:
    """Locate the shapes file for a variant, searching shacl/ recursively."""
    matches = sorted(SHACL_DIR.rglob(f"ldto-{profile_name(shapes_type)}.ttl"))
    if not matches:
        raise ValueError(
            f"SHACL shapes file not found for variant '{shapes_type}': "
            f"{SHACL_DIR}/ldto-{shapes_type}.ttl"
        )
    return matches[0]




@lru_cache(maxsize=2048)
def check_resolvability(uri: str) -> tuple:
    """Check if a URI is resolvable via HTTP.
    Returns (bool, str) where str is the reason/status.
    """
    if not uri.startswith("http"):
        return True, "Skipped (non-HTTP)"

    headers = {
        'User-Agent': 'LDTO-Validator/1.0',
        'Accept': 'text/turtle,application/ld+json,application/rdf+xml,text/html;q=0.9,*/*;q=0.8'
    }

    max_retries = 3
    last_error = "Unknown error"

    for attempt in range(max_retries):
        try:
            # Try HEAD first
            req = urllib.request.Request(uri, method='HEAD', headers=headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                if 200 <= response.status < 400:
                    return True, "OK"
        except Exception:
            # If HEAD fails, proceed to GET
            pass

        try:
            req = urllib.request.Request(uri, method='GET', headers=headers)
            with urllib.request.urlopen(req, timeout=10) as response:
                if 200 <= response.status < 400:
                    return True, "OK"
                else:
                    return False, f"HTTP {response.status}"
        except urllib.error.HTTPError as e:
            last_error = f"HTTP {e.code} {e.reason}"
            # Don't retry client errors (4xx) except maybe 429 (Too Many Requests)
            if 400 <= e.code < 500 and e.code != 429:
                return False, last_error
        except urllib.error.URLError as e:
            last_error = f"Network Error: {e.reason}"
        except Exception as e:
            last_error = f"Error: {str(e)}"
        
        # Wait before retrying
        if attempt < max_retries - 1:
            time.sleep(1)

    return False, last_error


def get_external_uris(graph: Graph) -> set:
    """Identify external URIs. An external URI is a URI that occurs as an object
    in the graph but never as a subject.
    """
    subjects = set(graph.subjects())
    external_uris = set()
    for obj in graph.objects():
        if isinstance(obj, URIRef) and obj not in subjects:
            external_uris.add(str(obj))
    return external_uris


def load_shapes_with_imports(shapes_type: str, versions=None, *, origins=None, sources=None,
                             thesauri_only=False) -> Graph:
    """Load the base SHACL file for the given type and resolve known owl:imports
    to local TTL files in the shacl directory.
    """
    shapes_graph = Graph()
    profile = find_shapes_file(shapes_type)
    to_process = [profile]
    seen = set()
    while to_process:
        path = to_process.pop()
        if path in seen:
            continue
        seen.add(path)
        source = path.read_bytes()
        if versions is not None:
            versions[str(path.relative_to(SHACL_DIR))] = hashlib.sha256(source).hexdigest()
        module = Graph().parse(data=source, format="turtle", publicID=path.as_uri())
        if sources is not None:
            for triple in module:
                sources[triple] = path
        if origins is not None:
            for shape in module.subjects(RDF.type, SH.NodeShape):
                if isinstance(shape, URIRef):
                    origins[shape] = path
        if not thesauri_only or path != profile:
            shapes_graph += module
        for prefix, namespace in module.namespaces():
            shapes_graph.bind(prefix, namespace)
        for iri in module.objects(None, OWL.imports):
            if str(iri) not in IMPORT_MAP:
                raise ValueError(f"No local mapping for owl:imports <{iri}> in {path}")
            imported = SHACL_DIR / IMPORT_MAP[str(iri)]
            # Start only at this profile's thesauri, then follow their full dependencies.
            if not thesauri_only or path != profile or imported.parent == SHACL_DIR / "thesauri":
                to_process.append(imported)

    if not shapes_graph:
        raise ValueError(f"No shapes loaded for {shapes_type}")
    targets = {target for predicate in (SH.node, SH.property, SH.qualifiedValueShape, SH["not"])
               for target in shapes_graph.objects(None, predicate)}
    for predicate in (SH["and"], SH["or"], SH.xone):
        for head in shapes_graph.objects(None, predicate):
            targets.update(shapes_graph.items(head))
    for target in targets:
        if isinstance(target, URIRef) and (target, None, None) not in shapes_graph:
            raise ValueError(f"Undefined shape <{target}> in {shapes_type}")
    return shapes_graph

def _iter_leaf_results(results_graph: Graph):
    """Yield (focus, path, value, message, component, severity) for every
    leaf sh:ValidationResult, descending through sh:detail."""
    detailed = set(results_graph.objects(None, SH.detail))

    def leaf_results(node):
        children = list(results_graph.objects(node, SH.detail))
        if not children:
            yield node
        for child in children:
            yield from leaf_results(child)

    for r in results_graph.subjects(RDF.type, SH.ValidationResult):
        if r in detailed:
            continue
        for leaf in leaf_results(r):
            yield (
                results_graph.value(leaf, SH.focusNode),
                results_graph.value(leaf, SH.resultPath),
                results_graph.value(leaf, SH.value),
                results_graph.value(leaf, SH.resultMessage),
                results_graph.value(leaf, SH.sourceConstraintComponent),
                results_graph.value(leaf, SH.resultSeverity),
            )


def _local(uri) -> str:
    return str(uri).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def _describe_focus(focus, data_graph, nm) -> str:
    """Label for a focus node; for blank nodes add a type hint and an
    identifying literal (e.g. rdfs:label, bag:identificatie) so the node can
    be located in the source file."""
    label = focus.n3(nm)
    if data_graph is not None and isinstance(focus, BNode):
        types = [
            t for t in data_graph.objects(focus, RDF.type)
            if t not in (RDFS.Resource, OWL.Thing)
        ]
        if types:
            label += f" (a {sorted(types, key=str)[0].n3(nm)})"
        ident = None
        for pred in (
            RDFS.label,
            URIRef("http://bag.basisregistraties.overheid.nl/def/bag#identificatie"),
            URIRef("https://data.razu.nl/def/ldto/naam"),
            URIRef("http://bag.basisregistraties.overheid.nl/def/bag#naam"),
        ):
            ident = data_graph.value(focus, pred)
            if ident is not None:
                break
        if ident is not None:
            label += f' "{ident}"'
        else:
            preds = sorted(set(data_graph.predicates(None, focus)), key=str)
            if preds:
                label += f" via {preds[0].n3(nm)}"
    return label


def _clean_message(msg, focus) -> str:
    text = str(msg)
    # "Node <huge node dump> must conform ..." -> "must conform ..."
    text = re.sub(r"^Node\b.*?\bmust\b", "must", text, flags=re.S)
    # "... shapes in [ <shape turtle> ] ..." -> list the constrained
    # classes/properties instead of dumping the shapes
    m = re.search(r"must conform to (all|one or more) shapes in (.*)", text, flags=re.S)
    if m:
        quantifier = "all of" if m.group(1) == "all" else "one or more of"
        refs = re.findall(r"sh:(?:class|path)\s+([^\s\],;]+)", m.group(2))
        if refs:
            text = f"must conform to {quantifier}: {', '.join(dict.fromkeys(refs))}"
    # "... on <node>->path" / "... on [ <bnode dump> ]->path" -> drop it
    text = re.sub(
        r"\s+on\s+(<[^>]+>|_:\S+|\[.*\])(->\S*)?$", "", text, flags=re.S
    )
    if focus is not None:
        text = text.replace(str(focus), "this")
    if len(text) > 300:
        text = text[:300].rsplit(" ", 1)[0] + " ..."
    return text


def compact_report(results_graph: Graph, data_graph: Graph = None, include_warnings: bool = True) -> str:
    """Build a compact report from a SHACL results graph: one line per
    leaf violation, grouped by focus node."""
    grouped = {}
    for focus, path, value, msg, comp, sev in _iter_leaf_results(results_graph):
        grouped.setdefault(focus, set()).add((path, value, msg, comp, sev))

    if not grouped:
        return ""

    nm = results_graph.namespace_manager

    def q(term):
        return term.n3(nm) if term is not None else "-"

    lines = []
    n_viol = 0
    n_warn_shown = 0
    n_warn_hidden = 0
    for focus in sorted(grouped, key=lambda f: str(f)):
        items = sorted(
            grouped[focus], key=lambda i: (str(i[0]), str(i[3]), str(i[2]))
        )
        shown = []
        for item in items:
            sev = item[4]
            if sev in (None, SH.Violation):
                n_viol += 1
                shown.append(item)
            elif include_warnings:
                n_warn_shown += 1
                shown.append(item)
            else:
                n_warn_hidden += 1
        if not shown:
            continue
        lines.append(_describe_focus(focus, data_graph, nm))
        for path, value, msg, comp, sev in shown:
            text = _clean_message(msg, focus) if msg else "does not conform"
            location = f"{q(path)}: " if path is not None else ""
            val = f" (value: {q(value)})" if value is not None and value != focus else ""
            sev_tag = "" if sev in (None, SH.Violation) else f" [{_local(sev)}]"
            comp_tag = f" [{_local(comp)}]" if comp is not None else ""
            lines.append(f"  - {location}{text}{comp_tag}{val}{sev_tag}")
        lines.append("")

    if not lines:
        return f"({n_warn_hidden} warning(s) suppressed)" if n_warn_hidden else ""

    parts = [f"{n_viol} violation(s)"] if n_viol else []
    if n_warn_shown:
        parts.append(f"{n_warn_shown} warning(s)")
    if n_warn_hidden:
        parts.append(f"{n_warn_hidden} warning(s) suppressed")
    lines.append(", ".join(parts) + " total")
    return "\n".join(lines)


def summary_report(results_graph: Graph, data_graph: Graph = None, include_warnings: bool = True) -> str:
    """Group leaf results by (path, constraint component, severity, message)
    and show the count plus one example focus node per group."""
    nm = results_graph.namespace_manager

    def q(term):
        return term.n3(nm) if term is not None else "-"

    groups = {}
    n_warn_hidden = 0
    for focus, path, value, msg, comp, sev in _iter_leaf_results(results_graph):
        if sev not in (None, SH.Violation) and not include_warnings:
            n_warn_hidden += 1
            continue
        text = _clean_message(msg, focus) if msg else "does not conform"
        key = (path, comp, sev, text)
        groups.setdefault(key, set()).add((focus, value))

    if not groups:
        return f"({n_warn_hidden} warning(s) suppressed)" if n_warn_hidden else ""

    # Violations first, then warnings; within each severity by count (desc).
    ordered = sorted(
        groups.items(),
        key=lambda kv: (kv[0][2] not in (None, SH.Violation), -len(kv[1]), kv[0][3]),
    )

    lines = []
    for (path, comp, sev, text), occurrences in ordered:
        location = f"{q(path)}: " if path is not None else ""
        comp_tag = f" [{_local(comp)}]" if comp is not None else ""
        sev_tag = "" if sev in (None, SH.Violation) else f" [{_local(sev)}]"
        lines.append(f"{len(occurrences)}×  {location}{text}{comp_tag}{sev_tag}")
        focus, value = sorted(occurrences, key=lambda o: str(o[0]))[0]
        val = f" (value: {q(value)})" if value is not None and value != focus else ""
        lines.append(f"     e.g. {_describe_focus(focus, data_graph, nm)}{val}")
        lines.append("")

    n_viol = sum(len(o) for (p, c, s, t), o in groups.items() if s in (None, SH.Violation))
    n_warn = sum(len(o) for (p, c, s, t), o in groups.items() if s not in (None, SH.Violation))
    parts = [f"{n_viol} violation(s)"] if n_viol else []
    if n_warn:
        parts.append(f"{n_warn} warning(s)")
    if n_warn_hidden:
        parts.append(f"{n_warn_hidden} warning(s) suppressed")
    lines.append(", ".join(parts) + f" in {len(groups)} group(s)")
    return "\n".join(lines)


def read_graph(path, rdf_format=None, versions=None):
    """Parse one document, retaining its own base IRI and blank-node scope."""
    try:
        source = path.read_bytes()
        if versions is not None:
            versions[str(path)] = hashlib.sha256(source).hexdigest()
        if not rdf_format:
            rdf_format = "json-ld" if path.name.endswith((".meta.json", ".jsonld")) else guess_format(path.name)
        graph = Graph().parse(data=source, publicID=path.absolute().as_uri(), format=rdf_format)
        if not graph:
            raise ValueError("Empty RDF graph")
        return graph
    except Exception as exc:
        raise ValueError(f"Cannot read {path}: {exc}") from exc


def merge_document(target, document):
    # JSON-LD may preserve explicit labels like _:b0 across independent parses.
    labels = {node: BNode() for node in document.all_nodes() if isinstance(node, BNode)}
    for s, p, o in document:
        target.add((labels.get(s, s), p, labels.get(o, o)))


def validate_rdf(input_file, shapes_type='core', check_resolvable=False, ignore_patterns=None, rdf_format=None, verbose=False, include_warnings=True, summary=False):
    try:
        graph = read_graph(Path(input_file), rdf_format)
        shapes = load_shapes_with_imports(shapes_type)
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 2
    return validate_graph(graph, input_file, shapes_type, shapes, check_resolvable,
                          ignore_patterns, verbose, include_warnings, summary)


def validate_graph(data_graph, input_file, shapes_type, shapes_graph, check_resolvable=False,
                   ignore_patterns=None, verbose=False, include_warnings=True, summary=False,
                   report_path=None):
    try:
        validation_result = pyshacl.validate(
            data_graph,
            shacl_graph=shapes_graph,
            inference=INFERENCE,
            advanced=True,
            allow_warnings=True,
            abort_on_first=False,
            meta_shacl=False,
            debug=False
        )
        
        conforms, results_graph, results_text = validation_result

        if not isinstance(results_graph, Graph):
            raise ValueError(results_text)
        if report_path:
            with report_path.open("w", encoding="utf-8") as report_file:
                report_file.write(f"# Automatisch gegenereerd door scripts/validate.py op {timestamp()}\n")
                report_file.write(results_graph.serialize(format="turtle"))

        resolvable_ok = True
        if check_resolvable:
            external_uris = get_external_uris(data_graph)
            if shapes_type.startswith("bouwdossiers"):
                # Only dossier-level coverage can point to a private location.
                external_uris.difference_update(
                    str(name) for name in data_graph.objects(None, URIRef("https://w3id.org/pnv#hasName"))
                )
                ldto = rdflib.Namespace("https://data.razu.nl/def/ldto/")
                level = URIRef("https://data.razu.nl/id/aggregatieniveau/f1a7b0e450eb0d62469cf223e5727b04")
                external_uris.difference_update(
                    str(location)
                    for dossier in data_graph.subjects(ldto.aggregatieniveau, level)
                    for location in data_graph.objects(dossier, ldto.dekkingInRuimte)
                )
            failed_uris = []
            for uri in sorted(external_uris):
                if ignore_patterns and any(pattern in uri for pattern in ignore_patterns):
                    continue

                is_ok, reason = check_resolvability(uri)
                if not is_ok:
                    failed_uris.append((uri, reason))
            
            if failed_uris:
                print("The following external URIs could not be resolved:")
                for uri, reason in sorted(failed_uris):
                    print(f"  - {uri} ({reason})")
                resolvable_ok = False

        if verbose:
            report = results_text
        elif summary:
            report = summary_report(results_graph, data_graph, include_warnings)
        else:
            report = compact_report(results_graph, data_graph, include_warnings)

        if conforms and resolvable_ok:
            print(f"Validation successful: {input_file} conforms to ldto-{shapes_type}.ttl.")
            if report:
                print(report)
            return 0
        else:
            if not conforms:
                print(f"Validation failed for {input_file}:")
                print(report)
            if not resolvable_ok:
                print(f"Validation failed for {input_file}: Unresolvable external URIs found.")
            return 1

    except Exception as e:
        print(f"Error during validation: {str(e)}")
        return 2

def input_files(path):
    if not path.exists():
        raise ValueError(f"Path {path} does not exist")
    if not path.is_dir():
        return [path]
    files = sorted(p for p in path.rglob("*")
                   if p.is_file() and p.name.endswith(tuple(ALLOWED_EXTENSIONS)))
    if not files:
        raise ValueError(f"No RDF files in {path}")
    return files


def check_sources(records, references):
    """A record must not supply missing list membership or enrich a managed entry."""
    for predicate in (SKOS.inScheme, SKOS.member):
        if (None, predicate, None) in records:
            raise ValueError(f"Lever {predicate} aan via --thesauri, niet in de RDF-bestanden van de collectie.")
    for subject in set(references.subjects()):
        if isinstance(subject, URIRef) and (subject, None, None) in records:
            if any(triple not in references for triple in records.triples((subject, None, None))):
                raise ValueError(f"De collectie voegt gegevens toe aan het beheerde begrip <{subject}>.")


def run_validation(args, manifest):
    files = input_files(args.input_path)
    refs = sorted({p for root in args.references for p in input_files(root)})
    if {p.resolve() for p in files} & {p.resolve() for p in refs}:
        raise ValueError("Lever de RDF-bestanden van de collectie en de thesauri afzonderlijk aan.")

    profile = args.shapes_variant
    shapes = {}

    def check(graph, label, variant):
        if variant not in shapes:
            shapes[variant] = load_shapes_with_imports(variant, manifest["shapes"])
        checks = manifest["checks"]
        report = f"{len(checks) + 1:05d}-{variant}.ttl"
        code = validate_graph(
            graph, label, variant, shapes[variant], args.check_resolvable,
            args.ignore_pattern, args.verbose, not args.no_warnings, args.summary,
            args.report_dir / report if args.report_dir else None,
        )
        checks.append({"input": str(label), "profile": variant, "report": report, "status": code})
        return code

    merge = args.merge or args.stages or bool(refs)
    records = Graph()
    status = 0
    for path in files:
        try:
            graph = read_graph(path, args.format, manifest["records"])
        except ValueError as exc:
            manifest.setdefault("input_errors", []).append(str(exc))
            print(f"Error: {exc}", file=sys.stderr)
            status = 2
            continue
        if args.stages or not merge:
            status = max(status, check(graph, path, profile))
        if merge and not status:
            merge_document(records, graph)
    if status or not merge:
        return status

    if args.stages:
        status = check(records, "B: collection", f"{profile}-collectie")
        if status or not refs:
            return status
        profile = f"{profile}-integraal"

    if refs:
        references = Graph()
        for path in refs:
            merge_document(references, read_graph(path, versions=manifest["references"]))
        if args.reference_manifest:
            expected = json.loads(args.reference_manifest.read_text())["references"]
            if sorted(expected.values()) != sorted(manifest["references"].values()):
                raise ValueError("Reference files differ from the SHA-256 versions in the supplied manifest")
        check_sources(records, references)
        shapes["thesauri"] = load_shapes_with_imports(profile, manifest["shapes"], thesauri_only=True)
        status = check(references, f"Thesauri ({profile})", "thesauri")
        if status:
            return status
        records += references
    return check(records, "C: collection + references" if refs else "Samengevoegde RDF-bestanden", profile)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate RDF files against SHACL shapes.")
    parser.add_argument("input_path", type=Path, help="RDF file or directory to validate")
    parser.add_argument("shapes_variant", type=profile_name, nargs="?", default="core", help="Shapes variant (default: core)")
    parser.add_argument("--check-resolvable", action="store_true", help="Check if external URIs are resolvable")
    parser.add_argument("--ignore-pattern", action="append", help="Substring patterns to ignore when checking resolvability (can be used multiple times)")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--merge", action="store_true", help="Valideer de RDF-bestanden samen als één graaf")
    mode.add_argument("--stages", action="store_true", help="Valideer elk RDF-bestand afzonderlijk, daarna de collectie in samenhang en met --thesauri ook integraal")
    parser.add_argument("--thesauri", "--references", dest="references", type=Path, action="append",
                        default=[], help="Managed thesaurus file or directory, implies merging (repeatable)")
    parser.add_argument("--reference-manifest", type=Path, help="Require the same reference contents as a previous manifest.json")
    parser.add_argument("--report-dir", type=Path, help="New directory for RDF reports and a JSON manifest with SHA-256 versions")
    parser.add_argument("--format", choices=["turtle", "json-ld"], default=None, help="Kies het RDF-formaat voor de collectie, niet voor de thesauri")
    parser.add_argument("--verbose", action="store_true", help="Print the full pySHACL report instead of a compact summary")
    parser.add_argument("--summary", action="store_true", help="Group identical results: show a count plus one example per group")
    parser.add_argument("--no-warnings", action="store_true", help="Hide sh:Warning results (only show violations)")
    
    args = parser.parse_args(argv)
    manifest = {
        "pyshacl": pyshacl.__version__, "rdflib": rdflib.__version__, "inference": INFERENCE,
        "validator_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "profile": args.shapes_variant, "stages": args.stages, "format": args.format,
        "merge": args.merge or args.stages or bool(args.references),
        "check_resolvable": args.check_resolvable, "ignore_patterns": args.ignore_pattern,
        "records": {}, "references": {}, "shapes": {}, "checks": [],
    }
    created = False
    try:
        if args.reference_manifest and not args.references:
            raise ValueError("--reference-manifest requires --references")
        if args.stages:
            find_shapes_file(f"{args.shapes_variant}-collectie")
            if args.references:
                find_shapes_file(f"{args.shapes_variant}-integraal")
        elif args.references and not args.shapes_variant.endswith("-integraal"):
            raise ValueError("--references requires an integral profile or --stages")
        if args.report_dir:
            for source in [args.input_path, *args.references]:
                if source.resolve() in args.report_dir.resolve().parents:
                    raise ValueError("Keep --report-dir outside the input directories")
            args.report_dir.mkdir(parents=True)
            created = True
        status = run_validation(args, manifest)
    except Exception as exc:
        manifest["error"] = str(exc)
        print(f"Error: {exc}", file=sys.stderr)
        status = 2
    if created:
        manifest["generated_by"] = "scripts/validate.py"
        manifest["generated_at"] = timestamp()
        manifest["status"] = status
        try:
            (args.report_dir / "manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
        except OSError as exc:
            print(f"Cannot write manifest: {exc}", file=sys.stderr)
            return 2
    return status

if __name__ == "__main__":
    sys.exit(main())