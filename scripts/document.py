#!/usr/bin/env python3
"""Generate the Dutch model reference from the same SHACL imports as the validator."""

import argparse
import os
import re
import sys
from collections import defaultdict
from pathlib import Path

from rdflib import BNode, Graph, Namespace, RDF, RDFS, SH, SKOS, URIRef

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from scripts import draw
from scripts.validate import SHACL_DIR, find_shapes_file, load_shapes_with_imports, timestamp

DOCS = ROOT / "docs"
LDTO = Namespace("https://data.razu.nl/def/ldto/")
SHAPES = Namespace("https://data.razu.nl/def/ldto-shacl/")


def header():
    return f"> Automatisch gegenereerd door scripts/document.py op {timestamp()}. Wijzig de bron, niet dit bestand."


MODELS = {
    "kranten": ("Kranten", "examples/kranten/README.md"),
    "bouwdossiers": ("Bouwdossiers", "examples/bouwdossiers/README.md"),
    "core": ("LDTO-kern", "examples/kranten/pilot/records.ttl"),
    "thesauri": ("Thesauri", "examples/thesauri"),
    "thesauri-begrippen": ("Thesauri: gedeelde SKOS-regels", "examples/thesauri/locaties.ttl"),
    "thesauri-locatie": ("Locatiethesaurus: plaatsen, regio’s en woonplaatsen", "examples/thesauri/locaties.ttl"),
    "thesauri-adres": ("Adresthesaurus", "examples/thesauri/adressen.ttl"),
    "thesauri-pub": ("Publicatiethesaurus", "tests/thesauri/valid/newspaper.ttl"),
    "thesauri-actor": ("Actorthesaurus", "examples/kranten/pilot/thesauri.ttl"),
    "thesauri-betrokkenheid": ("Thesaurus Betrokkenheid", "examples/thesauri/betrokkenheid.ttl"),
}


def relative(target, directory):
    return Path(os.path.relpath(target, directory)).as_posix()


def model_page(model):
    return DOCS / draw.MODEL_DIRS[model] / "README.md"


def delivery_template(model):
    return Path(__file__).with_name(f"{model}.aanlevering.md.in")


def model_link(model, directory=DOCS, fragment=""):
    return f"[{MODELS[model][0]}]({relative(model_page(model), directory)}{fragment})"


def diagram_guide(model=None):
    models = [model] if model else [m for m in MODELS if m in draw.COLLECTIONS]
    headers = ["Diagram", "Fasen", "Wat zie je?"]
    if not model:
        headers.extend(MODELS[m][0] for m in models)
    lines = ["## Welk diagram kies je?", "",
             "**Vier diagrammen, drie validatiefasen.** De twee modeldiagrammen gebruiken "
             "hetzelfde integrale profiel. Alleen het detailniveau verschilt. De twee "
             "profieldiagrammen tonen wat je al kunt toetsen zonder thesauri.", "",
             row(*headers), row(*(["---"] * len(headers)))]
    for suffix, label, phases, description in [
        ("", "Compact model", "A + B + C", "De collectie met verwijzingen naar thesauri. Begin hier voor het overzicht."),
        ("-integraal", "Uitgeklapt model", "A + B + C", "Ook de eigenschappen en relaties van de relevante thesaurusbegrippen."),
        ("-profiel", "Bestandsprofiel", "A", "De structuur van één RDF-bestand, inclusief lokale blank nodes."),
        ("-collectie", "Collectieprofiel", "A + B", "De RDF-bestanden van de collectie in samenhang, inclusief de archivistische hiërarchie."),
    ]:
        paths = [draw.diagram_path(m + suffix) for m in models]
        if model:
            lines.append(row(f"[{label}]({paths[0].name})", phases, description))
        else:
            lines.append(row(f"`{paths[0].name}`", phases, description,
                             *(f"[SVG]({path.as_posix()})" for path in paths)))
    return lines + ["", "Open de compacte SVG rechtstreeks om via `«referentie»` door te klikken "
                    "naar een beschikbaar thesaurusdiagram. Raadpleeg de tabellen voor regels "
                    "die niet in het diagram passen, zoals SPARQL-controles.", ""]


