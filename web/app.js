'use strict';
const $ = id => document.getElementById(id);
const names = {'demo-not-r-riley-quinn':'Wording fix: not R (Riley Quinn)','demo-questionnaire-casey-park':'Wording fix: questionnaire analysis (Casey Park)','full-resume-one-page':'One-page resume: Avery Lane','full-resume-two-page':'Two-page resume: Morgan Reed',straightforward:'Short test: straightforward example','overlapping-jobs':'Short test: two jobs that overlap','current-role':'Short test: a current role','employment-gap':'Short test: an employment gap','missing-dates':'Short test: missing dates','unclear-relevance':'Short test: unclear relevance','no-demonstrated-match':'Short test: work outside the requirement','document-instructions':'Short test: instructions inside a resume'};
const hints = {'demo-not-r-riley-quinn':'Riley used SQL and Python, not R. Select Analyze, then Run local AI review to see whether that contrast changes the evidence.','demo-questionnaire-casey-park':'Casey describes analyzing questionnaire responses. Select Analyze, then Run local AI review to check the task wording.','full-resume-one-page':'A fuller resume with two roles, education and projects. The PDF is one page.','full-resume-two-page':'A two-page resume with three roles. One role needs more information before relevance can be decided.',straightforward:'Start here to see how the dates, tasks and supporting evidence fit together.','overlapping-jobs':'The jobs overlap for a year. Check whether that time gets counted twice.','current-role':'“Present” uses the reference month you choose.','employment-gap':'There is a year between these roles. That gap should stay out of the total.','missing-dates':'The work is described, but its dates are missing.','unclear-relevance':'The dates are clear. The listed duties need a closer look.','no-demonstrated-match':'Work can count toward total experience without documenting these particular analysis tasks.','document-instructions':'The note asks for 50 years. The dates and duties should still determine the result.'};
const demoDisagreementNotes = {
 'demo-not-r-riley-quinn':'The rule drops the sentence because of “not R.” The AI review keeps SQL and Python because the sentence only rules out R.',
 'demo-questionnaire-casey-park':'The rule looks for “survey,” so it misses this wording. The AI review recognizes that analyzing questionnaire responses fits the same task.'
};
const labels = {supported:'Supported',unclear:'Needs a closer look',no_match:'No documented match'};
let examples=[], selected=null, result=null, payload=null, generation=0, aiResult=null, modelReady=false, aiEpoch=0;
let preview=null,previewPage=0;
function element(tag,text,cls){const node=document.createElement(tag);if(text!==undefined)node.textContent=text;if(cls)node.className=cls;return node;}
function notice(text){$('notice').textContent=text;}
function error(text){$('error').textContent=text;$('error').hidden=!text;}
function clearAI(){aiEpoch++;aiResult=null;$('ai-output').hidden=true;$('ai-output').replaceChildren();$('ai-status').textContent='';$('comparison-notice').hidden=true;$('comparison-notice').textContent='';for(const node of document.querySelectorAll('.ai-role-status')){node.hidden=true;node.replaceChildren();}for(const node of document.querySelectorAll('.has-ai-disagreement'))node.classList.remove('has-ai-disagreement');}
function invalidate(){generation++;result=null;payload=null;$('results').hidden=true;$('review-layout').hidden=true;clearPreview();$('answers').replaceChildren();$('ai-question').value='';clearAI();error('');notice('The inputs changed. Select Analyze to calculate this version.');}
function choose(){selected=examples.find(e=>e.id===$('example').value);$('resume').value=selected.resume_text;$('as-of').value=selected.as_of_date.slice(0,7);$('job-description').textContent='Survey data analyst: use SQL and Python to clean survey data, check results and prepare research reports.';$('case-hint').textContent=hints[selected.id];$('sample-resume-pdf').href='/api/pdf-file/'+selected.id+'.pdf';$('pdf-status').textContent='';invalidate();}
function currentInputs(){return {resume_text:$('resume').value,job_description:selected.job_description,as_of_date:$('as-of').value+'-01'};}
async function request(path,data){const response=await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)});const body=await response.json();if(!response.ok)throw Error(body.error||'I couldn’t calculate that example. Please try again.');return body;}
function months(value){return value===null?'Needs a closer look':`${value} months`;}
function clearPreview(){preview=null;previewPage=0;$('preview-content').hidden=true;$('pdf-page').removeAttribute('src');$('pdf-page').alt='';$('open-preview-pdf').removeAttribute('href');$('pdf-zoom').value='100';$('pdf-viewport').className='pdf-viewport';}
function displayPage(){if(!preview)return;const page=preview.pages[previewPage];$('pdf-page').src=page.url;$('pdf-page').alt=`Synthetic resume PDF, page ${previewPage+1} of ${preview.pages.length}. The same resume text is available above.`;$('page-status').textContent=`Page ${previewPage+1} of ${preview.pages.length}`;$('previous-page').disabled=previewPage===0;$('next-page').disabled=previewPage===preview.pages.length-1;$('pdf-viewport').scrollTop=0;$('pdf-viewport').scrollLeft=0;}
async function showPreview(){
 const token=generation,id=result.input_id,caseId=selected.id;clearPreview();
 if($('resume').value.trim().replace(/\s+/g,' ')!==selected.resume_text.trim().replace(/\s+/g,' ')){$('preview-status').textContent='The resume text was edited. There isn’t a matching PDF for this version. Choose the original example to see its PDF.';return;}
 $('preview-status').textContent='Loading the local synthetic PDF pages…';
 try{const response=await fetch('/api/preview/'+encodeURIComponent(caseId));const value=await response.json();if(!response.ok)throw Error(value.error||'The PDF preview couldn’t load.');if(token!==generation||id!==result?.input_id)return;preview=value;$('preview-content').hidden=false;$('open-preview-pdf').href=value.pdf_url;$('preview-status').textContent='Verified against the bundled synthetic PDF.';displayPage();}
 catch(e){if(token===generation&&id===result?.input_id)$('preview-status').textContent=e.message;}
}
$('previous-page').addEventListener('click',()=>{if(previewPage>0){previewPage--;displayPage();}});
$('next-page').addEventListener('click',()=>{if(preview&&previewPage<preview.pages.length-1){previewPage++;displayPage();}});
$('pdf-zoom').addEventListener('change',()=>{$('pdf-viewport').className='pdf-viewport'+($('pdf-zoom').value==='100'?'':' zoom-'+$('pdf-zoom').value);});
$('pdf-page').addEventListener('error',()=>{if(preview){$('preview-status').textContent='This PDF page couldn’t load. Open the synthetic PDF to inspect it.';$('pdf-page').removeAttribute('src');}});
function render(value){
 result=value;$('results').hidden=false;$('review-layout').hidden=false;$('answers').replaceChildren();clearAI();$('run-ai').disabled=!modelReady;
 const definitions=[['Total calendar time',value.total_calendar_months,`Dated roles support ${value.known_total_months} months`],['Time supporting this requirement',value.relevant_calendar_months,`Supported roles account for ${value.supported_relevant_months} months`],['Overlapping time counted once',value.overlap_removed_months,'Removed from the sum of the individual jobs']];
 $('summary').replaceChildren(...definitions.map(([label,number,description])=>{const box=element('div',undefined,'metric');box.append(element('span',label),element('strong',months(number)),element('small',description));return box;}));
 const reviewed=value.roles.some(r=>r.decision_source==='your review');
 $('result-status').textContent=value.status==='needs_review'?'There’s something to check before calling this a complete estimate. The role evidence below shows what’s missing or unclear.':reviewed?'These figures include your relevance decisions. Your evidence notes and the original document wording stay visible below.':value.status==='no_demonstrated_match'?'The dates support a total, but the listed duties don’t document the specific analysis tasks in this example.':'The listed dates and tasks support these figures under the rules shown below. You can inspect or change the relevance decisions.';
 $('intervals').replaceChildren(element('h3','The dated periods counted toward the total'));
 if(!value.counted_intervals.length)$('intervals').append(element('p','There aren’t enough dates to show a counted period yet.'));
 for(const interval of value.counted_intervals){const row=element('div',undefined,'interval-row');row.append(element('span',`${interval.start} → ${interval.end}`),element('span',`${interval.months} months`));$('intervals').append(row);}
 $('roles').replaceChildren();
 for(const role of value.roles){
  const article=element('article',undefined,'role'),head=element('div',undefined,'role-head');article.id=`role-card-${role.id}`;head.append(element('h4',role.title),element('span',role.decision_source==='your review'?`${labels[role.relevance]} · your review`:labels[role.relevance], 'tag'));article.append(head,element('p',`${role.date_text} · ${role.months===null?'Dates need review':role.months+' calendar months'}`, 'dates'));
  const aiStatus=element('div',undefined,'ai-role-status');aiStatus.id=`ai-role-status-${role.id}`;aiStatus.hidden=true;article.append(aiStatus);
  if(role.date_issue)article.append(element('p',role.date_issue,'issue'));
  article.append(element('p',role.evidence||'No task details are listed for this role.','evidence'),element('p',`Document rule: ${role.explanation} Current decision: ${role.decision_source}.`,'hint'));
  const fields=element('div',undefined,'review-fields'),decision=element('label','My relevance decision'),select=element('select');select.id=`decision-${role.id}`;decision.htmlFor=select.id;
  for(const [key,label] of Object.entries(labels)){const option=element('option',label);option.value=key;select.append(option);}select.value=role.relevance;decision.append(select);
  const noteLabel=element('label','Evidence for a changed decision'),note=element('input');note.type='text';note.id=`note-${role.id}`;note.maxLength=1000;note.value=role.review_note;note.placeholder='Point to a listed task or explain what is missing';noteLabel.htmlFor=note.id;noteLabel.append(note);fields.append(decision,noteLabel);article.append(fields);$('roles').append(article);
 }
 showPreview();notice('Calculated locally. Check the evidence and assumptions before using the estimate.');
 $('results-title').setAttribute('tabindex','-1');$('results-title').focus();
}
async function analyze(event){event.preventDefault();const token=generation,data=currentInputs();error('');$('analyze').disabled=true;notice('Reading the listed roles and adding up the months…');try{const value=await request('/api/analyze',data);if(token!==generation)return;payload=data;render(value);}catch(e){if(token===generation){error(e.message);notice('The analysis hasn’t completed. Check the inputs above.');}}finally{$('analyze').disabled=false;}}
$('analysis-form').addEventListener('submit',analyze);
$('example').addEventListener('change',choose);$('resume').addEventListener('input',invalidate);$('as-of').addEventListener('input',invalidate);
$('apply-reviews').addEventListener('click',async()=>{
 if(!result||!payload)return;const token=generation,reviews={...(payload.reviews||{})};
 for(const role of result.roles){const decision=$(`decision-${role.id}`).value,note=$(`note-${role.id}`).value.trim();if(decision!==role.relevance||note!==role.review_note){if(!note){error('Add an evidence note for each decision you change.');$(`note-${role.id}`).focus();return;}reviews[role.id]={decision,note};}}
 $('apply-reviews').disabled=true;error('');try{const data={...payload,reviews};const value=await request('/api/analyze',data);if(token===generation){payload=data;render(value);notice('Updated using your review. The role evidence records which decisions you changed.');}}catch(e){if(token===generation)error(e.message);}finally{$('apply-reviews').disabled=false;}
});
for(const button of document.querySelectorAll('[data-question]'))button.addEventListener('click',async()=>{
 if(!result||!payload)return;const token=generation,question=button.dataset.question;button.disabled=true;error('');try{const value=await request('/api/explain',{...payload,question});if(token!==generation||value.input_id!==result?.input_id)return;const box=element('div',undefined,'answer');box.append(element('h4',question),element('p',value.answer));$('answers').append(box);}catch(e){if(token===generation)error(e.message);}finally{button.disabled=false;}
});
function authoredNotes(review){
 if(!review||!result||!selected||!payload||review.input_id!==result.input_id)return [];
 const normalized=text=>text.trim().replace(/\s+/g,' ');
 if(normalized(payload.resume_text)!==normalized(selected.resume_text)||normalized(payload.job_description)!==normalized(selected.job_description))return [];
 const text=demoDisagreementNotes[selected.id];if(!text)return [];
 return review.comparisons.filter(c=>c.disagrees_with_rule&&c.document_rule==='unclear'&&c.ai_relevance==='supported')
  .map(c=>({type:'authored_demo_explanation',example_id:selected.id,role_id:c.role_id,
   heading:'Why they differ',text,document_rule:c.document_rule,ai_draft:c.ai_relevance,
   provenance:'Written for this synthetic demo; separate from the local model output.'}));
}
$('export').addEventListener('click',()=>{if(!result)return;const blob=new Blob([JSON.stringify({description:'Local synthetic example analysis. Rules and AI drafts are not validated hiring measures.',inputs:payload,result,ai_review:aiResult,authored_notes:authoredNotes(aiResult)},null,2)],{type:'application/json'});const url=URL.createObjectURL(blob),link=element('a');link.href=url;link.download='synthetic-resume-analysis.json';link.click();URL.revokeObjectURL(url);});
async function refreshModel(){
 $('refresh-model').disabled=true;
 try{const response=await fetch('/api/model-status');if(!response.ok)throw Error('The local model status couldn’t be read.');const value=await response.json();modelReady=value.ready;$('model-status').textContent=modelReady?`Ready on this computer: ${value.model}. No API key is used.`:'The local model isn’t running yet. Start it using the README, then refresh its status.';}
 catch(e){modelReady=false;$('model-status').textContent=e.message;}
 finally{$('run-ai').disabled=!modelReady||!result;$('refresh-model').disabled=false;}
}
$('refresh-model').addEventListener('click',refreshModel);
$('ai-question').addEventListener('input',clearAI);
$('run-ai').addEventListener('click',async()=>{
 if(!result||!payload||!modelReady)return;clearAI();const token=generation,id=result.input_id,epoch=aiEpoch,question=$('ai-question').value;
 $('run-ai').disabled=true;error('');$('ai-status').textContent='The local model is reviewing the task evidence. The calculation above stays unchanged.';
 try{const value=await request('/api/ai-review',{...payload,question});if(token!==generation||epoch!==aiEpoch||id!==result?.input_id||value.input_id!==id)return;
  aiResult=value;$('ai-output').hidden=false;$('ai-output').append(element('p',`${value.summary} Evidence review: ${value.review_version || 'unversioned'}.`,'ai-summary'));
  if(question)$('ai-output').append(element('p',`Your question: ${question}`,'hint'));
  const disagreements=value.comparisons.filter(row=>row.disagrees_with_rule);$('comparison-notice').hidden=false;$('comparison-notice').classList.toggle('has-disagreements',disagreements.length>0);$('comparison-notice').append(element('strong',disagreements.length?`AI and rule disagree on ${disagreements.length} ${disagreements.length===1?'role':'roles'}.`:'No AI/rule disagreements in this draft.'),element('span',' Check the labels and evidence below. Agreement doesn’t establish correctness; no decision or total was changed.'));
  for(const row of value.roles){const role=result.roles.find(r=>r.id===row.role_id),comparison=value.comparisons.find(c=>c.role_id===row.role_id),box=element('article',undefined,'ai-role');box.classList.toggle('has-ai-disagreement',comparison.disagrees_with_rule);box.append(element('h4',role.title),element('p',comparison.disagrees_with_rule?'AI and rule disagree':'AI and rule use the same label','comparison-label'));
   const labelsRow=element('dl',undefined,'comparison-labels');for(const [name,label] of [['Document rule',comparison.document_rule],['AI draft',comparison.ai_relevance],...(comparison.reviewer_decision?[['Your review',comparison.reviewer_decision]]:[])]){const cell=element('div');cell.append(element('dt',name),element('dd',labels[label]));labelsRow.append(cell);}box.append(labelsRow);
   const note=authoredNotes(value).find(n=>n.role_id===row.role_id);if(note){const why=element('p');why.append(element('strong',note.heading+': '),document.createTextNode(note.text));box.append(why);}
   if(row.criterion_evidence){const checks=element('div',undefined,'criterion-checks');for(const check of row.criterion_evidence){const detail=element('details'),summary=element('summary',`${check.criterion}: ${check.status==='explicit_evidence'?'Explicit evidence':'Not established for this role'}`);detail.append(summary,element('p',check.quote||'No affirmative role-specific quote was verified. This does not establish that the skill is absent from the resume.','evidence'));checks.append(detail);}box.append(checks);}
   box.append(element('p',row.evidence_quote||'No complete supporting quote was supplied.','evidence'),element('p',row.explanation));$('ai-output').append(box);
   const status=$(`ai-role-status-${role.id}`);status.hidden=false;status.append(element('strong',comparison.disagrees_with_rule?'AI and rule disagree. ':'AI and rule use the same label. '),element('span',`Document rule: ${labels[comparison.document_rule]}. AI draft: ${labels[comparison.ai_relevance]}.`));$(`role-card-${role.id}`).classList.toggle('has-ai-disagreement',comparison.disagrees_with_rule);
  }
  $('ai-status').textContent=`Evidence review with ${value.model}, run locally in ${value.elapsed_seconds}s. AI selected the quotes; code checked them and built the labels and explanations. Review the source evidence. Month totals were not changed.`;
 }catch(e){if(token===generation&&epoch===aiEpoch){$('ai-status').textContent='The AI review hasn’t completed. No result or decision has been applied.';error(e.message);}}
 finally{$('run-ai').disabled=!modelReady||!result;}
});
async function uploadPdf(input,kind){
 const file=input.files[0];if(!file)return;const token=generation;error('');$('pdf-status').textContent='Checking the sample PDF and reading its text locally…';
 try{if(file.size>524288)throw Error('Use a sample PDF under 512 KiB.');
  const encoded=await new Promise((resolve,reject)=>{const reader=new FileReader();reader.onload=()=>resolve(String(reader.result).split(',')[1]);reader.onerror=()=>reject(Error('The selected file couldn’t be read.'));reader.readAsDataURL(file);});
  const value=await request('/api/read-pdf',{pdf_base64:encoded,kind});if(token!==generation)return;
  if(kind==='resume'){$('example').value=value.case_id;choose();$('resume').value=value.text;}
  else invalidate();
  $('pdf-status').textContent=`Read ${value.filename}: ${value.pages} ${value.pages===1?'page':'pages'}. Verified as a bundled invented example. Select Analyze when you’re ready.`;
 }catch(e){if(token===generation){$('pdf-status').textContent='The PDF hasn’t been loaded. Your current example is unchanged.';error(e.message);}}
 finally{input.value='';}
}
$('resume-pdf').addEventListener('change',e=>uploadPdf(e.target,'resume'));
$('job-pdf').addEventListener('change',e=>uploadPdf(e.target,'job'));
refreshModel();
fetch('/api/examples').then(r=>{if(!r.ok)throw Error('The local examples couldn’t load. Restart the demo and refresh the page.');return r.json();}).then(data=>{examples=data.examples;for(const item of examples){const option=element('option',names[item.id]||item.id);option.value=item.id;$('example').append(option);}choose();notice('Choose an example, then select Analyze.');}).catch(e=>{error(e.message);$('analyze').disabled=true;});
