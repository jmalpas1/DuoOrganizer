"""Read-only planner for IconShuffle. No device writes in this module."""
import argparse, collections, copy, json, pathlib, re, sys, tomllib, unicodedata
ROOT = pathlib.Path(__file__).resolve().parent
STANDALONE = {'com.apple.Preferences','com.apple.camera','com.apple.mobileslideshow','com.apple.AppStore'}
ID_RULES = {'com.apple.Passbook':'Banking & Finance', 'com.apple.mobilecal':'Work & Productivity', 'org.toshi.distribution':'Investing & Trading', 'com.niko.PocketWidgetsApp':'Utilities & Creative'}
# Explicit aliases for labels that are sometimes truncated. Never guess unknown apps.
def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKC',s).casefold() if c.isalnum() or c=='+')

def rules():
    data=json.loads((ROOT/'categories.json').read_text(encoding='utf-8'))
    index={}
    for cat, names in data.items():
        for name in names.split('|'):
            k=norm(name)
            if k in index and index[k]!=cat: raise ValueError('Conflicting alias: '+name)
            index[k]=cat
    return data,index

def toml(v):
    if isinstance(v,str): return json.dumps(v,ensure_ascii=False)
    if isinstance(v,bool): return 'true' if v else 'false'
    if isinstance(v,(int,float)): return str(v)
    if isinstance(v,list): return '['+', '.join(map(toml,v))+']'
    if isinstance(v,dict): return '{ '+', '.join(json.dumps(k)+' = '+toml(x) for k,x in v.items())+' }'
    raise ValueError('Unsupported TOML value: '+type(v).__name__)

def serialize(doc):
    out=['# DuoOrganizer draft. Validate with IconShuffle before writing.','[pull]']
    out += [json.dumps(k)+' = '+toml(v) for k,v in doc['pull'].items()]
    out += ['','[dock]','items = '+toml(doc['dock']['items'])]
    for page in doc['pages']:
        out += ['','[[pages]]','items = [']+['  '+toml(x)+',' for x in page['items']]+[']']
    return '\n'.join(out)+'\n'