def overview():
    lines = ["# Informatiemodellen RAZU", "", header(), "",
             "Deze modeldocumentatie is bedoeld voor iedereen die meewerkt aan de ontwikkeling "
             "en het beheer van het RAZU e-depot en de informatiemodellen.", "",
             "De **LDTO-kern** bevat de gedeelde "
             "eisen. Een **collectiemodel** vult die aan. Een **thesaurus** beschrijft de "
             "begrippen waarnaar de RDF-bestanden van de collectie via URI’s verwijzen.", "",
             "Nieuw bij LDTO? Lees [van MDTO naar LDTO](../def/README.md) of volg "
             "[één krantentitel van RDF-bestand naar thesaurus](core/README.md#aggregatieniveau).", "",
             "## Collectiemodellen en kern", ""]
    for model, (_, example) in MODELS.items():
        if model == "thesauri":
            lines += [""] + diagram_guide()
            lines += ["", "## Thesauri", "",
                      "Het overzicht combineert alle thesauri. De pagina’s eronder tonen elk een deel "
                      "van datzelfde model. Een BAG-woonplaats is een bijzondere plaats binnen de "
                      "locatiethesaurus, geen afzonderlijke thesaurus.", ""]
        if model in ("core", "thesauri"):
            lines += ["| Model | Diagram | Voorbeeld |", "| --- | --- | --- |"]
        if model == "kranten":
            lines += ["| Collectie | Overzicht | Voorbeeld |", "| --- | --- | --- |"]
        lines.append(row(model_link(model), f"[SVG]({draw.diagram_path(model).as_posix()})", f"[Voorbeeld](../{example})"))
        if model == "bouwdossiers":
            lines += [""]
            for name, (title, _) in MODELS.items():
                if delivery_template(name).exists():
                    lines += [f"**Voor het gesprek met een gemeente:** [Aanleverspecificatie {title.lower()} "
                              f"(concept)]({draw.MODEL_DIRS[name]}/aanleverspecificatie.md)", ""]
            lines += ["De kern is ook zelfstandig te gebruiken:", ""]
    lines += ["", "## Valideren in drie stappen", "",
              "Het **model** beschrijft wat uiteindelijk moet kloppen. Het **profiel** bepaalt "
              "welke eisen je al kunt toetsen met de beschikbare gegevens. De namen hieronder "
              "zijn de argumenten voor [validate.py](../scripts/validate.py).", "",
              "| Stap | Invoer en controle | Kranten | Bouwdossiers |",
              "| --- | --- | --- | --- |"]
    steps = {
        "A · Bestand": "Elk RDF-bestand van de collectie afzonderlijk: kloppen de structuur, waarden en URI’s?",
        "B · Collectie": "De RDF-bestanden van de collectie in samenhang: kloppen de onderlinge relaties en de hiërarchie?",
        "C · Integraal": "De collectie in samenhang met de gekoppelde thesauri: verwijzen de URI’s naar de juiste begrippen?",
    }
    for phase, description in steps.items():
        cells = []
        for model in ("kranten", "bouwdossiers"):
            profile = dict(profiles(model)).get(phase)
            cells.append(f"[`{profile}`](../{find_shapes_file(profile).relative_to(ROOT)})"
                         if profile else "Nog geen afzonderlijk profiel")
        lines.append(row(phase, description, *cells))
    lines += ["", "Voor de [krantenpilot](../examples/kranten/README.md) voer je A, B en C "
              "vanuit de projectmap in één keer uit:", "",
              "```bash",
              "python scripts/validate.py examples/kranten/pilot/records.ttl kranten --stages \\",
              "  --thesauri examples/kranten/pilot/thesauri.ttl",
              "```", "",
              "De pilot bundelt de metadata in één RDF-bestand. Geef bij een levering de map met "
              "de afzonderlijke RDF-bestanden van de collectie op. "
              "Zonder `--thesauri` stopt `--stages` na B. De thesauri blijven aparte invoer; "
              "`owl:imports` laadt alleen regels, geen gegevens.", "",
              "Bij kranten volstaat een plaats of regio in de locatiethesaurus. De extra BAG-eisen "
              "voor woonplaatsen gelden bij zelfstandige validatie met `thesauri-locatie` en bij "
              "`bouwdossiers-integraal`. Gebruik `thesauri` voor de volledige, zelfstandige controle.", "",
              "## Waar staat wat?", "",
              "| Map | Functie | Bewerken? |", "| --- | --- | --- |",
              "| [def/](../def/README.md) | `ldto.ttl` definieert de klassen en eigenschappen. | Ja, de ontologie. |",
              "| [shacl/](../shacl) | Profielen kiezen de regels uit de kern, `common/`, `collections/` en `thesauri/`. De C-profielen staan in `integraal/`. | Ja, hier staan de eisen. |",
              "| [examples/](../examples) | RDF-voorbeelden en werkwijze per collectie. | Ja. |",
              "| [scripts/](../scripts) en [tests/](../tests) | Validatie, generatie en controles. | Ja. |",
              "| [uml/](../uml) | PlantUML-bronnen voor de diagrammen. | Nee, gegenereerd. |",
              "| [docs/](README.md) | De handleiding die je nu leest en de SVG-diagrammen. | Nee, gegenereerd. |",
              "", "## Onderhoud", "",
              "Wijzig de bronregels en toelichtingen in SHACL. Werk de diagrammen bij met "
              "`python scripts/draw.py`, daarna de pagina’s met `python scripts/document.py`. "
              "Controleer het resultaat met `python -m pytest -q`. Zie ook de "
              "[handleiding](../README.md) en [architectuur](../ARCHITECTUUR.md)."]
    return "\n".join(lines) + "\n"


