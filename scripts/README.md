# Een eigen levering valideren

Voer de opdrachten uit vanuit de hoofdmap van de repository. Zie de
[installatie](../README.md#installatie), de [voorbeelden](../README.md#rdf-valideren) en het
[overzicht van de validatieprofielen](../docs/README.md#valideren-in-drie-stappen).

De [validator](validate.py) gebruikt standaard `core`. Een map wordt
recursief gelezen (`.ttl`, `.meta.json`, `.jsonld`). Standaard wordt ieder bestand
apart gevalideerd. `--merge` controleert de samengevoegde graaf. Blank nodes
blijven per bronbestand gescheiden. De graaf moet in het geheugen passen.

```bash
python scripts/validate.py collectie/ kranten-collectie --merge
python scripts/validate.py collectie/ kranten --stages --thesauri thesauri/ --report-dir run-1
python scripts/validate.py collectie/ kranten --stages --thesauri thesauri/ \
  --reference-manifest run-1/manifest.json --report-dir run-2
```

## Validatiefasen en thesauri

`--stages` gebruikt het basisprofiel (`kranten` of `bouwdossiers`), daarna `-collectie` en, met `--thesauri`, `-integraal`. Bij een fout worden de volgende fasen overgeslagen.

`--thesauri` accepteert een bestand of map en mag herhaald worden. Lever de benodigde thesauri apart aan. De validator controleert ze eerst met de thesaurusmodules van het gekozen integraalprofiel, niet met alle modules van `thesauri`. De RDF-bestanden van de collectie mogen geen `skos:inScheme` of `skos:member` aanleveren of beschrijvingen van beheerde begrippen aanvullen. Een vooraf samengevoegde graaf zonder `--thesauri` biedt deze broncontrole niet. De oude optie `--references` blijft als alias werken.

## Rapporten en reproduceerbaarheid

`--report-dir` maakt een nieuwe map buiten de invoermappen met per controle een SHACL-rapport in Turtle en één `manifest.json` met de profielen, statussen, inferentie, softwareversies en SHA-256-hashes van de validator, shapes en gelezen invoer. Bewaar de invoer zelf apart. `--reference-manifest` vereist dezelfde referentiebestanden als in een eerdere run (byte voor byte, ongeacht locatie).

Exitcode `0` betekent conform, `1` een afgekeurde validatie en `2` een invoer- of uitvoeringsfout.

## Overige opties

| Optie | Gebruik |
| --- | --- |
| `--summary`, `--verbose` | Groepeer identieke resultaten of toon het volledige pySHACL-rapport. |
| `--no-warnings` | Verberg waarschuwingen. Alleen `sh:Violation` blokkeert de ingest. |
| `--format turtle` | Kies het RDF-formaat expliciet bij een afwijkende extensie. |
| `--check-resolvable` | Controleer externe URI’s via het netwerk. Bij bouwdossiers worden naamverwijzingen en URI’s voor `ldto:dekkingInRuimte` op dossierniveau overgeslagen. |
| `--ignore-pattern` | Sla bepaalde URI’s bij de netwerkcontrole over. Deze optie mag je herhalen. |

Zie ook `python scripts/validate.py --help`.
