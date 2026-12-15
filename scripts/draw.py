#!/usr/bin/env python3
"""Generate UML diagrams from the LDTO SHACL shapes, fully locally.

The shapes graph is merged locally first: owl:imports in the profile files
are resolved to the local files (same mapping as validate.py), so each
variant is rendered as a single self-contained shapes file.

The script converts the merged SHACL graph to a PlantUML class diagram and,
unless the PlantUML source itself is the requested output, renders it locally.
Rendering backends are tried in this order:

    1. Docker: the plantuml/plantuml image (override with PLANTUML_DOCKER_IMAGE),
    2. a local PlantUML: PLANTUML_JAR env var, `plantuml` on PATH, or
       tools/plantuml.jar in this repository.

PlantUML sources are written to 'uml/'; rendered images go to 'docs/',
which can be published via GitHub Pages.

Usage:
    python scripts/draw.py                 # all variants, puml into ./uml, svg into ./docs
    python scripts/draw.py core            # one variant
    python scripts/draw.py core -f png
    python scripts/draw.py -f puml         # only write PlantUML source (no renderer needed)
"""

import argparse
from collections import Counter
import os
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from rdflib import OWL, RDF, SH, URIRef, BNode  # noqa: E402

from scripts.validate import SHACL_DIR, find_shapes_file, load_shapes_with_imports  # noqa: E402

VARIANTS = [
    "core", "newspapers", "bouwdossiers",
    "thesauri", "newspapers-integraal", "bouwdossiers-integraal",
    "thesauri-begrippen", "thesauri-pub", "thesauri-adres",
    "thesauri-locatie", "thesauri-actor",
]

PUML_HEADER = """@startuml
set namespaceSeparator none
skinparam classFontSize 14
skinparam ArrowColor #Maroon
"""

PUML_FOOTER = """hide circle
hide empty members
@enduml
"""

FORMAT_EXT = {"SVG": "svg", "PNG": "png"}


def merged_shapes_graph(shapes_type: str):
    """Load a shapes variant with its local owl:imports resolved."""
    graph = load_shapes_with_imports(shapes_type)
    # rdflib binds schema: to https://schema.org/; our files use http://.
    graph.bind("schema", "http://schema.org/", replace=True)
    return graph


def prefixed(graph: "Graph", term) -> str:
    """Prefixed (or local) name of a term, for display."""
    try:
        return term.n3(graph.namespace_manager)
    except Exception:
        return localname(term)


def localname(term) -> str:
    return str(term).rsplit("#", 1)[-1].rsplit("/", 1)[-1]


def path_label(graph: "Graph", path) -> str:
    """Label for a sh:path (handles plain IRIs and list paths)."""
    if isinstance(path, URIRef):
        return prefixed(graph, path)
    # sequence paths: render the steps
    return "/".join(prefixed(graph, m) for m in graph.items(path)) or str(path)


def member_terms(graph: "Graph", node, pred):
    """All terms reachable via pred, descending into sh:or and sh:and lists."""
    seen = []
    for t in graph.objects(node, pred):
        seen.append(t)
    for logical in (SH["or"], SH["and"]):
        for members in graph.objects(node, logical):
            for member in graph.items(members):
                seen.extend(member_terms(graph, member, pred))
    return seen


def class_to_box(graph: "Graph", cls, shape_boxes: dict):
    """Map an sh:class target to a diagram box: preferring the NodeShape that
    has it as sh:targetClass, else the class itself."""
    for shp, box in shape_boxes.items():
        if (shp, SH.targetClass, cls) in graph:
            return box
    return prefixed(graph, cls)


