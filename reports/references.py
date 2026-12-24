import json
from pathlib import Path
import requests
url='https://api.crossref.org/works?query.title=waste%20detection%20deep%20learning%20robotic%20sorting&rows=8&select=title,DOI,author,published,container-title'
cache=Path('logs/ref.json')
if not cache.exists(): cache.write_bytes(requests.get(url,timeout=40).content)
items={m['DOI'].lower():m for m in json.loads(cache.read_bytes())['message']['items']}
refs=[]
for doi in ['10.3389/frobt.2022.1064853','10.1051/matecconf/202440610003','10.1109/icccnt56998.2023.10306479','10.1109/wvc.2019.8876924','10.1007/978-981-16-6328-4_5']:
    m=items[doi]
    authors=', '.join(a.get('family','') for a in m['author'])
    refs.append(f"- {authors} ({m['published']['date-parts'][0][0]}). [{m['title'][0]}](https://doi.org/{doi}). {m['container-title'][0]}.")
Path('RESEARCH_REFERENCES.md').write_text('# Related work\n\nRecommended base paper: LitterBot (first entry). Its TACO perception and physical sorting experiments address both halves of our question. EcoBot has no equivalent physical evidence yet. Metadata matched against Crossref.\n\n'+'\n'.join(refs),encoding='utf8')
