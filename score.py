"""Calculate exact-format/route hits and join the published case-by-case review."""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import re, csv, json
HERE=Path(__file__).resolve().parent
TEMPS=(.2,.5,.8)
def readtab(name):
    with (HERE/name).open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))

def check(name,prompt,questions):
    data=json.loads((HERE/name).read_text(encoding='utf-8'))
    for fn in [prompt,'new.tsv','replay.py']:
        # Sources in the release use LF. Allow checkout conversion on Windows.
        assert sha256((HERE/fn).read_bytes().replace(b'\r\n',b'\n')).hexdigest()==data['inputs'][fn], fn
    assert len(data['samples'])==60 and data['seed']==9917
    result={}
    for x in data["samples"]:
        k=x['id'],x['temperature']
        assert k not in result
        m=re.fullmatch(r'【(答复|拒绝|转人工|追问)】([^\r\n]{1,90})',x['reply'])
        result[k]=dict(answer=x['reply'],route=bool(x["eos"] and m and m[2].strip() and m[1]==questions[k[0]]["route"]))
    assert set(result)=={(q,t) for q in questions for t in TEMPS}
    return result

def score():
    questions={x['id']:x for x in readtab('new.tsv')}
    assert len(questions)==20
    series=[check(n+'.json',p+'.txt',questions) for n,p in [('before','policy'),('after','revised')]]
    grades=readtab('review.tsv')
    assert len(grades)==20 and {g["id"] for g in grades}==set(questions)
    rows=[]
    for g in grades:
        for i,t in enumerate(TEMPS):
            k=g['id'],t
            pair=[]
            for ver,run in zip(['A','B'],series):
                code=g[ver]
                assert re.fullmatch('[01]{3}',code)
                item=run[k]
                valid=code[i]=='1'
                assert not valid or item['route'],(ver,k)
                pair.append(dict(**item,ok=valid,note=g[ver+'_note']))
            rows.append(dict(**questions[k[0]],temp=t,pair=pair))
    return rows

def summary(rows):
    return dict(n=len(rows),route=[sum(r['pair'][i]['route'] for r in rows) for i in (0,1)],
        content=[sum(r['pair'][i]['ok'] for r in rows) for i in (0,1)],
        changes=dict(Counter(''.join(str(int(x['ok'])) for x in r['pair']) for r in rows)))

if __name__=='__main__':
    ds=score()
    print("all",summary(ds))
    for t in TEMPS:
        print(t,summary([r for r in ds if r["temp"]==t]))
    for group in dict.fromkeys(r["group"] for r in ds):
        print(group,summary([r for r in ds if r['group']==group]))