def collect_model(graph: "Graph"):
    """Walk the shapes graph and return (boxes, attributes, links, conditions).

    - boxes:     shape -> display name (a box per named sh:NodeShape)
    - attributes: shape -> list of "name : type [card]" strings
    - links:     list of (src_name, dst_name, label, style) tuples
    - conditions: box name -> condition text, for 'pseudo classes': shapes
                 whose focus nodes are selected by a sh:target (e.g. all
                 Informatieobjects with a given aggregatieniveau)
    """
    shapes = set(graph.subjects(RDF.type, SH.NodeShape)) | set(
        graph.subjects(RDF.type, SH["NodeShape"])
    )
    shapes = {s for s in shapes if isinstance(s, URIRef)}

    # A conditional shape (sh:target, no sh:targetClass) that is the only one
    # describing its sh:class stands for that class in the diagram; otherwise
    # it becomes a pseudo class of its own, specializing the class.
    conditional = {
        s for s in shapes
        if (s, SH.target, None) in graph and graph.value(s, SH.targetClass) is None
    }
    # A conditional shape that forbids the class it specializes can never be
    # populated (e.g. "no dossiers in a newspaper collection"): omit its box.
    forbidden = {
        s for s in conditional
        if {
            cls
            for neg in graph.objects(s, SH["not"])
            for cls in member_terms(graph, neg, SH["class"])
        } & set(member_terms(graph, s, SH["class"]))
    }
    conditional -= forbidden
    target_classes = set(graph.objects(None, SH.targetClass))
    own_class = {}
    for s in conditional:
        classes = list(graph.objects(s, SH["class"]))
        if len(classes) == 1 and classes[0] not in target_classes:
            own_class[s] = classes[0]
    claims = Counter(own_class.values())

    boxes = {}
    for s in shapes:
        if s in forbidden:
            continue
        tc = graph.value(s, SH.targetClass)
        name = graph.value(s, SH.name)
        if tc is None and claims.get(own_class.get(s)) == 1:
            tc = own_class[s]
        if tc is not None:
            boxes[s] = prefixed(graph, tc)
        elif name is not None:
            boxes[s] = str(name)
        else:
            boxes[s] = prefixed(graph, s)

    # Meerdere conditionele shapes kunnen dezelfde box claimen (bijv. een
    # profiel dat een core-pseudoklasse met een extra conditie verscherpt):
    # hun conditie-teksten worden dan samengevoegd.
    conditions = {}
    for s in conditional:
        parts = conditions.setdefault(boxes[s], set())
        d = str(graph.value(s, SH.description) or "")
        if d:
            parts.add(d)

    attributes = {s: [] for s in shapes}
    links = []
    prohibited = set()  # box names only reachable via prohibited paths

    for s in sorted(shapes, key=lambda x: str(x)):
        if s not in boxes:
            continue
        src = boxes[s]

        # NodeShape-level sh:node on another named shape -> generalization.
        for target in graph.objects(s, SH.node):
            if target in boxes:
                links.append((boxes[target], src, "", "<|--"))

        # NodeShape-level class references -> 'is a' arrows.
        # - Direct sh:class and sh:and members: the class is required on every
        #   focus node, so the shape specializes the class ("shape is a class").
        # - sh:or members: each class is a valid alternative form of the shape
        #   (e.g. a reference shape accepting either a typed node or an IRI).
        required = list(graph.objects(s, SH["class"]))
        for members in graph.objects(s, SH["and"]):
            for member in graph.items(members):
                required.extend(member_terms(graph, member, SH["class"]))
        for cls in required:
            dst = class_to_box(graph, cls, boxes)
            if dst != src:
                links.append((dst, src, "", "<|--"))
        for members in graph.objects(s, SH["or"]):
            for member in graph.items(members):
                for cls in member_terms(graph, member, SH["class"]):
                    dst = class_to_box(graph, cls, boxes)
                    if dst != src:
                        links.append((dst, src, "", "..|>"))

        # Merge property shapes sharing a path: profiles tighten core
        # constraints by adding shapes on the same path; SHACL ANDs them, so
        # effective cardinality is [max of minCounts..min of maxCounts].
        by_path = {}
        for ps in graph.objects(s, SH.property):
            paths = list(graph.objects(ps, SH.path))
            if paths:
                by_path.setdefault(paths[0], []).append(ps)

        for path, pss in by_path.items():
            # A specialization can refine an inherited path with just sh:hasValue.
            constraints = [
                ps for parent in graph.transitive_objects(s, SH.node)
                for ps in graph.objects(parent, SH.property)
                if (ps, SH.path, path) in graph
            ]
            mins = [int(m) for ps in constraints
                    if (m := graph.value(ps, SH.minCount)) is not None]
            maxs = [int(m) for ps in constraints
                    if (m := graph.value(ps, SH.maxCount)) is not None]
            if any((ps, SH.hasValue, None) in graph for ps in constraints):
                mins.append(1)
            lo = max(mins) if mins else 0
            hi = min(maxs) if maxs else None
            if hi == 0:
                # Prohibited here: don't draw the path, and drop its class
                # targets later if nothing else links to them.
                for ps in pss:
                    for cls in member_terms(graph, ps, SH["class"]):
                        prohibited.add(class_to_box(graph, cls, boxes))
                continue
            hi_s = str(hi) if hi is not None else "*"
            card = f"[{lo}..{hi_s}]" if lo != hi or hi is None else f"[{lo}]"
            label = path_label(graph, path)

            targets = set()
            for ps in pss:
                for cls in member_terms(graph, ps, SH["class"]):
                    targets.add(class_to_box(graph, cls, boxes))
                for node in member_terms(graph, ps, SH.node):
                    if node in boxes:
                        targets.add(boxes[node])

            if targets:
                for dst in sorted(targets):
                    links.append((src, dst, f"{label} {card}", "-->"))
            else:
                types = {
                    prefixed(graph, d)
                    for ps in pss
                    for d in member_terms(graph, ps, SH.datatype)
                }
                if not types:
                    kinds = {
                        k
                        for ps in pss
                        for k in member_terms(graph, ps, SH.nodeKind)
                    }
                    if SH.IRI in kinds or SH.BlankNodeOrIRI in kinds:
                        types = {"IRI"}
                    elif SH.BlankNode in kinds:
                        types = {"bnode"}
                type_str = " or ".join(sorted(types)) if types else ""
                values = sorted(prefixed(graph, hv) for ps in pss for hv in graph.objects(ps, SH.hasValue))
                if values:
                    type_str = "= " + ", ".join(values)
                attributes[s].append(
                    f"{label} : {type_str} {card}".replace("  ", " ").strip()
                )

    # Drop boxes whose only link into the model was prohibited away.
    linked = {n for l in links for n in (l[0], l[1])}
    for name in prohibited - linked:
        boxes = {s: n for s, n in boxes.items() if n != name}
    # Drop conditional shapes that have nothing to show: no attributes and
    # no links (their rules are SPARQL constraints only).
    linked = {n for l in links for n in (l[0], l[1])}
    shown = {boxes[s] for s in boxes if attributes[s]} | linked
    boxes = {s: n for s, n in boxes.items() if n in shown or s not in conditional}
    conditions = {n: c for n, c in conditions.items() if n in boxes.values()}
    attributes = {s: a for s, a in attributes.items() if s in boxes}

    return boxes, attributes, links, conditions


