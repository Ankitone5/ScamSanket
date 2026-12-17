'use strict';
const $ = id => document.getElementById(id);
const langs=['en','hi','mr'];
let lang='en', data, route=0, ready=false, sequence=0, last=null;
const t=(...a)=>a[langs.indexOf(lang)];
const checkMode=live=>live
 ?t('Live Param 2','लाइव Param 2','थेट Param 2')
 :t('Offline Keyword','ऑफ़लाइन कीवर्ड','ऑफलाइन कीवर्ड');
const labels={
 navCheck:['Check','जाँच करें','तपासा'],navGuides:['Guides','चेतावनियाँ','मार्गदर्शक'],navResults:['Evidence','नतीजे','निकाल'],
 urgentText:['Lost money to fraud? Call 1930 now and notify your bank immediately.','धोखाधड़ी में पैसे गए? अभी 1930 पर कॉल करें और तुरंत बैंक को बताएँ।','फसवणुकीत पैसे गेले? लगेच 1930 वर कॉल करा आणि बँकेला त्वरित कळवा.'],
 kicker:['Recognise the warning signs, in your own language.','अपनी भाषा में खतरे के संकेत पहचानें।','धोक्याचे संकेत तुमच्या भाषेत ओळखा.'],
 navWhy:['Why Param 2?','Param 2 क्यों?','Param 2 का?'],
 whyTag:['Recorded Demonstration','रिकॉर्ड किया गया डेमो','जतन केलेले प्रात्यक्षिक'],
 whyTitle:['Why Param 2?','Param 2 क्यों?','Param 2 का?'],
 whyLead:['Change the language of the same situation. See what happens when the English guides share no words with it.','एक ही घटना की भाषा बदलें। देखें कि अंग्रेज़ी गाइड से शब्द न मिलने पर भी क्या होता है।','एकाच प्रसंगाची भाषा बदला. इंग्रजी मार्गदर्शकाशी शब्द जुळत नसतानाही काय होते ते पाहा.'],
 seeFlow:['Explore the retrieval pipeline ↓','जाँच के चरण देखें ↓','तपासणीचे टप्पे पाहा ↓'],
 flowTitle:['How a live check works','लाइव जाँच कैसे होती है','थेट तपासणी कशी होते'],
 title:['What did they ask you to do?','आपसे क्या करने को कहा गया?','तुम्हाला काय करायला सांगितले?'],
 lead:['Describe a suspicious call or message in your own words. Compare it with warnings from Indian authorities.','संदिग्ध कॉल या संदेश अपने शब्दों में लिखें। भारतीय संस्थाओं की चेतावनियों से मिलान करें।','संशयास्पद कॉल किंवा संदेश तुमच्या शब्दांत लिहा. भारतीय संस्थांच्या सूचनांशी तुलना करा.'],
 queryLabel:['Describe the request','क्या माँगा गया?','काय मागितले?'],try:['Try an example','उदाहरण चुनें','उदाहरण निवडा'],
 warning:['Use fictional examples only. Masking can miss personal details. In Live Param 2, BharatGen’s external API processes the text you confirm.','सिर्फ काल्पनिक उदाहरण दें। निजी जानकारी छूट सकती है। लाइव Param 2 में आपकी पुष्टि के बाद टेक्स्ट भारतजेन की बाहरी API पर संसाधित होता है।','फक्त काल्पनिक उदाहरणे द्या. काही खाजगी तपशील दिसू शकतात. थेट Param 2 मध्ये तुमच्या पुष्टीनंतर भारतजेनच्या बाह्य API वर मजकुराची प्रक्रिया होते.'],
 previewTitle:['Review the text first','पहले यह टेक्स्ट जाँचें','आधी मजकूर तपासा'],
 clear:['Clear','हटाएँ','पुसा'],routeTag:['REPORTING IN INDIA','भारत में रिपोर्ट करें','भारतात तक्रार करा'],
 routeTitle:['What happened so far?','अब तक क्या हुआ?','आतापर्यंत काय झाले?'],
 routeNote:['You choose the route. ScamSanket never calls or files a complaint.','आप विकल्प चुनते हैं। ऐप कोई कॉल या शिकायत दर्ज नहीं करता।','तुम्ही पर्याय निवडा. ॲप कॉल करत नाही किंवा तक्रार नोंदवत नाही.'],
 guideTitle:['Browse all eight warnings','आठों चेतावनियाँ देखें','आठही सूचना पाहा'],
 guideLead:['Short summaries with links to official sources. Copy just the advice for your family.','आधिकारिक स्रोतों पर आधारित सारांश। परिवार के लिए सिर्फ सलाह कॉपी करें।','अधिकृत स्रोतांवर आधारित सारांश. कुटुंबासाठी फक्त सल्ला कॉपी करा.'],
 jobTitle:['Job offer with an upfront fee?','नौकरी के लिए पहले पैसे माँगे?','नोकरीसाठी आधी पैसे मागितले?'],
 jobAdvice:['Separate tip outside the eight search topics. Before paying any fee, verify the offer using contact details from the employer’s own website. Avoid numbers supplied by the recruiter.','यह सुझाव आठ खोज विषयों से अलग है। पैसे देने से पहले कंपनी की अपनी वेबसाइट से संपर्क विवरण लेकर नौकरी की पुष्टि करें। भर्तीकर्ता का दिया नंबर इस्तेमाल न करें।','ही सूचना शोधातील आठ विषयांपेक्षा वेगळी आहे. पैसे देण्यापूर्वी कंपनीच्या स्वतःच्या संकेतस्थळावरील संपर्क वापरून नोकरीची खात्री करा. भरती करणाऱ्याने दिलेला क्रमांक वापरू नका.'],
 footer:['Independent prototype · Cannot verify a sender or guarantee safety.','स्वतंत्र प्रोटोटाइप · भेजने वाले की पहचान या सुरक्षा की गारंटी नहीं है।','स्वतंत्र नमुना · पाठवणाऱ्याची ओळख किंवा सुरक्षितता निश्चित करता येत नाही.']
};
const examples=[
 ['English','A buyer wants me to scan their QR code and type my UPI PIN to receive money.'],
 ['हिन्दी','मोबाइल कंपनी के नाम पर फ़ोन आया कि अभी पहचान नहीं बताई तो सिम काट देंगे।'],
 ['मराठी','छतावर टॉवर बसवण्यासाठी कंपनी आधी शुल्क मागते आणि दर महिन्याला भाडे देण्याचे सांगते.'],
 ['Hinglish','Courier ke naam pe police ka video call aaya. Keh rahe hain parcel me drugs hai aur case hatane ke paise chahiye.']
];
const routes=[
 [['Suspicious contact only','सिर्फ संदिग्ध कॉल या संदेश','फक्त संशयास्पद कॉल किंवा संदेश'],
 ['Report a suspicious call, SMS or WhatsApp message received within 30 days through Chakshu on Sanchar Saathi.','पिछले 30 दिनों में मिली संदिग्ध कॉल, SMS या WhatsApp संदेश की रिपोर्ट संचार साथी पर चक्षु से करें।','गेल्या 30 दिवसांत आलेल्या संशयास्पद कॉल, SMS किंवा WhatsApp संदेशाची नोंद संचार साथीवरील चक्षूमध्ये करा.'],
 'Chakshu • Sanchar Saathi','https://sancharsaathi.gov.in/sfc/'],
 [['Money lost to fraud','धोखाधड़ी में पैसे गए','फसवणुकीत पैसे गेले'],
 ['Call 1930 now. Notify your bank immediately using its official contact. Report at the national portal. Do not wait for a match.','अभी 1930 पर कॉल करें। बैंक के आधिकारिक नंबर पर तुरंत बताएँ और राष्ट्रीय पोर्टल पर रिपोर्ट करें। नतीजे का इंतज़ार न करें।','लगेच 1930 वर कॉल करा. बँकेच्या अधिकृत क्रमांकावर त्वरित कळवा आणि राष्ट्रीय पोर्टलवर तक्रार करा. निकालाची वाट पाहू नका.'],
 '1930 • cybercrime.gov.in','https://cybercrime.gov.in/'],
 [['Other cybercrime','अन्य साइबर अपराध','इतर सायबर गुन्हा'],
 ['Report through the National Cyber Crime Reporting Portal or contact local police. For exposed banking details, contact your bank now.','राष्ट्रीय साइबर अपराध पोर्टल पर रिपोर्ट करें या पुलिस से संपर्क करें। बैंक विवरण साझा किया है तो तुरंत बैंक को बताएँ।','राष्ट्रीय सायबर गुन्हे पोर्टलवर तक्रार करा किंवा पोलिसांशी संपर्क साधा. बँकेची माहिती दिली असेल तर लगेच बँकेला कळवा.'],
 'cybercrime.gov.in','https://cybercrime.gov.in/']
];
function el(tag,text,cls){
 const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;
}
function link(text,url){const a=el('a',text+' ↗');a.href=url;a.target='_blank';a.rel='noopener noreferrer';return a;}
function showRoute(){
 $('options').replaceChildren();
 routes.forEach((r,i)=>{const b=el('button',t(...r[0]));b.setAttribute('aria-pressed',String(i===route));
 b.onclick=()=>{route=i;showRoute();$('options').children[i].focus()};$('options').append(b)});
 const r=routes[route];$('routeResult').replaceChildren(el('p',t(...r[1])),link(r[2],r[3]));
}
function clean(s){
 return s.normalize('NFKC').replace(/(?:https?:\/\/|www\.)\S+|\S+@\S+|(?:[\w-]+\.)+[a-z]{2,}(?:\/\S*)?/gi,' ')
 .replace(/\+?\p{Nd}(?:[\s().+-]*\p{Nd})*/gu,' ').replace(/\s+/gu,' ').trim();
}
function change(){
 sequence++;ready=false;last=null;$('length').textContent=$('query').value.length+' / 550';
 $('previewPanel').hidden=true;$('answer').hidden=true;$('answer').replaceChildren();$('masked').textContent='';$('status').textContent='';
 $('submit').disabled=!data;$('submit').textContent=t('Review text →','टेक्स्ट जाँचें →','मजकूर तपासा →');
}
function card(c){
 const a=el('div'),head=el('div',undefined,'guideHead');
 head.append(el('span','ScamSanket / '+String(data.cards.indexOf(c)+1).padStart(2,'0'),'idlabel'),link(c.source,c.url));
 const [name,advice]=c[lang];
 a.append(head,el('h2',name),el('p',advice));
 const copy=el('button',t('Copy advice for family','परिवार के लिए सलाह कॉपी करें','कुटुंबासाठी सल्ला कॉपी करा'),'copy');
 const manual=el('p','','sub');
 copy.onclick=async()=>{
 const content=name+' — '+advice+' ('+c.source+')';
 try{await navigator.clipboard.writeText(content);copy.textContent=t('Copied','कॉपी हो गया','कॉपी केले')}
 catch{manual.textContent=content;}
 };
 a.append(copy,manual);
 const d=el('details');d.append(el('summary',t('English source summary','अंग्रेज़ी सारांश','इंग्रजी सारांश')),el('p',c.text));a.append(d);
 return a;
}
function answer(res){
 const a=$('answer');a.hidden=false;a.replaceChildren();
 if(res.error){
  a.append(el('h2',t('Param 2 unavailable','Param 2 उपलब्ध नहीं है','Param 2 उपलब्ध नाही')),
   el('p',t('No decision was made. Try again or browse the guides.','जाँच पूरी नहीं हुई। फिर कोशिश करें या चेतावनियाँ देखें।','तपासणी पूर्ण झाली नाही. पुन्हा प्रयत्न करा किंवा मार्गदर्शक पाहा.')),
   el('p',res.error,'sub'));
 }
 const found=data.cards.find(c=>c.id===res.result);
 a.append(el('div',res.error?'CONNECTION ERROR':checkMode(res.live),'tag'));
 if(found){
  a.append(el('h2',t('A warning worth checking','मिलती-जुलती चेतावनी','जुळणारी सूचना')),card(found));
 }else{
  if(!res.error)a.append(el('h2',t('No clear match','स्पष्ट मिलान नहीं मिला','स्पष्ट जुळणी नाही')),
  el('p',t('This does not establish safety. Verify independently.','इससे सुरक्षा साबित नहीं होती। खुद पुष्टि करें।','यावरून सुरक्षितता सिद्ध होत नाही. स्वतंत्रपणे खात्री करा.')));
  const guide=el('a',t('Browse guides and job offer advice','चेतावनियाँ और नौकरी संबंधी सलाह देखें','मार्गदर्शक व नोकरीविषयी सल्ला पाहा'));guide.href='#guides';a.append(guide);
 }
 if(!res.error){
  const d=el('details');d.append(el('summary',t('How did it match?','मिलान कैसे हुआ?','जुळणी कशी झाली?')));
  d.append(compare(res,data.metrics,false));
  a.append(d);
 }
 a.scrollIntoView({block:'nearest'});
}
async function submit(){
 const cleanText=clean($('query').value);
 if(Array.from(cleanText).length<6 || !/[\p{L}\p{N}]/u.test(cleanText)){$('status').textContent=t('Add details without personal information.','निजी जानकारी के बिना थोड़ा विवरण दें।','वैयक्तिक माहिती न देता थोडे वर्णन करा.');return;}
 if(!ready || $('masked').textContent!==cleanText){
  $('masked').textContent=cleanText;$('previewPanel').hidden=false;$('status').textContent='';
  $('privacy').textContent=data.live
   ?t('Masking is incomplete. Remove names, addresses and account details. When you select Send to Param 2, BharatGen’s external API will process the text above.','सभी निजी विवरण अपने आप नहीं हटते। नाम, पता और बैंक की जानकारी हटाएँ। भेजने पर भारतजेन की बाहरी API ऊपर दिए गए टेक्स्ट पर काम करेगी।','सर्व खाजगी तपशील आपोआप लपवले जात नाहीत. नाव, पत्ता व बँकेचे तपशील काढा. पाठवल्यावर भारतजेनची बाह्य API वरील मजकुरावर प्रक्रिया करेल.')
   :t('Offline Keyword keeps this check on your computer. No text goes to BharatGen.','जाँच इसी कंप्यूटर पर होगी। भारतजेन को टेक्स्ट नहीं भेजा जाएगा।','तपासणी याच संगणकावर होईल. भारतजेनला मजकूर पाठवला जाणार नाही.');
  $('submit').textContent=data.live?t('Send to Param 2','Param 2 को भेजें','Param 2 कडे पाठवा'):t('Check keywords','कीवर्ड जाँचें','कीवर्ड तपासा');
  ready=true;$('previewPanel').focus();return;
 }
 const id=++sequence;ready=false;
 last=null;$('answer').hidden=true;$('answer').replaceChildren();
 $('submit').disabled=true;$('status').textContent=t('Checking…','जाँच हो रही है…','तपासणी सुरू आहे…');
 try{
  const r=await fetch('/check',{method:'POST',headers:{'Content-Type':'application/json','X-ScamSanket':'local','X-ScamSanket-Mode':data.live?'live':'offline'},body:JSON.stringify({text:cleanText})});
  const value=await r.json();if(id!==sequence)return;
  if(r.status===409){
   change();$('submit').disabled=true;
   $('status').textContent=t('Mode changed. Reload this page to review again.','मोड बदल गया। पेज फिर खोलकर टेक्स्ट जाँचें।','मोड बदलला. पान पुन्हा उघडून मजकूर तपासा.');return;
  }
  if(!r.ok){$('status').textContent=t('Check the text or refresh the page and try again.','टेक्स्ट जाँचें या पेज फिर खोलकर कोशिश करें।','मजकूर तपासा किंवा पान पुन्हा उघडून प्रयत्न करा.');return;}
  $('status').textContent='';last=value;answer(value);
 }catch{if(id===sequence)$('status').textContent=t('Local service unavailable. Restart ScamSanket.','ScamSanket फिर शुरू करें।','ScamSanket पुन्हा सुरू करा.')}
 finally{
  if(id===sequence){
   $('submit').disabled=false;
   $('submit').textContent=t('Review text →','टेक्स्ट जाँचें →','मजकूर तपासा →');
   $('previewPanel').hidden=true;$('masked').textContent='';
  }
 }
}
function localize(){
 lang=$('lang').value;document.documentElement.lang=lang;
 for(const [id,values] of Object.entries(labels))$(id).textContent=t(...values);
 $('query').placeholder=t('For example, a buyer asked me to scan a code to get paid…','जैसे, खरीदार ने पैसे देने के लिए कोड स्कैन करने को कहा…','उदा. पैसे मिळण्यासाठी खरेदीदाराने कोड स्कॅन करायला सांगितले…');
 showRoute();
 const saved=last;change();
 if(data){
  $('mode').textContent=checkMode(data.live);
  $('mode').classList.toggle('liveMode',data.live);
  $('library').replaceChildren(...data.cards.map(c=>{const a=card(c);a.className='box';return a}));
  if(typeof showLab==='function'){
   showLab();showFlow();results();
  }else{
   $('submit').disabled=true;data=null;
   $('mode').textContent='Reload required';
   $('status').textContent='Open the address printed by the new ScamSanket launcher.';
   return;
  }
  if(saved){last=saved;answer(saved)}
 }
}
function page(){
 const name=['why','guides','results'].includes(location.hash.slice(1))?location.hash.slice(1):'check';
 for(const n of ['check','why','guides','results'])$(n).hidden=n!==name;
 document.querySelectorAll('nav a').forEach(a=>{if(a.hash==='#'+name)a.setAttribute('aria-current','page');else a.removeAttribute('aria-current')});
 window.scrollTo(0,0);
}
for(const [label,text] of examples){
 const b=el('button',label);b.onclick=()=>{$('query').value=text;change();$('query').focus()};$('examples').append(b);
}
$('query').oninput=change;$('lang').onchange=localize;$('submit').onclick=()=>{if(data)submit()};
$('clear').onclick=()=>{$('query').value='';change();$('query').focus()};
window.addEventListener('pagehide',()=>{$('query').value='';change()});
$('seeFlow').onclick=e=>{
 e.preventDefault();$('pipeline').open=true;$('flowTitle').focus();$('pipeline').scrollIntoView({block:'nearest'});
};
window.onhashchange=page;page();localize();
fetch('/info').then(r=>r.json()).then(v=>{data=v;localize()}).catch(()=>{
 $('mode').textContent='Unavailable';$('status').textContent=t('Start ScamSanket and refresh this page.','ScamSanket शुरू करें और पेज फिर खोलें।','ScamSanket सुरू करा व पान पुन्हा उघडा.');
});
