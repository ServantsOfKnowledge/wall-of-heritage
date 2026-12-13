"""Build data/world-heritage.json: every UNESCO World Heritage place and every ASI-protected monument on Wikidata with coordinates.

    python3 tools/world_heritage.py [out]

UNESCO: items with a World Heritage Site ID (P757) or heritage designation (P1435) World Heritage Site (Q9259),
which takes in the parts of serial sites. ASI: items with an ASI monument ID (P1371). Wikidata is CC0.
Runs weekly in GitHub Actions (.github/workflows/world-heritage.yml); the sandbox it was written in can't reach Wikidata.
"""
import json, re, sys, time, urllib.error, urllib.parse, urllib.request
from datetime import date

CLOSED = set()  # QIDs to drop by hand (destroyed, or not a place to visit) that Wikidata does not mark yet
UA = {'User-Agent': 'wall-of-heritage-data/1.0 (open data project)', 'Accept': 'application/sparql-results+json'}
LISTS = {'unesco': '{ ?a wdt:P757 [] } UNION { ?a wdt:P1435 wd:Q9259 }', 'asi': '?a wdt:P1371 []'}
# Matched against the item's classes, then its name; first match wins. "Tomb" before "temple" (tomb-temples), "fort" before "palace".
KINDS = [('rockcut', r'cave|rock[- ]cut|rock art|rock shelter|petroglyph|pictograph|cliff dwelling|gumpha|guha'),
         ('tomb', r'tomb|mausoleum|maqbara|necropolis|cemetery|grave|burial|samadhi|chhatri|memorial|monument\b|cenotaph|pyramid|minaret|tower|pillar|obelisk|statue|moidam'),
         ('fort', r'fort|castle|citadel|palace|mahal|qila|kila|gadh|garh\b|durg|city wall|fortif|bastion|gate|darwaza|haveli|baradari'),
         ('sacred', r'temple|mandir|devalay|church|cathedral|basilica|chapel|mosque|masjid|dargah|idgah|shrine|stupa|vihara|chaitya|monaster|abbey|convent|synagogue|pagoda|gurdwara|math\b|kovil|koil|gudi|deul|religious|sacred|jain|buddh|shiva|vishnu'),
         ('ancient', r'archaeolog|excavat|ruin|ancient|mound|tila|tell\b|prehistor|megalith|dolmen|menhir|inscription|edict|harappa|settlement|site of'),
         ('nature', r'national park|nature|natural|forest|reserve|mountain|volcan|reef|island|glacier|desert|wetland|river|waterfall|canyon|geolog'),
         ('landscape', r'stepwell|baoli|baori|vav\b|tank|kund|pond|lake|canal|dam\b|bridge|garden|bagh|park|observator|railway|cultural landscape|terrace|mine|industrial'),
         ('town', r'town|city|village|historic (center|centre|district)|old city|street|square|quarter|building|house|station|bazaar|market|school|universit')]
OTHER = 'site'


def sparql(query, tries=6):
    for attempt in range(tries):
        try:
            body = urllib.request.urlopen(urllib.request.Request('https://query.wikidata.org/sparql', urllib.parse.urlencode({'query': query}).encode(), UA), timeout=180).read()
            return json.loads(body)['results']['bindings']
        except Exception as error:  # 429s, timeouts and resets: back off and retry
            print('retry', error, file=sys.stderr)
        time.sleep(15 * (attempt + 1))
    raise SystemExit('Wikidata did not answer')


def kind_of(*labels):
    for text in labels:
        for kind, pattern in KINDS:
            if re.search(pattern, text or '', re.I):
                return kind
    return OTHER


def main(out):
    seen = {}
    for name, where in LISTS.items():
        rows = sparql(f'''SELECT ?a ?aLabel ?coord ?countryLabel (GROUP_CONCAT(DISTINCT ?cl; separator=" | ") AS ?classes) WHERE {{
          {where} . ?a wdt:P625 ?coord . FILTER NOT EXISTS {{ ?a wdt:P576 [] }}
          OPTIONAL {{ ?a wdt:P17 ?country }} OPTIONAL {{ ?a wdt:P31 ?c . ?c rdfs:label ?cl . FILTER(LANG(?cl) = "en") }}
          SERVICE wikibase:label {{ bd:serviceParam wikibase:language "en,mul,hi,fr,es,de,it,pt,zh,ja". ?a rdfs:label ?aLabel . ?country rdfs:label ?countryLabel }}
        }} GROUP BY ?a ?aLabel ?coord ?countryLabel''')
        print(name, len(rows), 'rows', file=sys.stderr)
        for b in rows:
            point = re.match(r'Point\(([-\d.eE]+) ([-\d.eE]+)\)', b['coord']['value'])
            key = b['a']['value'].rsplit('/', 1)[1]
            label = b.get('aLabel', {}).get('value', key)
            if not point or key in CLOSED or re.fullmatch(r'Q\d+', label):
                continue
            if key in seen:  # on both lists, or a second coordinate of the same place
                if name not in seen[key][6]: seen[key][6] += ' ' + name
                continue
            # 3 decimals is about 100 m, plenty for a world map, and keeps the file small.
            seen[key] = [label, round(float(point[2]), 3), round(float(point[1]), 3), b.get('countryLabel', {}).get('value', ''), key,
                         kind_of(b.get('classes', {}).get('value', ''), label), name]
        time.sleep(2)
    n = {l: sum(l in r[6] for r in seen.values()) for l in LISTS}
    assert n['unesco'] > 800 and n['asi'] > 1500, f'only {n}: refusing to overwrite'
    json.dump({'source': 'Wikidata (CC0)', 'retrieved': date.today().isoformat(), 'count': len(seen), 'fields': ['name', 'lat', 'lon', 'country', 'wikidata', 'kind', 'list'],
               'heritage': sorted(seen.values())}, open(out, 'w'), ensure_ascii=False, separators=(',', ':'))
    print(len(seen), 'places', n)


if __name__ == '__main__':
    assert [kind_of(x) for x in ('Hindu temple', 'fort | palace', 'rock-cut architecture', 'mausoleum', 'archaeological site', 'stepwell', 'national park', 'historic district', 'thing')] == \
        ['sacred', 'fort', 'rockcut', 'tomb', 'ancient', 'landscape', 'nature', 'town', 'site']
    main(sys.argv[1] if len(sys.argv) > 1 else 'data/world-heritage.json')
