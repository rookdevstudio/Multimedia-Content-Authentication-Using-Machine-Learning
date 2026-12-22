'use strict';
function saveFile(name,body,type){
  const a=document.createElement('a');
  const url=URL.createObjectURL(new Blob([body],{type}));
  a.href=url;a.download=name;document.body.append(a);a.click();a.remove();
  setTimeout(()=>URL.revokeObjectURL(url),30000);
}
$('#jsonReport').onclick=()=>{
  if(!current)return;
  const {image,noise,...report}=current;
  report.filename=$('#filename').textContent;
  report.generated=new Date().toISOString();
  report.decision=$('#decision').textContent;
  report.note='Score is on a 0–1 scale. This result is a screening signal, not proof of authenticity.';
  if(choiceNow)report.sample={title:choiceNow.pair.title,label:sideLabel(choiceNow.pair,choiceNow.side)};
  if(!$('#comparison').hidden){
    report.comparison={reference:reference?$('#referenceName').textContent:'Original sample',
      previewDifference:$('#pixelCount').textContent,threshold:Number($('#tolerance').value)};
  }
  saveFile('Traceframe-result.json',JSON.stringify(report,null,2),'application/json');
};
$('#exportBatch').onclick=()=>{
  const lines=['sample,version,expected_flag,actual_flag,score_0_to_100,correct'];
  for(const pair of catalog)for(const side of ['before','after']){
    const r=checked.get(pair.id+side);
    const expected=side==='after';
    lines.push([pair.id,sideLabel(pair,side),expected,r?.flagged??'error',r?(r.score*100).toFixed(3):'',r?r.flagged===expected:''].join(','));
  }
  saveFile('Traceframe-gallery.csv',lines.join('\r\n')+'\r\n','text/csv;charset=utf-8');
};
$('#tolerance').oninput=e=>{
  text('#level',e.target.value);
  if(!$('#comparison').hidden)drawDifference($('#leftView'),$('#rightView'));
};
function renderOutcomes(t){
  const area=$('#outcomes');area.replaceChildren();
  for(const [title,correct,error,other] of [['Edited images',t.tp,t.fn,'missed'],['Original images',t.tn,t.fp,'false alarms']]){
    const line=document.createElement('div');
    line.innerHTML='<div><b></b><span></span></div><div class="track"><div></div></div>';
    line.querySelector('b').textContent=title;
    line.querySelector('span').textContent=correct+' of '+(correct+error)+' correct · '+error+' '+other;
    line.querySelector('.track div').style.width=pct(correct/(correct+error));
    area.append(line);
  }
}