def generate_puml(graph: "Graph", source: str) -> str:
    boxes, attributes, links, conditions = collect_model(graph)
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")

    lines = [PUML_HEADER]
    lines.append(f"caption Bron: {source} — gegenereerd {today}")
    # Emit one class per distinct box name, merging attribute lists.
    merged_attrs = {}
    for s, attrs in attributes.items():
        merged_attrs.setdefault(boxes[s], []).extend(attrs)
    for name in sorted(set(boxes.values())):
        attrs = merged_attrs.get(name, [])
        if name in conditions:
            lines.append(f'class "{name}" <<conditioneel>> {{')
            if conditions[name]:
                lines.append(f'  <i>{" en ".join(sorted(conditions[name]))}</i>')
                if attrs:
                    lines.append("  --")
        else:
            lines.append(f'class "{name}" {{')
        for attr in attrs:
            lines.append(f"  {attr}")
        lines.append("}")

    for src, dst, label, style in sorted(set(links)):
        suffix = f" : {label}" if label else ""
        lines.append(f'"{src}" {style} "{dst}"{suffix}')

    # Legenda als aparte package met echte pijlen (PlantUML-legend kan geen
    # relaties tekenen). Overervings-pijlen worden als --|> geschreven zodat
    # ze links-naar-rechts lezen als "kind is een ouder"; alle driehoek-
    # pijlen in het diagram betekenen 'is een'.
    legend = {
        "-->": ('"A"', '"B"', "-->", "eigenschap of relatie"),
        "tri": ('"Subtype"', '"Supertype"', "--|>", "'is een'"),
        "..|>": ('"Type"', '"«Verwijzing»"', "..|>", "is een geldige vorm van"),
    }
    used = {l[3] for l in links}
    items = [
        legend["-->"] if "-->" in used else None,
        legend["tri"] if used & {"<|--", "-up-|>"} else None,
        legend["..|>"] if "..|>" in used else None,
    ]
    items = [i for i in items if i]
    if items:
        lines.append('package "Legenda" <<frame>> {')
        for i, (src, dst, style, text) in enumerate(items):
            lines.append(f'    class {src} as leg{i}a')
            lines.append(f'    class {dst} as leg{i}b')
        lines.append("}")
        for i, (src, dst, style, text) in enumerate(items):
            lines.append(f"leg{i}a {style} leg{i}b : {text}")

    lines.append(PUML_FOOTER)
    return "\n".join(lines) + "\n"


