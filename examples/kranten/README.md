# EN: RDF RAZU Digitized Newspaper Collection

These example files contain actual RDF metadata as used in the RAZU Digitized Newspaper Collection, the first collection that was preserved and make available using the RAZU e-depot.

# NL: Voorbeeld-RDF RAZU Gedigitaliseerde Krantencollectie

Deze voorbeeldbestanden bevatten daadwerkelijke RDF-metadata zoals gebruikt in de RAZU Gedigitaliseerde Krantencollectie, de eerste collectie die is behouden en beschikbaar is gemaakt via het RAZU e-depot.

## Validatie in drie fasen

De vier JSON-LD-bestanden zijn losse voorbeelden. `3_bestand.meta.json` hoort bij
een andere aflevering dan `2_issue.meta.json`. De [pilot](pilot/) combineert
de eerste drie records met fictieve metadata voor vier pagina's van de aflevering
van 4 mei 1882. De oorspronkelijke JSON-LD is niet gewijzigd.

Voer dit uit vanuit de projectmap:

```bash
# A: één zelfstandig record
python scripts/validate.py examples/kranten/2_issue.meta.json newspapers

# B: alle records van de proefcollectie, zonder thesauri
python scripts/validate.py examples/kranten/pilot/records.ttl newspapers-collectie

# C: dezelfde records met afzonderlijk aangeleverde thesaurusgegevens
python scripts/validate.py examples/kranten/pilot/records.ttl newspapers-integraal \
  --thesauri examples/kranten/pilot/thesauri.ttl

# A, B en C achter elkaar, inclusief rapporten in een nieuwe map
python scripts/validate.py examples/kranten/pilot/records.ttl newspapers --stages \
  --thesauri examples/kranten/pilot/thesauri.ttl --report-dir rapport-kranten
```

In de pilot is `records.ttl` één bronbestand. Bij een echte levering vervang je
dit pad door een map met losse records. Gebruik daarvoor **niet** de hele map
`examples/kranten`: die bevat ook de losse voorbeelden en thesaurusgegevens.
Met `--stages` valideert fase A elk bestand afzonderlijk. Pas daarna voegt
de validator de grafen samen met per bestand gescheiden blank nodes.
Zonder `--thesauri` stopt `--stages` na B.

Het [compacte krantenmodel](../../docs/kranten/model.svg) toont de hele
collectie zonder de interne structuur van de thesauri. De diagrammen
hieronder volgen juist de afzonderlijke validatiefasen.

| Profiel | Aanvullende controles | Diagram |
| --- | --- | --- |
| `newspapers` | [Lokale structuur](../../shacl/collections/newspapers/model.ttl), waaronder jaargang, beperkingen en posities | [A](../../docs/kranten/bestand.svg) |
| `newspapers-collectie` | [Interne relaties](../../shacl/collections/newspapers/relaties.ttl), waaronder de reeks `1..numberOfPages` per aflevering | [B](../../docs/kranten/collectie.svg) |
| `newspapers-integraal` | [Externe verwijzingen](../../shacl/collections/newspapers/koppelingen.ttl), waaronder SKOS-lijsten en de collecties Auteursrecht en Openbaarheid | [C](../../docs/kranten/integraal.svg) |

**Voorlopige herkenning van bestanden:** fase B telt XML met een `ldto:naam`
op `.alto.xml` als ALTO. Voor afbeeldingen telt een niet-XML-bestand met
`.jpg`, `.jpeg`, `.jp2`, `.tif`, `.tiff` of `.png`. Fase C vergelijkt de extensie
met `skos:notation` van het formaat (`jpeg` wordt `jpg`, `tiff` wordt `tif`).
Dit valideert de metadata, niet de inhoud van het bestand.

[De thesaurusselectie](pilot/thesauri.ttl) is gebaseerd op
[RAZU thesauri, versie f0d5240](https://github.com/Regionaal-Archief-Zuid-Utrecht/thesauri/tree/f0d5240/rdf).
De selectie bevat alleen de benodigde gegevens, niet alle leden van de
collecties. Gebruik bij ingest de beheerde thesaurusversies, niet dit fragment.
