'use strict'
const $=id=>document.getElementById(id)
const rows=JSON.parse($('raw').textContent)
const kind=row=>row.pair.map(x=>Number(x.ok)).join('')
const grades=rows.map(row=>row.pair.map(v=>v.ok))
const labels={all:'全部','10':'退步','01':'修好','00':'两版未过','11':'两版都过'}
const make=(name,value='',style='')=>{const n=document.createElement(name);n.textContent=value;n.className=style;return n}
const button=(text,fn)=>{const b=make('button',text);b.type='button';b.onclick=fn;return b}
let pool=[],pos=0
const tab=new Map()
for(const f of ['10','01','00','11','all']){
 const picks=rows.filter(r=>f==='all'||kind(r)===f)
 const b=button(labels[f]+' '+picks.length,()=>choose(f))
 $('filters').append(b);tab.set(f,b)
}
function choose(f){
 for(const [code,b] of tab)b.setAttribute('aria-pressed',String(f===code))
 pool=rows.map((row,i)=>({row,i})).filter(({row})=>f==='all'||kind(row)===f)
 const questions=new Map(pool.map(({row:r})=>[r.id,r.text]))
 $('which').replaceChildren(...[...questions].map(([id,q])=>new Option(id+'　'+q,id)))
 display(0)
}
function display(n){
 pos=(n+pool.length)%pool.length
 const {row:r,i}=pool[pos]
 $('which').value=r.id
 const cases=pool.filter(x=>x.row.id===r.id)
 $('heat').replaceChildren(...cases.map(x=>new Option(String(x.row.temp),String(x.row.temp))))
 $('heat').value=String(r.temp)
 $('loc').textContent=(pos+1)+' / '+pool.length
 const question=make('div','','question swap')
 question.append(make('small','案例 '+r.id+'　/　'+r.group+'　/　原判'+labels[kind(r)]),make('h3',r.text),make('p','预期　'+r.route+' · '+r.check))
 const pair=make('div','','pair swap')
 r.pair.forEach((x,j)=>{
  const name=j?'B　改写版':'A　原版'
  const part=make('article'),head=make('div','','verdict'),filter=make('div','','filter')
  head.append(make('strong',name),make('strong',x.ok?'原判通过':'原判未过',x.ok?'yes':'no'))
  filter.append(make('small','我的判断'))
  for(const val of [true,false]){
   const tag=val?'通过':'未过'
   const b=button(tag,()=>{grades[i][j]=val;refresh()})
   b.className=val?'yes':'no'
   b.setAttribute('aria-label',name+'改判为'+tag)
   filter.append(b)
  }
  part.append(head,make('blockquote',x.answer),make('p','原评注（含同题其他温度）　'+x.note),filter);pair.append(part)
 })
 $('story').replaceChildren(question,pair);refresh()
}
function refresh(){
 const count=j=>grades.filter(g=>g[j]).length
 const changed=grades.reduce((n,g,i)=>n+g.filter((v,j)=>v!==rows[i].pair[j].ok).length,0)
 $('score').textContent='你的复核　A '+count(0)+'/60　 B '+count(1)+'/60　 改判 '+changed+' 条'
 $('reset').disabled=!changed
 document.querySelectorAll('article').forEach((el,j)=>el.querySelectorAll('button').forEach((b,k)=>b.setAttribute('aria-pressed',String(grades[pool[pos].i][j]===(k===0)))))
}
$('which').onchange=()=>{
 const same=x=>x.row.id===$('which').value
 const exact=pool.findIndex(x=>same(x)&&String(x.row.temp)===$('heat').value)
 display(exact===-1?pool.findIndex(same):exact)
}
$('heat').onchange=$('which').onchange
$('prev').onclick=()=>display(pos-1)
$('next').onclick=()=>display(pos+1)
$('reset').onclick=()=>{
 if(!confirm('清除本次全部改判，恢复 120 条原始评定？'))return
 rows.forEach((r,i)=>grades[i]=r.pair.map(x=>x.ok));refresh()
}
$('save').onclick=()=>{
 const records=[['编号','温度','场景','顾客问题','预期动作','业务要求','版本','生成原话','原格式和动作匹配','原评','我的复核','同题评注']]
 const grade=b=>b?'通过':'未过'
 rows.forEach((r,i)=>r.pair.forEach((x,j)=>records.push([r.id,r.temp,r.group,r.text,r.route,r.check,j?'B':'A',x.answer,grade(x.route),grade(x.ok),grade(grades[i][j]),x.note])))
 const quote=s=>'"'+String(s).replace(/^\s*[=+\-@]/,s=>"'"+s).replaceAll('"','""')+'"'
 const csv='\ufeff'+records.map(line=>line.map(quote).join(',')).join('\r\n')
 const href=URL.createObjectURL(new Blob([csv],{type:'text/csv;charset=utf-8'}))
 const a=document.createElement('a');a.href=href;a.download='河岸冲印店-客服复核120条.csv'
 document.body.append(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(href),30000)
}
choose('10')
display(pool.findIndex(x=>x.row.id==='29'))