def plan(doc,inventory):
    data,index=rules()
    if set(doc)!={'pull','dock','pages'} or set(doc['dock'])!={'items'} or any(set(p)!={'items'} for p in doc['pages']):
        raise ValueError('Unexpected layout schema; refusing to guess.')
    if not isinstance(inventory.get('apps'),list): raise ValueError('Invalid inventory schema.')
    records=inventory['apps']; by_id={}; by_name=collections.defaultdict(list)
    for app in records:
        if not isinstance(app.get('id'),str) or not isinstance(app.get('name'),str): continue
        by_id[app['id']]=app; by_name[norm(app['name'])].append(app)
    groups={cat:[] for cat in data}; unmapped=[]; used=set(); removed=object()
    def resolve(item):
        if not isinstance(item,str): return None
        if item in by_id: return by_id[item]
        hits=by_name[norm(item)]
        return hits[0] if len(hits)==1 else None
    def classify(item):
        app=resolve(item)
        if not app:
            if isinstance(item,str): unmapped.append(item+' (unresolved)')
            return False
        bid=app['id']; name=app['name']
        if app.get('type') is not None and str(app['type']).casefold() not in ('app','user','system'):
            unmapped.append(name+' ['+bid+'] (unsupported app type)'); return False
        if bid in STANDALONE: return False
        cat=ID_RULES.get(bid) or index.get(norm(name))
        if cat is None:
            unmapped.append(name+' ['+bid+']'); return False
        if bid in used: raise ValueError('Duplicate app identity: '+bid)
        used.add(bid); groups[cat].append((name,bid)); return True
    def visit(item):
        if isinstance(item,str): return removed if classify(item) else item
        if isinstance(item,dict) and item.get('type')=='folder':
            folder=copy.deepcopy(item)
            if 'pages' in folder and 'items' not in folder:
                folder['pages']=[[x for x in page if not classify(x)] for page in folder['pages']]
                folder['pages']=[p for p in folder['pages'] if p]
                return folder if folder['pages'] else removed
            if 'items' in folder and 'pages' not in folder:
                folder['items']=[x for x in folder['items'] if not classify(x)]
                return folder if folder['items'] else removed
            raise ValueError('Unexpected folder schema.')
        # Widgets, web apps, clips, and any opaque items stay unchanged.
        return copy.deepcopy(item)
    pages=[[visit(x) for x in p['items']] for p in doc['pages']]
    folders=[]
    for cat, members in groups.items():
        members.sort(key=lambda x:(x[0].casefold(),x[1]))
        if not members: continue
        ids=[bid for _,bid in members]
        folders.append({'type':'folder','name':cat,'pages':[ids[i:i+9] for i in range(0,len(ids),9)]})
    pending=iter(folders)
    # Fill only slots vacated by moved apps. Never increase original page item count.
    for p in pages:
        for i,x in enumerate(p):
            if x is removed: p[i]=next(pending,removed)
    extra=list(pending)
    pages=[[x for x in p if x is not removed] for p in pages]
    pages=[p for p in pages if p]
    pages += [extra[i:i+18] for i in range(0,len(extra),18)]
    # For this known geometry, compact the remaining icons while keeping widget stacks
    # on their original first page. Otherwise retain the conservative existing placement.
    widgets=[x for p in doc['pages'] for x in p['items'] if isinstance(x,dict) and x.get('type')=='widget']
    if (not unmapped and len(widgets)==2 and doc['pages'][0]['items'][:2]==widgets
            and 2 < len(doc['pages'][0]['items']) <= 18
            and all(isinstance(x,str) or (isinstance(x,dict) and x.get('type') in ('widget','webclip','folder')) for p in pages for x in p)):
        # Do not assume widget sizes. Reuse only the ordinary slots already
        # occupied on the first page; subsequent widget-free pages allow 24 cells.
        remaining=[x for p in pages for x in p if x not in widgets]
        standalone=[x for x in remaining if isinstance(x,str) and x in STANDALONE]
        category_folders=[x for x in remaining if isinstance(x,dict) and x.get('type')=='folder']
        others=[x for x in remaining if x not in standalone and x not in category_folders]
        ordered=standalone+category_folders+others
        capacity=len(doc['pages'][0]['items'])-2
        pages=[widgets+ordered[:capacity]]+[ordered[i:i+24] for i in range(capacity,len(ordered),24)]
    draft={'pull':copy.deepcopy(doc['pull']),'dock':copy.deepcopy(doc['dock']),'pages':[{'items':p} for p in pages]}
    # Verify every app token or opaque item still occurs once per original occurrence.
    def flatten(d):
        def expand(x):
            if isinstance(x,dict) and x.get('type')=='folder':
                for p in x.get('pages',[x.get('items',[])]):
                    for y in p: yield from expand(y)
            elif isinstance(x,str):
                a=resolve(x); yield ('app',a['id'] if a else x)
            else: yield ('opaque',json.dumps(x,sort_keys=True,ensure_ascii=False))
        for p in [d['dock'],*d['pages']]:
            for x in p['items']: yield from expand(x)
    if collections.Counter(flatten(doc))!=collections.Counter(flatten(draft)):
        raise ValueError('Inventory conservation check failed. No draft written.')
    return draft,groups,unmapped

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('layout',type=pathlib.Path);parser.add_argument('inventory',type=pathlib.Path);parser.add_argument('output',type=pathlib.Path)
    args=parser.parse_args()
    if args.output.exists(): raise SystemExit('Output already exists; refusing to overwrite.')
    doc=tomllib.loads(args.layout.read_text(encoding='utf-8-sig')); inv=json.loads(args.inventory.read_text(encoding='utf-8-sig'))
    draft,groups,unknown=plan(doc,inv)
    if not any(groups.values()): raise SystemExit('No apps classified. Stopping before writing a draft; review the inventory schema and rules.')
    content=serialize(draft)
    if tomllib.loads(content)!=draft: raise ValueError('TOML roundtrip failed')
    args.output.write_text(content,encoding='utf-8')
    report=['DUOORGANIZER PREVIEW — NOTHING WRITTEN TO PHONE','',f'Classified {sum(map(len,groups.values()))} apps into {sum(bool(x) for x in groups.values())} folders.',f'Pages: {len(doc["pages"])} -> {len(draft["pages"])}. Dock unchanged.','']
    for cat,members in groups.items():
        report += [f'{cat} ({len(members)})']+['  '+(n.strip() or ('Pocket Widgets (unlabeled)' if bid=='com.niko.PocketWidgetsApp' else bid)) for n,bid in members]+['']
    report += ['Unclassified (left in current layout; review if desired):']+sorted(set(unknown))
    report += ['','Widgets and other special items retained, but iOS may reflow their placement.','App Library-only apps are not added. Existing folders with unclassified apps may remain.']
    text='\n'.join(report)+'\n'; args.output.with_suffix('.txt').write_text(text,encoding='utf-8'); print(text)
if __name__=='__main__': main()