DOCKER_IMAGE = os.environ.get("PLANTUML_DOCKER_IMAGE", "plantuml/plantuml")


def find_renderer(work_dir: Path):
    """Return a function rendering a .puml in work_dir, or None.

    Prefers Docker (the plantuml/plantuml image ships both Java and a graph
    layout engine); falls back to a locally installed PlantUML, which may
    additionally need Graphviz (newer jars fall back to the built-in Smetana
    engine automatically).
    """
    if shutil.which("docker") and subprocess.run(
        ["docker", "image", "inspect", DOCKER_IMAGE],
        capture_output=True,
    ).returncode == 0:
        def via_docker(puml_path: Path, fmt: str):
            subprocess.run(
                [
                    "docker", "run", "--rm",
                    "-v", f"{work_dir}:/data",
                    DOCKER_IMAGE,
                    f"-t{FORMAT_EXT[fmt]}", "-charset", "UTF-8", puml_path.name,
                ],
                check=True,
                capture_output=True,
                text=True,
            )
        return via_docker

    env = os.environ.get("PLANTUML_JAR")
    candidates = (
        [["java", "-jar", env]] if env and Path(env).exists() else []
    ) + (
        [[shutil.which("plantuml")]] if shutil.which("plantuml") else []
    ) + (
        [["java", "-jar", str(PROJECT_ROOT / "tools" / "plantuml.jar")]]
        if (PROJECT_ROOT / "tools" / "plantuml.jar").exists()
        else []
    )
    if candidates:
        cmd = candidates[0]

        def via_local(puml_path: Path, fmt: str):
            subprocess.run(
                cmd + [f"-t{FORMAT_EXT[fmt]}", "-charset", "UTF-8", str(puml_path)],
                check=True,
                capture_output=True,
                text=True,
            )
        return via_local

    return None


def render(render_fn, puml_path: Path, fmt: str) -> Path:
    """Render a .puml file to svg/png; returns the output path."""
    render_fn(puml_path, fmt)
    return puml_path.with_suffix(f".{FORMAT_EXT[fmt]}")


def main():
    parser = argparse.ArgumentParser(
        description="Generate UML diagrams from the LDTO SHACL shapes, fully locally."
    )
    parser.add_argument(
        "variants",
        nargs="*",
        choices=VARIANTS,
        help="Shapes variant(s) to draw (default: all)",
    )
    parser.add_argument(
        "-f",
        "--format",
        default="SVG",
        choices=["SVG", "PNG", "TXT"],
        help="Output format (default: SVG; TXT writes only the PlantUML source)",
    )
    parser.add_argument(
        "-o",
        "--output-dir",
        type=Path,
        default=PROJECT_ROOT / "uml",
        help="Output directory for PlantUML sources (default: ./uml)",
    )
    parser.add_argument(
        "--svg-dir",
        type=Path,
        default=PROJECT_ROOT / "docs",
        help="Output directory for rendered images (default: ./docs)",
    )
    args = parser.parse_args()
    if not args.variants:
        args.variants = VARIANTS

    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.svg_dir.mkdir(parents=True, exist_ok=True)

    render_fn = None
    if args.format != "TXT":
        render_fn = find_renderer(args.output_dir)
        if render_fn is None:
            print(
                "Error: no PlantUML renderer found. Run docker pull "
                "plantuml/plantuml, put plantuml.jar in tools/, set PLANTUML_JAR, "
                "or install plantuml. Use -f TXT to only generate the PlantUML "
                "source.",
                file=sys.stderr,
            )
            return 2

    status = 0
    for variant in args.variants:
        try:
            graph = merged_shapes_graph(variant)
            puml = generate_puml(
                graph, str(find_shapes_file(variant).relative_to(PROJECT_ROOT))
            )
            puml_path = args.output_dir / f"ldto-{variant}.puml"
            puml_path.write_text(puml, encoding="utf-8")
            print(f"Wrote {puml_path}")
            if args.format != "TXT":
                out = render(render_fn, puml_path, args.format)
                out = Path(shutil.move(str(out), args.svg_dir / out.name))
                print(f"Wrote {out}")
        except subprocess.CalledProcessError as e:
            print(
                f"Error: PlantUML failed for '{variant}': {e.stderr or e}",
                file=sys.stderr,
            )
            status = 1
        except Exception as e:
            print(f"Error generating diagram for '{variant}': {e}", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
