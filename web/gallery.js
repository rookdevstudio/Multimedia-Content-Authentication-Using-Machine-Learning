'use strict';
// The catalog drives presentation only. Prediction receives image bytes alone.
let catalog=[],choiceNow=null,comparisonId=0,reference=null,filter='all';
let batchRunning=false,completed=0,summary='';
const checked=new Map();
const labels={'copy-move':'Copy-move',splice:'Splicing'};
const sources={demo:'Demo',train:'Training',validation:'Validation',test:'Test'};
const sideLabel=(pair,side)=>side==='before'?'Original':labels[pair.kind];
function messageFor(e){
  return e instanceof TypeError?'Local server unavailable. Start the app and try again.':e.message;
}
async function sampleFile(pair,side){
  const url=pair[side], response=await fetch(url);
  if(!response.ok) throw Error('This sample is unavailable. Please choose another.');
  const blob=await response.blob();
  return new File([blob],url.split('/').pop(),{type:blob.type});
}
async function predict(file,mode=''){
  if(file.size>12*1024*1024)throw Error('Choose a file of 12 MB or less.');
  const r=await fetch('/api/analyze'+mode,{method:'POST',headers:{'Content-Type':file.type||'application/octet-stream'},body:file});
  if(!r.headers.get('content-type')?.includes('application/json'))throw Error('Unexpected server response. Restart the local app.');
  const data=await r.json();
  if(!r.ok)throw Error(data.error||'Cannot process this file.');
  return data;
}
function galleryStatus(t,visible){
  text('#galleryStats',t);
  $('#galleryStats').hidden=!visible;
}
function restoreStatus(){galleryStatus(summary,Boolean(summary))}
function markCard(pair,side){
  const el=document.getElementById(pair.id+'-'+side);
  if(!el)return;
  const r=checked.get(pair.id+side);
  el.classList.remove('right','wrong');
  const s=el.querySelector('small');
  if(!r){s.textContent='Analyze';return}
  const correct=r.flagged===(side==='after');
  s.textContent=(correct?'Match':r.flagged?'False alarm':'Missed edit')+' · '+(100*r.score).toFixed(1);
  el.classList.add(correct?'right':'wrong');
}
function renderGallery(){
  const list=$('#galleryCards');list.replaceChildren();
  for(const pair of catalog){
    if(filter!=='all'&&filter!==pair.kind)continue;
    const card=document.createElement('article');card.className='panel case';
    card.innerHTML='<header><h2></h2><span></span></header><div class="versions"></div>';
    card.querySelector('h2').textContent=pair.title;
    card.querySelector('header span').textContent=sources[pair.source];
    for(const side of ['before','after']){
      const btn=document.createElement('button');
      btn.id=pair.id+'-'+side;
      btn.innerHTML='<img alt=""><b></b><small></small>';
      btn.querySelector('img').src=pair[side];
      btn.querySelector('b').textContent=sideLabel(pair,side);
      btn.title='Analyze '+pair.title+' · '+sideLabel(pair,side);
      btn.onclick=()=>analyze(null,{pair,side});
      card.querySelector('.versions').append(btn);
    }
    list.append(card);
    for(const side of ['before','after']) markCard(pair,side);
  }
}
for(const b of all('#filters button'))b.onclick=()=>{
  filter=b.dataset.kind;
  all('#filters button').forEach(k=>k.setAttribute('aria-pressed',k===b));
  renderGallery();
};
$('#uploadInstead').onclick=resetAnalysis;
$('#runGallery').onclick=async()=>{
  if(!catalog.length||batchRunning||busy)return;
  $('#exportBatch').hidden=true;
  batchRunning=true;completed=0;checked.clear();renderGallery();
  const run=$('#runGallery');run.disabled=true;
  let missed=0,falseAlarms=0,failed=0;
  const total=catalog.length*2;
  try{
    for(const pair of catalog)for(const side of ['before','after']){
      run.textContent='Testing '+(completed+1)+' / '+total;
      try{
        const d=await predict(await sampleFile(pair,side),'?compact=1');
        checked.set(pair.id+side,{score:d.score,flagged:d.flagged});
        if(d.flagged&&side==='before')falseAlarms++;
        if(!d.flagged&&side==='after')missed++;
        markCard(pair,side);
      }catch(e){failed++}
      completed++;
      summary=completed+' of '+total+' processed. Scores below are out of 100.';
      if(!busy)restoreStatus();
    }
    summary=(checked.size-missed-falseAlarms)+' of '+checked.size+' matched the labels. Missed edits: '+missed+'. False alarms: '+falseAlarms+'. '+(failed?'Failed to process: '+failed+'. ':'')+'Scores are out of 100. Demo only.';
    restoreStatus();
  }finally{
    $('#exportBatch').hidden=checked.size===0;
    run.textContent='Run again';run.disabled=false;batchRunning=false;
  }
};
function updateSwitchLabel(){
  if(choiceNow)text('#switchVersion',choiceNow.side==='before'?'Analyze edited version →':'Analyze original →');
}
function configureResult(choice,d){
  choiceNow=choice||null;
  $('#known').hidden=!choice;$('#backSamples').hidden=!choice;
  $('#referenceActions').hidden=true;
  $('#compare').textContent=choice?'Compare':'Add reference';
  if(!choice)return;
  const {pair,side}=choice;
  const match=d.flagged===(side==='after');
  text('#knownLabel',pair.title+' · '+sideLabel(pair,side));
  text('#match',match?'Label match':d.flagged?'False alarm':'Missed edit');
  $('#match').className=match?'right':'wrong';
  text('#explainKnown',side==='before'?'This is the control image. Compare it with the prepared edit.':pair.description);
  const save=$('#saveSample');
  save.href=pair[side];save.download=pair.id+'-'+sideLabel(pair,side).toLowerCase()+'.'+pair[side].split('.').pop();
  checked.set(pair.id+side,{score:d.score,flagged:d.flagged});
  markCard(pair,side);updateSwitchLabel();
}
$('#switchVersion').onclick=()=>{
  if(choiceNow)analyze(null,{pair:choiceNow.pair,side:choiceNow.side==='before'?'after':'before'});
};
function hideComparison(){
  $('#single').hidden=false;$('#comparison').hidden=true;
  $('#compare').setAttribute('aria-pressed',false);
  $('#refError').hidden=true;
}
function resetComparison(){
  comparisonId++;
  choiceNow=null;reference=null;
  $('#refFile').value='';
  $('#leftView').removeAttribute('src');$('#rightView').removeAttribute('src');
  $('#diffCanvas').width=1;
  text('#referenceName','');text('#changeReference','Choose reference');
  $('#referenceActions').hidden=true;
  $('#known').hidden=true;
  $('#backSamples').hidden=true;
  $('#saveSample').removeAttribute('href');
  hideComparison();
}
function refError(e){
  $('#refError').hidden=false;text('#refError',messageFor(e));
}
function diffMode(useMap){
  $('#pairView').hidden=useMap;
  $('#diffView').hidden=!useMap;$('#sensitivity').hidden=!useMap;
  $('#diffToggle').setAttribute('aria-pressed',useMap);
  text('#diffToggle',useMap?'Side by side':'Show differences');
  text('#diffHint',useMap?'Orange marks changed preview pixels, including possible compression differences.':'Pixel changes are measured separately from the model score.');
}
$('#diffToggle').onclick=()=>diffMode($('#diffView').hidden);
function drawDifference(left,right){
  const canvas=$('#diffCanvas');
  const w=left.naturalWidth,h=left.naturalHeight;
  if(!w||w!==right.naturalWidth||h!==right.naturalHeight)throw Error('The previews must have matching dimensions.');
  canvas.width=w;canvas.height=h;
  const ctx=canvas.getContext('2d',{willReadFrequently:true});
  const pixels=img=>{ctx.drawImage(img,0,0);return ctx.getImageData(0,0,w,h)};
  const a=pixels(left).data,out=pixels(right),b=out.data;
  let count=0;
  for(let i=0;i<b.length;i+=4){
    const change=Math.max(Math.abs(a[i]-b[i]),Math.abs(a[i+1]-b[i+1]),Math.abs(a[i+2]-b[i+2]));
    const shade=.24*(.3*b[i]+.59*b[i+1]+.11*b[i+2]);
    if(change>Number($('#tolerance').value)){
      count++;b[i]=255;b[i+1]=138;b[i+2]=39;
    }else{
      b[i]=shade+12;b[i+1]=shade+21;b[i+2]=shade+38;
    }
  }
  ctx.putImageData(out,0,0);
  const ratio=count/(w*h);
  text('#pixelCount',(count&&ratio<.0005?'<0.1%':pct(ratio))+' changed pixels');
}
async function compare(){
  if(!current)return;
  if(!choiceNow&&!reference){$('#refFile').click();return}
  const id=++comparisonId;
  $('#tolerance').value=24;text('#level','24');
  const pair=choiceNow?.pair;
  const left=$('#leftView'),right=$('#rightView');
  left.src=pair?pair.before:reference.image;
  right.src=pair?pair.after:current.image;
  text('#leftCaption',pair?'Original':'Reference');
  text('#rightCaption',pair?labels[pair.kind]:'Submitted image');
  try{
    await Promise.all([left.decode(),right.decode()]);
    if(id!==comparisonId)return;
    drawDifference(left,right);
    $('#refError').hidden=true;
    $('#single').hidden=true;$('#comparison').hidden=false;
    $('#compare').setAttribute('aria-pressed',true);
    $('#normal').setAttribute('aria-pressed',false);$('#residual').setAttribute('aria-pressed',false);
    diffMode(false);
    text('#note',pair?'Score shown for '+sideLabel(pair,choiceNow.side).toLowerCase()+' only.':'Compare aligned images. The score belongs to the submitted file.');
  }catch(e){if(id===comparisonId)refError(e)}
}
$('#compare').onclick=compare;
$('#changeReference').onclick=()=>$('#refFile').click();
$('#refFile').onchange=async e=>{
  const f=e.target.files[0];if(!f||!current||choiceNow)return;
  const id=++comparisonId;e.target.value='';
  try{
    const ref=await predict(f,'?reference=1');
    if(id!==comparisonId)return;
    if(current.width!==ref.width||current.height!==ref.height)throw Error('Select an aligned reference of '+current.width+' × '+current.height+' pixels.');
    reference={image:ref.image};
    $('#referenceActions').hidden=false;text('#referenceName',f.name);text('#changeReference','Replace reference');text('#compare','Compare');
    await compare();
  }catch(err){if(id===comparisonId)refError(err)}
};
async function loadExamples(){
  try{
    const r=await fetch('/web/gallery/catalog.json');
    if(!r.ok)throw Error('Sample gallery unavailable.');
    catalog=await r.json();
    renderGallery();
    for(const b of all('#examples button')){
      const pair=catalog.find(p=>p.id===b.dataset.id);
      b.onclick=()=>analyze(null,{pair,side:b.dataset.version||'after'});
    }
  }catch(e){galleryStatus(messageFor(e),true);error('Demo samples unavailable. You can still analyze an uploaded image.')}
}
loadExamples();