def text(graph, subject, *predicates):
    if subject is not None:
        for predicate in predicates:
            values = sorted(graph.objects(subject, predicate), key=lambda v: (
                getattr(v, "language", None) != "nl", bool(getattr(v, "language", None)), str(v)))
            if values:
                return " ".join(str(values[0]).split())
    return ""


def row(*cells):
    return "| " + " | ".join(cell.replace("|", "&#124;") or "—" for cell in cells) + " |"


def anchor(shape):
    return draw.localname(shape).lower()


def profiles(model):
    if model not in draw.COLLECTIONS:
        return [("Basis" if model == "core" else "Thesaurus", model)]
    stages = [("A · Bestand", model)]
    if model + "-collectie" in draw.VARIANTS:
        stages.append(("B · Collectie", model + "-collectie"))
    return stages + [("C · Integraal", model + "-integraal")]


def property_shapes(graph, shape, path):
    return {ps for parent in draw.super_shapes(graph, shape)
            for ps in graph.objects(parent, SH.property)
            if (ps, SH.path, path) in graph and (ps, SH.severity, SH.Warning) not in graph}


def delivery_requirement(graph, field):
    """Read a model requirement, not a contractual obligation for the sender."""
    shape, path, *qualifier = field.split()
    props = property_shapes(graph, SHAPES[shape], graph.namespace_manager.expand_curie(path))
    if not props:
        raise ValueError(f"Onbekend aanleverveld: {field}")
    lo, hi = draw.bounds(graph, props)
    if qualifier:
        category, = qualifier
        matches = [ps for ps in props if (ps, SH.qualifiedValueShape, SHAPES[category]) in graph]
        if not matches:
            raise ValueError(f"Onbekende categorie voor aanleverveld: {field}")
        lo = max(int(graph.value(ps, SH.qualifiedMinCount) or 0) for ps in matches)
    if hi == 0:
        raise ValueError(f"Verboden aanleverveld: {field}")
    if lo > 1:
        return f"Nodig (minimaal {lo})"
    return "Nodig" if lo else "Aanvullend"


