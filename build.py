from score import score,summary,HERE
import json
rows=score()
assert summary(rows)=={'n':60,'route':[39,42],'content':[23,25],'changes':{'11':11,'00':23,'01':14,'10':12}}
page=(HERE/'report.html').read_text(encoding='utf8')
for flag,value in [('STYLE',(HERE/'view.css').read_text(encoding='utf8')),('APP',(HERE/'view.js').read_text(encoding='utf8')),('ROWS',json.dumps(rows,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c'))]:
    assert '</script' not in value.lower()
    assert page.count('/*'+flag+'*/')==1
    page=page.replace('/*'+flag+'*/',value)
(HERE/'index.html').write_text(page,encoding='utf8',newline='\n')
print('Built',len(page.encode('utf8')),'bytes')
