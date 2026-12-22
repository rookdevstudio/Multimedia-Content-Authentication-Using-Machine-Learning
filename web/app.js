'use strict';
const $=s=>document.querySelector(s);
const all=s=>Array.from(document.querySelectorAll(s));
const pct=n=>n==null?'—':(100*n).toFixed(1)+'%';
const text=(id,t)=>{$(id).textContent=t};
let current=null,busy=false,requestId=0;
function route(){
  const id=['analyze','samples','evaluation','method'].includes(location.hash.slice(1))?location.hash.slice(1):'analyze';
  all('main>section').forEach(s=>s.hidden=s.id!==id);
  all('nav a').forEach(a=>a.hash==='#'+id?a.setAttribute('aria-current','page'):a.removeAttribute('aria-current'));
  window.scrollTo(0,0);
}
window.addEventListener('hashchange',route);
route();
function error(msg){
  $('#error').hidden=!msg;
  text('#error',msg);
}
function view(noise){
  comparisonId++;hideComparison();
  if(!current)return;
  $('#preview').src=noise?current.noise:current.image;
  $('#normal').setAttribute('aria-pressed',!noise);
  $('#residual').setAttribute('aria-pressed',noise);
  text('#note',noise?'Brightness shows amplified detail after smoothing. This is not a map of edited pixels.':'Preview scaled for analysis. The source file is unchanged.');
}
function show(d,name,choice){
  resetComparison();
  current=d;
  $('#entry').hidden=true;
  $('#result').hidden=false;
  text('#analyze h1','Image analysis');
  $('#analyze .intro p').hidden=true;
  text('#filename',name);
  text('#metadata',d.format+'  ·  '+d.width+' × '+d.height+' px  ·  '+d.elapsed+' ms');
  view(false);
  $('.verdict').classList.toggle('flag',d.flagged);
  text('#decision',d.flagged?'Possible tampering':'No tampering detected');
  text('#explanation',d.flagged?'The score reached the review threshold. Compare this image with its source before drawing a conclusion.':'The score is below the review threshold. Small or blended edits may still be present.');
  text('#score',(100*d.score).toFixed(1)+' / 100');
  $('.meter div').style.width=pct(d.score);
  $('.meter i').style.left=pct(d.threshold);
  text('#cutoff','Review threshold '+Math.round(100*d.threshold)+' / 100. This score is not a probability.');
  const v=d.values;
  const pairs=[['Matching point pairs',v.matched_pairs],['Pairs with a common shift',v.dominant_shift],['Noise variation',v.noise_spread.toFixed(2)],['Texture variation',v.texture_spread.toFixed(2)]];
  $('#signals').replaceChildren();
  if(d.dimensions===4)pairs.splice(2,2,['Matched fraction',pct(v.match_ratio)],['Common shift fraction',pct(v.shift_ratio)]);
  for(const [key,val] of pairs){
    const dt=document.createElement('dt'),dd=document.createElement('dd');
    dt.textContent=key;dd.textContent=val;$('#signals').append(dt,dd);
  }
  text('#algorithm',d.algorithm+'  ·  '+d.dimensions+' input features  ·  Local inference');
  configureResult(choice,d);
  if(location.hash!=='#analyze')location.hash='analyze';
  window.scrollTo(0,0);
}
async function analyze(file,sample){
  if(busy||(!file&&!sample))return;
  const token=++requestId;
  busy=true;error('');
  const onGallery=location.hash==='#samples';
  if(onGallery) galleryStatus('Analyzing image...',true);
  if(current) text('#switchVersion','Analyzing...');
  $('#drop').setAttribute('aria-busy','true');
  text('#pickTitle','Analyzing image…');text('#choose','Processing locally');
  try{
    if(sample) file=await sampleFile(sample.pair,sample.side);
    const result=await predict(file);
    if(token!==requestId)return;
    show(result,file.name,sample);
    if(onGallery) restoreStatus();
  }catch(e){
    if(token!==requestId)return;
    const msg=messageFor(e);
    if(onGallery) galleryStatus(msg,true);
    else error(msg);
    if(current) updateSwitchLabel();
  }
  finally{
    busy=false;$('#drop').removeAttribute('aria-busy');$('#file').value='';
    text('#pickTitle','Drop your image here');
    $('#choose').innerHTML='Choose image <span aria-hidden="true">↑</span>';
  }
}
$('#normal').onclick=()=>view(false);
$('#residual').onclick=()=>view(true);
$('#print').onclick=()=>window.print();
function resetAnalysis(){
  requestId++;resetComparison();error('');
  current=null;$('#preview').removeAttribute('src');
  $('#entry').hidden=false;$('#result').hidden=true;$('#analyze .intro p').hidden=false;
  text('#analyze h1','Check an image for edits');text('#filename','');$('#drop').focus({preventScroll:true});window.scrollTo(0,0);
}
$('#again').onclick=resetAnalysis;
$('#drop').onclick=()=>{if(!busy)$('#file').click()};
$('#drop').onkeydown=e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();$('#drop').click()}};
$('#file').onchange=e=>analyze(e.target.files[0]);
for(const event of ['dragover','drop'])window.addEventListener(event,e=>e.preventDefault());
$('#drop').ondragover=()=>$('#drop').classList.add('active');
$('#drop').ondragleave=()=>$('#drop').classList.remove('active');
$('#drop').ondrop=e=>{$('#drop').classList.remove('active');analyze(e.dataTransfer.files[0])};

function renderStudy(d){
  const selected=d.experiments[d.winner],t=selected.test;
  const sum=a=>a.reduce((p,v)=>p+v,0);
  text('#studytext',sum(d.counts)+' samples from '+sum(d.source_counts)+' source images. Training, validation and testing used '+d.counts.join(' / ')+' samples respectively.');
  $('#statistics').innerHTML=[['Test accuracy',t.accuracy],['Precision',t.precision],['Recall',t.recall],['F1 score',t.f1]].map(([k,v])=>'<div class="panel">'+k+'<b>'+pct(v)+'</b></div>').join('');
  $('#rows').innerHTML=d.experiments.map((r,i)=>'<tr class="'+(i===d.winner?'selected':'')+'"><td>'+r.algorithm+(i===d.winner?' (active)':'')+'</td><td>'+(r.dimensions===4?'4 repetition':'All 12')+'</td><td>'+pct(r.validation.f1)+'</td><td>'+pct(r.test.f1)+'</td><td>'+pct(r.test.accuracy)+'</td></tr>').join('');
  $('#matrix').innerHTML='<table><tr><th>Actual</th><th>Clear</th><th>Flagged</th></tr><tr><td>Original</td><td>'+t.tn+'</td><td>'+t.fp+'</td></tr><tr><td>Edited</td><td>'+t.fn+'</td><td>'+t.tp+'</td></tr></table>';
  $('#recalls').innerHTML='<p>Copy-move recall <b>'+pct(t.copy_recall)+'</b></p><p>Splicing recall <b>'+pct(t.splice_recall)+'</b></p><p>Missed edits <b>'+t.fn+'</b></p><p>False alarms <b>'+t.fp+'</b></p>';
  renderOutcomes(t);
  text('#limit',d.dataset+' supplied '+d.source_counts.join(' / ')+' source images per split. The experiment uses controlled rectangular edits. Each source contributes a control and a simulated edit. These results cannot establish performance on real-world photographs.');
}
window.addEventListener('DOMContentLoaded',()=>fetch('/api/study').then(r=>r.json()).then(renderStudy).catch(()=>text('#studytext','Could not load results. Restart the local app and refresh.')));