def delivery_page(graph, template):
    title, body = template.read_text(encoding="utf-8").split("\n", 1)
    body = re.sub(r"\{\{([^{}\n]+)\}\}", lambda m: delivery_requirement(graph, m[1]), body)
    if "{{" in body or "}}" in body:
        raise ValueError(f"Ongeldig aanleverveld in {template}")
    return f"{title}\n{body.rstrip()}\n\n---\n\nAutomatisch gegenereerd door scripts/document.py op {timestamp()}.\n"


class Document:
    def __init__(self, model, ontology):
        self.model = model
        self.directory = model_page(model).parent
        self.ontology = ontology
        self.stages = profiles(model)
        self.origins, self.sources, self.phases = {}, {}, {}
        # Use actual import closures, not blank-node identities across separate parses.
        for phase, profile in self.stages:
            versions = {}
            if profile == self.stages[-1][1]:
                self.g = load_shapes_with_imports(profile, versions, origins=self.origins,
                                                  sources=self.sources)
            else:
                load_shapes_with_imports(profile, versions)
            for filename in versions:
                self.phases.setdefault(SHACL_DIR / filename, phase)
        self.g.bind("schema", "http://schema.org/", replace=True)
        self.boxes, _, _, _ = draw.collect_model(self.g)
        # A diagram collapses reference shapes onto their concrete targets.
        # Keep them in the reference manual: they also hold URI and scheme rules.
        for shape in self.origins:
            if draw.is_reference(shape) and (None, SH.node, shape) in self.g:
                self.boxes.setdefault(shape, text(self.g, shape, SH.name) or draw.localname(shape))
        self.levels = draw.level_targets(self.g, set(self.boxes), self.boxes)
        self.by_name = {name: s for s, name in self.boxes.items()}
        self.rules = defaultdict(set)

    def link(self, shape):
        return f"[{self.boxes[shape]}](#{anchor(shape)})"

    def term(self, node):
        if node in self.boxes:
            return self.link(node)
        if node is None:
            return ""
        if isinstance(node, URIRef) and str(node).startswith("https://data.razu.nl/id/"):
            return f"[{str(node).split('/')[-2]}/{draw.localname(node)[:8]}…]({node})"
        return f"`{draw.prefixed(self.g, node)}`"

    def rule(self, triple, subject, message, severity="Eis"):
        source = self.sources[triple]
        self.rules[self.phases[source]].add((subject, severity, message, source))

    def constraints(self, props):
        g = self.g
        details = set()
        for ps in props:
            for pred, label in [(SH.minInclusive, "minimum"), (SH.minLength, "min. lengte"),
                                (SH.maxLength, "max. lengte"), (SH.pattern, "patroon")]:
                for value in g.objects(ps, pred):
                    details.add(f"{label} `{value}`")
            for value in g.objects(ps, SH.hasValue):
                details.add("vereist: " + self.term(value))
            for head in g.objects(ps, SH["in"]):
                details.add("keuze uit: " + ", ".join(self.term(v) for v in g.items(head)))
            for q in g.objects(ps, SH.qualifiedValueShape):
                if q in self.boxes:
                    continue
                lo = int(g.value(ps, SH.qualifiedMinCount) or 0)
                hi = g.value(ps, SH.qualifiedMaxCount)
                card = draw.cardinality(lo, int(hi) if hi is not None else None)
                for langs in g.objects(q, SH.languageIn):
                    details.add(f"{card} met taalcode " + ", ".join(f"`{v}`" for v in g.items(langs)))
                for pattern in g.objects(q, SH.pattern):
                    details.add(f"{card} met patroon `{pattern}`")
                for nested in g.objects(q, SH.property):
                    for condition in g.objects(nested, SH.qualifiedValueShape):
                        for head in g.objects(condition, SH["in"]):
                            details.add(f"{card} via " + " / ".join(self.path(g.value(nested, SH.path))) +
                                        " naar " + ", ".join(self.term(v) for v in g.items(head)))
        return sorted(details)

    def path(self, path):
        if isinstance(path, URIRef):
            return [self.term(path)]
        inverse = self.g.value(path, SH.inversePath)
        if inverse:
            return ["^" + self.term(inverse)]
        return [part for step in self.g.items(path) for part in self.path(step)]

    def values(self, props):
        g = self.g
        targets = draw.relation_targets(g, props, self.boxes, self.levels)
        cards = draw.qualified_cards(g, props, self.boxes)
        values = []
        for name in sorted(targets):
            target = self.link(self.by_name[name]) if name in self.by_name else f"`{name}`"
            values.append(f"{target} {cards.get(name, '')}".strip())
        if values and cards:
            return "<br>".join(values)
        if len(values) == 1 and draw.inline_or_iri(g, props):
            return f"{values[0]} (blank node) of IRI"
        datatypes = {self.term(d) for ps in props for d in draw.member_terms(g, ps, SH.datatype)}
        if datatypes:
            values.append(" of ".join(sorted(datatypes)))
        else:
            kinds = {draw.localname(k) for ps in props for k in draw.member_terms(g, ps, SH.nodeKind)}
            required = {draw.localname(k) for ps in props for k in g.objects(ps, SH.nodeKind)}
            if required:
                if len(values) > 1 and any((ps, SH["or"], None) in g for ps in props):
                    values = ["(" + " of ".join(values) + ")"]
                return " en ".join(values + sorted(required))
            values.extend(sorted(kinds))
        return (" of " if any((ps, SH["or"], None) in g for ps in props) else " en ").join(values)

    def phases_for_path(self, shape, direct):
        """Include later refinements of a named property or its reference shape."""
        g = self.g
        files = {self.sources[shape, SH.property, ps] for ps in direct}
        for ps in direct:
            files.update(self.sources[t] for t in g.triples((ps, None, None)))
            for node in draw.member_terms(g, ps, SH.node):
                if draw.is_reference(node):
                    files.update(self.sources[t] for t in g.triples((node, None, None))
                                 if t[1] in (SH["class"], SH.property, SH.node, SH.sparql))
        first = self.phases[self.origins[shape]]
        if first == self.stages[-1][0]:
            return first.split()[0]
        return ", ".join(sorted({self.phases[f].split()[0] for f in files}))

    def properties(self, shape):
        g = self.g
        grouped = defaultdict(set)
        for ps in g.objects(shape, SH.property):
            grouped[g.value(ps, SH.path)].add(ps)
        result = []
        for path, direct in grouped.items():
            subject = self.link(shape) + " · " + self.term(path)
            for ps in direct:
                warning = (ps, SH.severity, SH.Warning) in g
                message = text(g, ps, SH.description, SH.message, RDFS.comment)
                if warning or (ps, SH.qualifiedValueShape, None) in g or (ps, SH.xone, None) in g:
                    if message:
                        self.rule((shape, SH.property, ps), subject, message,
                                  "Waarschuwing" if warning else "Eis")
                for msg in g.objects(ps, SH.message):
                    if (self.sources[ps, SH.message, msg] != self.sources[shape, SH.property, ps]
                            and (ps, SH.qualifiedValueShape, None) not in g):
                        self.rule((ps, SH.message, msg), subject, str(msg))
            props = property_shapes(g, shape, path)
            lo, hi = draw.bounds(g, props)
            count = "**Verboden**" if hi == 0 else draw.cardinality(lo, hi)
            details = self.constraints(props)
            for node in sorted({n for ps in props for n in draw.member_terms(g, ps, SH.node)
                                if n in self.boxes and draw.is_reference(n)}):
                if self.link(node) not in self.values(props):
                    details.append("Verwijzing: " + self.link(node))
            descriptions = sorted({text(g, ps, SH.description) for ps in props} - {""})
            if not descriptions:
                descriptions = [text(self.ontology, path, SKOS.definition)]
            if hi == 0:
                descriptions = sorted({text(g, ps, SH.message) for ps in direct})
            if any((ps, SH.severity, SH.Warning) in g for ps in direct):
                details.append("[Waarschuwing](#validatieregels)")
            order = min((float(v) for ps in direct for v in g.objects(ps, SH.order)), default=9999)
            groups = {group for ps in direct for group in g.objects(ps, SH.group)}
            group = min((text(g, group, RDFS.label, SH.name) or draw.localname(group)
                         for group in groups), default="")
            name = min((str(n) for ps in direct for n in g.objects(ps, SH.name)),
                       default=text(self.ontology, path, RDFS.label))
            label = (name + "<br>" if name else "") + " / ".join(self.path(path))
            notes = "<br>".join(filter(None, descriptions + details))
            fields = [label, count, self.values(props) if hi != 0 else "", notes]
            if len(self.stages) > 1:
                fields.insert(1, self.phases_for_path(shape, direct))
            result.append((group, order, str(path), row(*fields)))
        return sorted(result)

    def entity(self, shape):
        g = self.g
        name = self.boxes[shape]
        lines = [f'<a id="{anchor(shape)}"></a>', "", f"### {name}", ""]
        cls = g.value(shape, SH.targetClass)
        definitions = [text(self.ontology, c, SKOS.definition)
                       for c in sorted(g.objects(shape, SH["class"]))]
        description = (text(g, shape, SH.description) or text(self.ontology, cls, SKOS.definition)
                       or text(g, shape, RDFS.comment) or " ".join(filter(None, definitions)))
        if description:
            lines += [description, ""]
        source = self.origins[shape]
        metadata = [f"[`{draw.localname(shape)}`]({relative(source, self.directory)})"]
        for extension in sorted({self.sources[t] for t in g.triples((shape, None, None))} - {source}):
            metadata.append(f"[{extension.name}]({relative(extension, self.directory)})")
        variant = draw.thesaurus_model(source).removeprefix("ldto-")
        if variant != self.model and variant in MODELS and variant.startswith("thesauri-"):
            metadata.append(model_link(variant, self.directory, "#" + anchor(shape)))
        for kind in g.objects(shape, SH.nodeKind):
            metadata.append(draw.localname(kind))
        lines += [" · ".join(metadata), ""]
        parents = {self.link(s) for s in draw.super_shapes(g, shape) - {shape} if s in self.boxes}
        if parents:
            lines += ["Ook van toepassing: " + ", ".join(sorted(parents)) + ".", ""]
        classes = {self.term(c) for c in g.objects(shape, SH["class"])}
        for head in g.objects(shape, SH["and"]):
            classes.update(self.term(c) for item in g.items(head) for c in g.objects(item, SH["class"]))
        if classes:
            phases = {self.phases[self.sources[shape, SH["class"], c]]
                      for c in g.objects(shape, SH["class"])}
            qualifier = f" ({next(iter(phases))})" if len(phases) == 1 and len(self.stages) > 1 else ""
            lines += [f"Vereiste typen{qualifier}: " + ", ".join(sorted(classes)) + ".", ""]
        for neg in g.objects(shape, SH["not"]):
            lines += ["Uitgesloten type: " + self.term(g.value(neg, SH["class"])) + ".", ""]
        for detail in self.constraints([shape]):
            lines += [detail[0].upper() + detail[1:], ""]
        for head in g.objects(shape, SH["or"]):
            options = []
            for branch in g.items(head):
                parts = [self.values([branch])]
                for sub in g.objects(branch, SH["and"]):
                    parts.extend(self.constraints(g.items(sub)))
                options.append(" met ".join(filter(None, parts)))
            phase = self.phases[self.sources[shape, SH["or"], head]]
            qualifier = f" ({phase})" if len(self.stages) > 1 else ""
            lines += [f"Alternatieven{qualifier}: " + " of ".join(options) + ".", ""]
        for pred in (SH.sparql, SH.node):
            for rule in g.objects(shape, pred):
                if isinstance(rule, BNode):
                    message = text(g, rule, SH.description, SH.message)
                    if message:
                        self.rule((shape, pred, rule), self.link(shape), message)
        previous = None
        for group, _, _, entry in self.properties(shape):
            if group != previous:
                if group:
                    lines += ["", f"**{group}**", ""]
                headers = ["Eigenschap", "Aantal", "Waarde of doel", "Toelichting en eisen"]
                if len(self.stages) > 1:
                    headers.insert(1, "Fase")
                lines += [row(*headers), row(*(["---"] * len(headers)))]
                previous = group
            lines.append(entry)
        return lines + [""]

    def aggregation_example(self):
        """Trace one pilot record through the ontology, SKOS data and core target."""
        pilot = ROOT / "examples/kranten/pilot"
        records = Graph().parse(pilot / "records.ttl")
        thesauri = Graph().parse(pilot / "thesauri.ttl")
        record = URIRef("https://data.razu.nl/id/object/nl-wbdrazu-k50907905-689-11")
        prop = LDTO.aggregatieniveau
        level = records.value(record, prop, any=False)
        parent = records.value(record, LDTO.isOnderdeelVan, any=False)
        domain = self.ontology.value(prop, RDFS.domain, any=False)
        shape = self.by_name[self.levels[domain, prop, level]]
        scheme = thesauri.value(level, SKOS.inScheme, any=False)
        title = text(records, record, LDTO.naam)
        label = text(thesauri, level, SKOS.prefLabel)
        archive = text(records, parent, LDTO.naam)
        scheme_label = text(thesauri, scheme, SKOS.prefLabel)
        if not all((title, label, archive, scheme_label)):
            raise ValueError("Onvolledig voorbeeld van aggregatieniveau in de krantenpilot")
        return [
            '<a id="aggregatieniveau"></a>', "", "## Hoe werkt een aggregatieniveau?", "",
            f"**{title}** is de titel van een krant. De beschrijving van de Serie verwijst naar twee verschillende dingen: "
            f"het bovenliggende archief **{archive}** en het begrip **{label}**. "
            "De pijlen hieronder volgen de richting van de RDF-relaties.", "",
            "```mermaid", "flowchart LR",
            '    subgraph collectie["RDF-bestanden van de collectie"]',
            f'        krant["{title}"] -->|ldto:isOnderdeelVan| archief["{archive}"]',
            "    end", '    subgraph concepts["Thesaurus"]',
            f'        level["{label}"] -->|skos:inScheme| scheme["{scheme_label}"]',
            "    end", "    krant -->|ldto:aggregatieniveau| level", "```", "",
            f"In de [ontologie](../../def/ldto.ttl) is `{prop.n3(self.ontology.namespace_manager)}` "
            f"een `{self.ontology.value(prop, RDF.type).n3(self.ontology.namespace_manager)}` "
            f"met domein `{domain.n3(self.ontology.namespace_manager)}` en bereik "
            f"`{self.ontology.value(prop, RDFS.range).n3(self.ontology.namespace_manager)}`. "
            "De ontologie beschrijft de betekenis van de relatie. SHACL bepaalt welke waarden zijn toegestaan.", "",
            f"Het [RDF-bestand](../../examples/kranten/pilot/records.ttl) bevat de URI van het begrip, "
            f"niet de tekst ‘{label}’. Het label en het lidmaatschap staan in de "
            "[thesaurusgegevens](../../examples/kranten/pilot/thesauri.ttl).", "",
            "```turtle", f"<{record}>", f"    <{prop}> <{level}> .", "```", "",
            f"Door deze waarde gelden naast de eisen voor het [Informatieobject](#informatieobjectshape) "
            f"ook die voor {self.link(shape)}. Vergelijk de regels voor "
            f"[kranten](../kranten/README.md#{anchor(shape)}) en "
            f"[bouwdossiers](../bouwdossiers/README.md#{anchor(shape)}). "
            "[Meer over de vertaling van MDTO naar LDTO](../../def/README.md).", "",
        ]

    def render(self):
        title, example = MODELS[self.model]
        index = relative(DOCS / "README.md", self.directory)
        parent = " · " + model_link("thesauri", self.directory) if self.model.startswith("thesauri-") else ""
        lines = [f"# {title}", "", header(), "", f"[Alle modellen en werkwijze]({index}){parent} · "
                 f"[Voorbeeld]({relative(ROOT / example, self.directory)}) · [Diagram openen](model.svg)", ""]
        if delivery_template(self.model).exists():
            lines += ["**Voor het gesprek met een gemeente:** gebruik de "
                      "[aanleverspecificatie (concept)](aanleverspecificatie.md) om samen de "
                      "gemeentelijke bronvelden aan dit model te koppelen. "
                      "De specificatie is los van deze pagina te gebruiken.", ""]
        if self.model == "core":
            lines += self.aggregation_example() + ["## Klassendiagram", ""]
        if self.model in draw.COLLECTIONS:
            lines += diagram_guide(self.model) + ["## Compact model", ""]
        lines += [f"![Klassendiagram: {title}](model.svg)", ""]
        if self.model == "thesauri":
            lines += ["## Onderdelen", ""] + [
                "- " + model_link(model, self.directory) for model in MODELS if model.startswith("thesauri-")
            ] + [""]
        sections = sorted(self.boxes, key=lambda s: (draw.is_reference(s), self.boxes[s]))
        lines += ["## Inhoud", "", "- [Validatieregels](#validatieregels)"]
        lines += ["- " + self.link(s) for s in sections]
        lines += ["", "## Validatieregels", "",
                  "De tabellen tonen de eisen van het volledige model. `[1]` betekent precies één, "
                  "`[0..1]` optioneel en `[1..*]` minstens één. Waarschuwingen blokkeren de ingest niet.", ""]
        if len(self.stages) > 1:
            lines += ["De kolom **Fase** vermeldt wanneer eisen worden toegevoegd. Elke volgende fase "
                      "behoudt de eerdere eisen. Volg **Ook van toepassing** voor de geërfde eigenschappen.", ""]
        body = [line for s in sections for line in self.entity(s)]
        for shape, msg in self.g.subject_objects(SH.message):
            if (shape, SH["not"], None) in self.g and shape not in self.boxes:
                self.rule((shape, SH.message, msg), draw.localname(shape), str(msg), "Verboden")
        for ps in self.g.subjects(RDF.type, SH.PropertyShape):
            for cls in self.g.objects(ps, SH.targetClass):
                self.rule((ps, SH.targetClass, cls), self.term(cls) + " · " + self.term(self.g.value(ps, SH.path)),
                          text(self.g, ps, SH.message), "Waarschuwing" if (ps, SH.severity, SH.Warning) in self.g else "Eis")
        for phase, profile in self.stages:
            path = relative(find_shapes_file(profile), self.directory)
            lines += [f"### {phase}", "", f"Profiel: [`{profile}`]({path})", ""]
            if self.rules[phase]:
                lines += ["| Onderdeel | Controle | Regel |", "| --- | --- | --- |"]
                for subject, severity, message, source in sorted(self.rules[phase]):
                    lines.append(row(subject, f"[{severity}]({relative(source, self.directory)})", message))
                lines.append("")
        lines += ["## Entiteiten en verwijzingen", ""] + body
        return "\n".join(lines).rstrip() + "\n"


def documents():
    ontology = Graph().parse(ROOT / "def/ldto.ttl")
    for model in MODELS:
        doc = Document(model, ontology)
        yield model_page(model), doc.render()
        template = delivery_template(model)
        if template.exists():
            yield doc.directory / "aanleverspecificatie.md", delivery_page(doc.g, template)
    yield DOCS / "README.md", overview()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail on missing or outdated documents")
    args = parser.parse_args()
    status = 0
    for path, content in documents():
        if args.check:
            if not draw.current(path, content):
                print(f"Outdated: {path}", file=sys.stderr)
                status = 1
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            print(f"Wrote {path}")
    return status


if __name__ == "__main__":
    sys.exit(main())
