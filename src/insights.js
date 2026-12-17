'use strict';
// All displayed decisions and scores come from the running engine or validated public files.
const inputNames={en:'English',hi:'हिन्दी',mr:'मराठी',hinglish:'Hinglish'};
const guide=id=>data.cards.find(c=>c.id===id);
const decision=id=>guide(id)?.[lang][0]||t('No clear match','स्पष्ट मिलान नहीं','स्पष्ट जुळणी नाही');
let topic='tower', sampleLanguage='mr', stageIndex=2;
const pct=(value,total)=>(100*value/total).toFixed(1)+'%';
function scoreRow(pair,i,group){
 const [id,value]=pair, doc=guide(id), row=el('details',undefined,'rank');
 row.name=group;
 const line=el('summary'), title=el('span',doc[lang][0]), number=el('strong',value.toFixed(3));
 const track=el('progress');track.max=1;track.value=Math.min(1,Math.abs(value));
 track.setAttribute('aria-hidden','true');
 if(value<0)track.className='negative';
 line.append(el('span',String(i+1),'place'),title,number,track);
 const body=el('div',undefined,'explain'),text=el('p',doc.text);
 text.lang='en';
 body.append(text,link(doc.source,doc.url));
 row.append(line,body);
 return row;
}
function compare(res,metrics,demo){
 const area=el('div'),grid=el('div',undefined,'comparison');
 if(res.param2){
  const quick=el('div',undefined,'quick');
  for(const [name,id] of [[t('Keywords','शब्द','शब्द'),res.keyword_id],['Param 2',res.result]]){
   const result=el('div');result.append(el('span',name,'sub'),el('strong',decision(id)));quick.append(result);
  }
  area.append(quick);
 }
 for(const k of ['keyword','param2']){
  const scores=res[k],semantic=k==='param2';
  if(!scores)continue;
  const panel=el('article',undefined,'method '+k), selected=semantic?res.result:res.keyword_id;
  const heading=semantic?'Param 2 · Cosine':t('Keywords · Jaccard','शब्द · Jaccard','शब्द · Jaccard');
  panel.append(el('div',heading,'tag'),el('h3',decision(selected),'outcome'));
  const gate=metrics[k].gate;
  let info=t('Minimum score ','न्यूनतम स्कोर ','किमान गुण ')+gate[0]+t('  ·  Lead ','  ·  अंतर ','  ·  फरक ')+gate[1];
  if(!semantic&&scores[0][1]===0)info=t('Zero words shared with any guide','किसी गाइड से कोई शब्द नहीं मिला','एकाही मार्गदर्शकाशी शब्द जुळला नाही');
  panel.append(el('p',info,'sub'));
  for(const [i,pair] of scores.entries()) panel.append(scoreRow(pair,i,(demo?'demo-':'live-')+k));
  grid.append(panel);
 }
 area.append(el('p',t('Select a bar to read its English source summary. Scores measure similarity, never the likelihood of fraud.','अंग्रेज़ी सारांश के लिए पट्टी चुनें। स्कोर समानता बताता है, धोखाधड़ी की संभावना नहीं।','इंग्रजी सारांशासाठी पट्टी निवडा. गुण साम्य दाखवतात, फसवणुकीची शक्यता नाही.'),'hint'),grid);
 return area;
}
function choices(label,items,current,select){
 const set=el('div',undefined,'choices');set.setAttribute('role','group');set.setAttribute('aria-label',label);
 for(const [id,name] of items){
  const b=el('button',name);b.setAttribute('aria-pressed',String(id===current));
  b.onclick=()=>{select(id);for(const child of set.children)child.setAttribute('aria-pressed',String(child===b));};
  set.append(b);
 }
 return set;
}
function showLab(){
 const root=$('lab'),report=data.report;
 root.replaceChildren();
 const samples=report?.examples.filter(x=>x.param2&&x.expected!=='none')||[];
 if(!samples.length){
  root.append(el('p','Full demo scores unavailable. Run py -3 main.py capture, then restart the app.','box'));return;
 }
 const topics=[...new Set(samples.map(x=>x.expected))].filter(id=>Object.keys(inputNames).every(l=>samples.some(x=>x.lang===l&&x.expected===id)));
 if(!topics.length){root.append(el('p','Incomplete public examples. Refresh the demo data.'));return}
 if(!topics.includes(topic))topic=topics[0];
 const controls=el('div',undefined,'box picker'), output=el('div');
 const sample=el('blockquote'), note=el('p',undefined,'sub');
 sample.setAttribute('aria-live','polite');
 function render(){
  const x=samples.find(r=>r.expected===topic&&r.lang===sampleLanguage);
  sample.lang=x.lang==='hinglish'?'hi-Latn':x.lang;sample.textContent=x.text;
  note.textContent=t('Demo captured ','सहेजा गया ','जतन केले ')+report.captured.slice(0,10)+t(' · No API call when switching examples',' · उदाहरण बदलने पर API कॉल नहीं',' · उदाहरण बदलताना API कॉल नाही');
  output.replaceChildren(compare(x,report.metrics,true));
  const doc=guide(x.result);
  if(doc){
   const action=el('aside',undefined,'box action');
   action.append(el('div',t('Suggested guidance','सुझाई गई सलाह','सुचवलेला सल्ला'),'tag'),el('h2',doc[lang][0]),el('p',doc[lang][1]),link(doc.source,doc.url));
   output.append(action);
  }
 }
 controls.append(choices('Scenario',topics.map(id=>[id,decision(id)]),topic,id=>{topic=id;render()}),
  choices('Input language',Object.entries(inputNames),sampleLanguage,id=>{sampleLanguage=id;render()}),sample,note);
 root.append(controls,output);render();
}
function showFlow(){
 const dims=data.report?.metrics.param2.dimension||data.metrics.param2?.dimension;
 const stages=[
  [t('Input','विवरण','मजकूर'),'Describe a fictional request in English, Hindi, Marathi or Hinglish.'],
  [t('Privacy masking','निजता','गोपनीयता'),'Numbers, links and common handles are masked. Remove names yourself. Only a second, explicit confirmation sends the reviewed text.'],
  ['Param 2','The local backend sends the confirmed description to BharatGen param2-embedding. The key stays on the server.'],
  [dims?dims.toLocaleString('en-US')+' dimensions':'Embedding','The model represents the text as a numeric vector. The app checks the dimension and normalizes it to unit length.'],
  [t('Cosine similarity','कोसाइन समानता','कोसाइन साम्य'),'A dot product with each normalized English guide vector measures topic similarity. No second model ranks the results.'],
  [t('Relevant advisory','संबंधित चेतावनी','संबंधित सूचना'),'Choose the highest score only if it clears the score and lead rules. Ties and weak matches return no clear match.'],
  [t('Localized guidance','अपनी भाषा में सलाह','स्थानिक भाषेत सल्ला'),'Display a prewritten action in the chosen language and a link to the original authority.']
 ];
 const root=$('flow'),explanation=el('p',stages[stageIndex][1],'flowText');
 explanation.setAttribute('role','status');explanation.lang='en';
 root.replaceChildren(choices('Retrieval pipeline',stages.map(([title],i)=>[i,title]),stageIndex,i=>{stageIndex=i;explanation.textContent=stages[i][1]}),explanation);
}
function results(){
 const root=$('metrics'),report=data.report,metrics=report?.metrics||data.metrics;
 root.replaceChildren();
 const chart=el('div',undefined,'collection');
 for(const k of ['keyword','param2']){
  const m=metrics[k], panel=el('article',undefined,'box metric '+k);
  panel.append(el('div',k==='keyword'?'Keyword overlap':'Param 2 Embedding','tag'));
  if(m){
   panel.append(el('h2',pct(m.correct,m.n),'stat'),el('strong',m.correct+' / '+m.n+' correct decisions'),
     el('p',m.hits+'/'+m.known+' relevant guides found'),
     el('p',m.rejected+'/'+m.outside+' correct rejections'),
     el('p',m.wrong_guides+' wrong guides · '+m.abstained+' abstentions'));
  }else panel.append(el('p','Verified results unavailable.'));
  chart.append(panel);
 }
 root.append(chart);
 if(!report)return;
 const {keyword:k,param2:p}=metrics;
 $('scope').textContent='Param 2 scored '+pct(p.correct,p.n)+' on '+p.n+' held-out synthetic retrieval cases. This measures how often it selected the right guide or declined an unrelated request. It cannot establish real-world fraud detection accuracy.';
 const zero=report.examples.filter(x=>['hi','mr'].includes(x.lang)&&x.expected!=='none'
  &&x.keyword.length===data.cards.length&&x.keyword.every(([,score])=>score===0));
 if(zero.length){
  const banner=el('article',undefined,'crossResult');
  const caption=el('div'), hits=zero.filter(x=>x.correct).length;
  const counts=['hi','mr'].map(code=>zero.filter(x=>x.lang===code).length);
  caption.append(el('h2','Hindi and Marathi · Zero keyword overlap'),
   el('p',counts[0]+' Hindi and '+counts[1]+' Marathi descriptions shared no keywords with any English guide. Param 2 retrieved the right guide for '+hits+' of them.'));
  banner.append(el('strong',hits+'/'+zero.length),caption);
  root.prepend(banner);
 }
 const gain=(a,b)=>{const delta=100*(a.correct/a.n-b.correct/b.n);return (delta>0?'+':'')+delta.toFixed(1)+' pp'};
 const byLanguage=el('article',undefined,'box methods');
 byLanguage.append(el('div','Held-out decisions · '+p.utc.slice(0,10),'tag'),el('h2','Accuracy by language'),
  el('p','Overall change with Param 2 was '+gain(p,k)+'. Changes are in percentage points (pp).'));
 for(const [key,m] of Object.entries(p.languages)){
  const base=k.languages[key],section=el('div',undefined,'languageRow'),top=el('div',undefined,'bar');
  top.append(el('strong',inputNames[key]),el('strong',gain(m,base),'badge'));section.append(top);
  for(const [label,v] of [['Keyword',base],['Param 2',m]]){
   const row=el('div',undefined,'languageBar '+(v===m?'param2':'keyword')),bar=el('progress');
   bar.max=v.n;bar.value=v.correct;bar.setAttribute('aria-hidden','true');
   row.append(el('span',label),bar,el('span',v.correct+'/'+v.n+' · '+pct(v.correct,v.n)));section.append(row);
  }
  section.append(el('p','Guide hits '+base.hits+' → '+m.hits+' of '+m.known+' · Correct rejections '+base.rejected+' → '+m.rejected+' of '+m.outside,'sub'));
  byLanguage.append(section);
 }
 root.append(byLanguage);
 const errors=report.examples.filter(x=>!x.correct);
 root.append(el('h2','Where Param 2 missed ('+errors.length+')','errorTitle'));
 const failures=el('div',undefined,'collection');
 const label=id=>guide(id)?.en[0]||'No clear match';
 for(const r of errors){
  const panel=el('article',undefined,'box failure'), quote=el('blockquote',r.text);
  quote.lang=r.lang==='hinglish'?'hi-Latn':r.lang;
  const reason=r.expected==='none'?'False match':r.predicted==='none'?'Missed warning':'Different topic';
  panel.append(el('div',reason+' · '+inputNames[r.lang],'tag'),quote,el('p','Expected — '+label(r.expected)),
    el('p','Returned — '+label(r.predicted)),el('p','Keyword — '+label(r.keyword_id),'sub'));
  const why=el('p',label(r.first)+' scored '+r.similarity.toFixed(3)+', ahead of '+label(r.runner_up)+' by '+r.gap.toFixed(3)+'. The score floor was '+p.gate[0]+'.');
  panel.append(why);
  if(r.expected==='none'&&r.first==='receive')panel.append(el('strong','The shopper was paying at a counter. The advisory covers someone asking for a PIN to receive money. QR terminology occurs in both.'));
  if(r.expected==='relative'&&r.first==='parcel')panel.append(el('strong','Both warnings involve police impersonation. The demand was for a family member’s release. Neither guide reached the threshold.'));
  failures.append(panel);
 }
 root.append(failures);
}
