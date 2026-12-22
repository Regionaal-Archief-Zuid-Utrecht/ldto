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
    python scripts/draw.py kranten --view expanded
    python scripts/draw.py -f TXT          # only write PlantUML source (no renderer needed)
"""

import argparse
from collections import Counter
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from rdflib import RDF, SH, SKOS, URIRef, Variable  # noqa: E402
from rdflib.plugins.sparql import prepareQuery  # noqa: E402

from scripts.validate import SHACL_DIR, find_shapes_file, load_shapes_with_imports, profile_name, timestamp  # noqa: E402

VARIANTS = [
    "core", "kranten", "kranten-collectie", "bouwdossiers", "bouwdossiers-collectie",
    "thesauri", "kranten-integraal", "bouwdossiers-integraal",
    "thesauri-begrippen", "thesauri-pub", "thesauri-adres",
    "thesauri-locatie", "thesauri-actor", "thesauri-betrokkenheid",
]
COLLECTIONS = {v.removesuffix("-integraal") for v in VARIANTS if v.endswith("-integraal")}
MODEL_DIRS = {
    "core": "core",
    "kranten": "kranten",
    "bouwdossiers": "bouwdossiers",
    "thesauri": "thesauri",
    "thesauri-begrippen": "thesauri/begrippen",
    "thesauri-locatie": "thesauri/locaties",
    "thesauri-adres": "thesauri/adressen",
    "thesauri-pub": "thesauri/publicaties",
    "thesauri-actor": "thesauri/actoren",
    "thesauri-betrokkenheid": "thesauri/betrokkenheid",
}


def diagram_path(output):
    """Map a PlantUML stem to the published diagram, relative to docs/."""
    for suffix, name in [("-integraal-profiel", "profiel-integraal"), ("-profiel", "profiel-bestand"),
                         ("-collectie", "profiel-collectie"), ("-integraal", "model-uitgeklapt")]:
        if output.endswith(suffix):
            return Path(MODEL_DIRS[output.removesuffix(suffix)]) / f"{name}.svg"
    return Path(MODEL_DIRS[output]) / "model.svg"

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


def current(path, expected):
    """Ignore only a well-formed generation timestamp, never model content."""
    marker = r"(Automatisch gegenereerd door scripts/(?:document|draw)\.py op )\d{4}-\d\d-\d\d \d\d:\d\d:\d\d UTC"
    return path.is_file() and re.sub(marker, r"\1", path.read_text(encoding="utf-8"), count=1) == re.sub(
        marker, r"\1", expected, count=1)


def merged_shapes_graph(shapes_type: str, origins=None):
    """Load a shapes variant with its local owl:imports resolved."""
    graph = load_shapes_with_imports(shapes_type, origins=origins)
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


def level_targets(graph, conditional, boxes):
    """Index only simple positive SPARQL targets: ?this a C ; P V.

    A filter, union or extra pattern may select a narrower subset. In those
    cases keep the generic class instead of guessing a specialization.
    """
    levels = {}
    for shape in conditional:
        for target in graph.objects(shape, SH.target):
            query = graph.value(target, SH.select)
            if not query:
                continue
            plan = prepareQuery(str(query)).algebra.p
            if plan.name != "Project" or plan.p.name != "BGP":
                continue
            triples = plan.p.triples
            if len(triples) != 2 or any(s != Variable("this") for s, _, _ in triples):
                continue
            classes = [o for _, p, o in triples if p == RDF.type]
            if len(classes) == 1:
                for _, path, value in triples:
                    if path != RDF.type and isinstance(value, URIRef) and shape in boxes:
                        levels[classes[0], path, value] = boxes[shape]
    return levels


def is_reference(shape):
    return localname(shape).endswith("RefShape")


def node_box(graph, node, boxes):
    # A reference tightened to a specific class in the full profile can
    # point directly at that entity rather than an intermediate box.
    specific = set(graph.objects(node, SH["class"])) - {SKOS.Concept}
    if is_reference(node) and len(specific) == 1:
        return class_to_box(graph, specific.pop(), boxes)
    return boxes[node]


def relation_targets(graph, properties, boxes, levels):
    """Resolve restrictions on the same path before displaying alternatives."""
    classes = {cls for ps in properties for cls in member_terms(graph, ps, SH["class"])}
    nodes = {node for ps in properties for node in member_terms(graph, ps, SH.node)}
    targets = {class_to_box(graph, cls, boxes) for cls in classes}
    for node in nodes:
        if node in boxes:
            targets.add(boxes[node])
        for prop in graph.objects(node, SH.property):
            for cls in classes:
                key = cls, graph.value(prop, SH.path), graph.value(prop, SH.hasValue)
                if key in levels:
                    targets.discard(class_to_box(graph, cls, boxes))
                    targets.add(levels[key])

    # A local RefShape and an integral target constrain the same values.
    # Never collapse sh:or branches into a single preferred alternative.
    mandatory = {node for ps in properties for node in graph.objects(ps, SH.node) if node in boxes}
    if any(not is_reference(node) for node in mandatory):
        targets -= {boxes[node] for node in mandatory if is_reference(node)}

    aliases = {boxes[node]: node_box(graph, node, boxes) for node in nodes if node in boxes}
    return {aliases.get(name, name) for name in targets}


def inline_or_iri(graph, properties):
    """Recognize a typed inline blank node with a separate IRI alternative."""
    for ps in properties:
        for head in graph.objects(ps, SH["or"]):
            branches = list(graph.items(head))
            if len(branches) == 2 and {graph.value(b, SH.nodeKind) for b in branches} == {SH.BlankNode, SH.IRI}:
                return any((b, SH.nodeKind, SH.BlankNode) in graph
                           and any((b, pred, None) in graph for pred in (SH["class"], SH.node))
                           for b in branches)
    return False


def cardinality(lo, hi):
    return f"[{lo}]" if lo == hi else f"[{lo}..{hi if hi is not None else '*'}]"


def bounds(graph, constraints):
    """Intersect counts from property shapes that constrain the same path."""
    mins = [int(m) for ps in constraints for m in graph.objects(ps, SH.minCount)]
    maxs = [int(m) for ps in constraints for m in graph.objects(ps, SH.maxCount)]
    mins.append(len({v for ps in constraints for v in graph.objects(ps, SH.hasValue)}))
    return max(mins), min(maxs, default=None)


def super_shapes(graph, shape):
    """Follow both explicit sh:node and class-target inheritance, including cycles."""
    parents = set()
    pending = [shape]
    while pending:
        current = pending.pop()
        if current in parents:
            continue
        parents.add(current)
        pending.extend(graph.objects(current, SH.node))
        for cls in graph.objects(current, SH["class"]):
            pending.extend(graph.subjects(SH.targetClass, cls))
    return parents


def qualified_cards(graph, properties, boxes):
    """Per-alternative bounds (e.g. one newspaper and an optional volume)."""
    cards = {}
    for ps in properties:
        shape = graph.value(ps, SH.qualifiedValueShape)
        if shape is None:
            continue
        targets = ({node_box(graph, shape, boxes)} if shape in boxes
                   else relation_targets(graph, [shape], boxes, {}))
        if len(targets) == 1:
            hi = graph.value(ps, SH.qualifiedMaxCount)
            cards[targets.pop()] = cardinality(int(graph.value(ps, SH.qualifiedMinCount) or 0),
                                              int(hi) if hi is not None else None)
    return cards


def collect_model(graph: "Graph"):
    """Walk the shapes graph and return (boxes, attributes, links, conditions).

    - boxes:     shape -> display name (a box per named sh:NodeShape)
    - attributes: shape -> list of "name : type [card]" strings
    - links:     list of (src_name, dst_name, label, style) tuples
    - conditions: box name -> condition text, for 'pseudo classes': shapes
                 whose focus nodes are selected by a sh:target (e.g. all
                 Informatieobjects with a given aggregatieniveau)
    """
    shapes = {s for s in graph.subjects(RDF.type, SH.NodeShape) if isinstance(s, URIRef)}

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
        if len(classes) == 1 and classes[0] not in target_classes and classes[0] != SKOS.Concept:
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

    levels = level_targets(graph, conditional, boxes)
    subclasses = {}
    for child in conditional:
        for cls in graph.objects(child, SH["class"]):
            subclasses.setdefault(cls, set()).add(child)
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
                    if dst != src and cls not in required:
                        links.append((dst, src, "", "..|>"))

        # Merge property shapes sharing a path: profiles tighten core
        # constraints by adding shapes on the same path; SHACL ANDs them, so
        # effective cardinality is [max of minCounts..min of maxCounts].
        by_path = {}
        for ps in graph.objects(s, SH.property):
            paths = list(graph.objects(ps, SH.path))
            if paths:
                by_path.setdefault(paths[0], []).append(ps)

        parents = super_shapes(graph, s)
        for path, pss in by_path.items():
            # A specialization can refine an inherited path with just sh:hasValue.
            constraints = [
                ps for parent in parents
                for ps in graph.objects(parent, SH.property)
                if (ps, SH.path, path) in graph
            ]
            lo, hi = bounds(graph, constraints)
            if hi == 0:
                # Prohibited here: don't draw the path, and drop its class
                # targets later if nothing else links to them.
                for ps in pss:
                    for cls in member_terms(graph, ps, SH["class"]):
                        prohibited.add(class_to_box(graph, cls, boxes))
                continue
            card = cardinality(lo, hi)
            label = path_label(graph, path)
            targets = relation_targets(graph, pss, boxes, levels)

            if targets:
                # Hide the generic self-loop only if every included level
                # explicitly refines or prohibits the path.
                children = subclasses.get(graph.value(s, SH.targetClass))
                if targets == {src} and children and all(
                    any((ps, SH.path, path) in graph for ps in graph.objects(child, SH.property))
                    for child in children
                ):
                    continue
                per_target = qualified_cards(graph, pss, boxes)
                alternative = len(targets) > 1 and any((ps, SH["or"], None) in graph for ps in pss)
                for dst in sorted(targets):
                    target_card = per_target.get(dst, card)
                    suffix = " (alternatief, totaal)" if alternative and dst not in per_target else ""
                    if inline_or_iri(graph, pss):
                        suffix = " (blank node of IRI)"
                    links.append((src, dst, f"{label} {target_card}{suffix}", "-->"))
            else:
                types = {
                    prefixed(graph, d)
                    for ps in constraints
                    for d in member_terms(graph, ps, SH.datatype)
                }
                if not types:
                    kinds = {
                        k
                        for ps in constraints
                        for k in member_terms(graph, ps, SH.nodeKind)
                    }
                    if SH.IRI in kinds or SH.BlankNodeOrIRI in kinds:
                        types = {"IRI"}
                    elif SH.BlankNode in kinds:
                        types = {"bnode"}
                    elif SH.Literal in kinds:
                        types = {"Literal"}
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
    # Keep standalone conditional entities (e.g. actor) even without fields.
    used_refs = {dst for _, dst, _, style in links if style == "-->"}
    unused = {name for s, name in boxes.items() if is_reference(s) and name not in used_refs}
    links = [edge for edge in links if not unused.intersection(edge[:2])]
    boxes = {s: n for s, n in boxes.items() if n not in unused}
    conditions = {n: c for n, c in conditions.items() if n in boxes.values()}
    attributes = {s: a for s, a in attributes.items() if s in boxes}

    return boxes, attributes, links, conditions


def thesaurus_model(source):
    """Shared place constraints are documented within the location thesaurus."""
    if source.stem in ("ldto-thesauri-plaats", "ldto-thesauri-locatie-basis"):
        return "ldto-thesauri-locatie"
    return source.stem


def collection_projection(boxes, links, origins, compact):
    """Follow collection relationships, stopping at managed entries in compact mode."""
    external = {name: thesaurus_model(origins[shape]) for shape, name in boxes.items()
                if shape in origins and origins[shape].parent == SHACL_DIR / "thesauri"}
    refs = {name for shape, name in boxes.items() if is_reference(shape)}
    endpoints = refs | set(external)
    visible = set(boxes.values()) - endpoints
    selected = set()
    # Relations point to their targets; inheritance points from parent to child.
    # Do not expand an entire SKOS thesaurus via a shared superclass.
    while True:
        before = len(visible)
        for edge in links:
            src, dst, _, style = edge
            origin, target = (src, dst) if style == "-->" else (dst, src)
            if origin in visible and not (compact and origin in endpoints):
                selected.add(edge)
                visible.add(target)
            if not compact and style == "<|--" and src in visible and src != "skos:Concept":
                selected.add(edge)
                visible.add(dst)
        if len(visible) == before:
            break
    stubs = {name: external.get(name) for name in visible & endpoints} if compact else {}
    return {s: n for s, n in boxes.items() if n in visible}, selected, stubs


def generate_puml(graph: "Graph", source: str, *, view="profile", origins=None) -> str:
    boxes, attributes, links, conditions = collect_model(graph)
    stubs = {}
    if view in ("compact", "expanded"):
        if origins is None:
            raise ValueError("Collection views require module origins")
        boxes, links, stubs = collection_projection(boxes, links, origins, view == "compact")

    lines = [PUML_HEADER]
    title = {"compact": "Compact model (A + B + C)", "expanded": "Uitgeklapt model (A + B + C)",
             "profile": "Profiel"}[view]
    if view == "profile":
        profile = Path(source).stem.removeprefix("ldto-")
        if profile in COLLECTIONS:
            title = "Bestandsprofiel (A)"
        elif profile.endswith("-collectie"):
            title = "Collectieprofiel (A + B)"
        elif profile.endswith("-integraal"):
            title = "Integraal profiel (A + B + C)"
    lines.append(f"caption {title} — bron: {source}\\nAutomatisch gegenereerd door scripts/draw.py op {timestamp()}")
    if stubs:
        lines.append("left to right direction")
        lines.append("skinparam classBackgroundColor<<referentie>> #E6F4F0")
    # Emit one class per distinct box name, merging attribute lists.
    merged_attrs = {}
    for s, name in boxes.items():
        merged_attrs.setdefault(name, set()).update(attributes[s])
    for name in sorted(set(boxes.values())):
        attrs = merged_attrs.get(name, [])
        if name in stubs:
            module = stubs[name]
            # Compact diagrams live one directory below the publication root.
            link = f" [[../{diagram_path(module.removeprefix('ldto-')).as_posix()}]]" if module else ""
            lines.append(f'class "{name}" <<referentie>>{link}')
            continue
        if name in conditions:
            lines.append(f'class "{name}" <<conditioneel>> {{')
            if conditions[name]:
                lines.append(f'  <i>{" en ".join(sorted(conditions[name]))}</i>')
                if attrs:
                    lines.append("  --")
        else:
            lines.append(f'class "{name}" {{')
        for attr in sorted(attrs):
            if view == "compact" and len(attr) > 68:
                attr = attr.replace(" : ", r" :\n  ", 1).replace(" or ", r" or\n  ")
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
        legend["tri"] if "<|--" in used else None,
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


DOCKER_IMAGE = os.environ.get("PLANTUML_DOCKER_IMAGE", "plantuml/plantuml:1.2026.10")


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


def diagram_spec(variant, view=None):
    """Return input profile, projection and output stem without overwriting other views."""
    base = variant.removesuffix("-integraal")
    if base not in COLLECTIONS:
        if view not in (None, "profile"):
            raise ValueError(f"{variant} has no collection projection")
        return variant, "profile", variant
    if view is None:
        view = "expanded" if variant != base else "compact"
    if view == "profile":
        return variant, view, f"{variant}-profiel"
    full = f"{base}-integraal"
    return full, view, base if view == "compact" else full


def main():
    parser = argparse.ArgumentParser(
        description="Generate UML diagrams from the LDTO SHACL shapes, fully locally."
    )
    parser.add_argument(
        "variants",
        nargs="*",
        type=profile_name,
        help="Shapes variants (default: all): " + ", ".join(VARIANTS),
    )
    parser.add_argument("--view", choices=["compact", "expanded", "profile"],
                        help="Compact or expanded collection model, or the exact validation profile")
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
    default_set = not args.variants and not args.view
    if not args.variants:
        args.variants = sorted(COLLECTIONS) if args.view in ("compact", "expanded") else VARIANTS
    if set(args.variants) - set(VARIANTS):
        parser.error("Unknown variant. Choose from " + ", ".join(VARIANTS))

    args.output_dir.mkdir(parents=True, exist_ok=True)
    args.svg_dir.mkdir(parents=True, exist_ok=True)

    render_fn = None
    if args.format != "TXT":
        render_fn = find_renderer(args.output_dir)
        if render_fn is None:
            print(
                "Error: no PlantUML renderer found. Run docker pull "
                f"{DOCKER_IMAGE}, put plantuml.jar in tools/, set PLANTUML_JAR, "
                "or install plantuml. Use -f TXT to only generate the PlantUML "
                "source.",
                file=sys.stderr,
            )
            return 2

    status = 0
    jobs = [(v, args.view) for v in args.variants]
    if default_set:
        jobs.extend((v, "profile") for v in sorted(COLLECTIONS))
    for variant, requested_view in jobs:
        try:
            profile, view, output = diagram_spec(variant, requested_view)
            origins = {}
            graph = merged_shapes_graph(profile, origins)
            puml = generate_puml(
                graph, str(find_shapes_file(profile).relative_to(PROJECT_ROOT)),
                view=view, origins=origins,
            )
            puml_path = args.output_dir / f"ldto-{output}.puml"
            puml_path.write_text(puml, encoding="utf-8")
            print(f"Wrote {puml_path}")
            if args.format != "TXT":
                out = render(render_fn, puml_path, args.format)
                destination = args.svg_dir / diagram_path(output).with_suffix(out.suffix)
                destination.parent.mkdir(parents=True, exist_ok=True)
                out = Path(shutil.move(str(out), destination))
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
