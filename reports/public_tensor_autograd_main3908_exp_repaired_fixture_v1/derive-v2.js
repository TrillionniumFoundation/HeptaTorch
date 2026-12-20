async function rebuildExpFixtureAfterArithmeticRepair(input, readRaw, U, G) {
"use strict";
const checks=[], reads=[];
function need(ok,label){if(!ok)throw Error("Exp repaired fixture: "+label);checks.push({label,pass:true});}
function pin(raw){return{blob_sha:G(raw,U),...U.identity(raw)};}
async function get(p){const raw=await readRaw(p.blob_sha);need(typeof raw==="string","complete source "+p.role);const got=pin(raw);need(got.blob_sha===p.blob_sha&&got.bytes===p.bytes&&got.sha256===p.sha256,"whole identity "+p.role);reads.push({role:p.role,...got});return raw;}
const raws={};for(const p of input.sources)raws[p.role]=await get(p);
const pretty=new Function("return ("+raws.pretty+");")();
const M=new Function("return ("+raws.word_model+");")()();
const author=new Function("return ("+raws.fixture_author+");")();
const evaluator=new Function("return ("+raws.arithmetic_source+");")();
const old=JSON.parse(raws.fixture),controls=JSON.parse(raws.repair_controls);
need(pretty(old)===raws.fixture,"entire old fixture including signed-zero lexemes round-trips");
const cutManifest=JSON.parse(await get(input.original_cut_manifest));let cutRaw="",position=0;
for(const part of cutManifest.parts){const raw=await get({...part,role:"complete-original-cut-part-"+part.ordinal});need(part.start===position&&part.end===position+U.identity(raw).bytes,"whole original source-cut part ordering");cutRaw+=raw;position+=U.identity(raw).bytes;}
const cutPin=pin(cutRaw);need(cutPin.bytes===input.original_cut_whole.bytes&&cutPin.sha256===input.original_cut_whole.sha256&&cutPin.blob_sha===input.original_cut_whole.blob_sha,"entire original source-cut reassembled");
const originalCut=JSON.parse(cutRaw);
const bodies={};for(const row of input.complete_original_arithmetic_bodies){
 const original=originalCut.complete_selected_functions.filter(x=>x.name===row.name);need(original.length===1&&pretty(original[0])===pretty(row),"complete original source-cut association "+row.name);
 need(U.identity(row.body).bytes===row.bytes&&U.identity(row.body).sha256===row.sha256,"complete original arithmetic body "+row.name);
 need(!Object.hasOwn(bodies,row.name),"unique original body "+row.name);bodies[row.name]=row.body;
}
const A=evaluator(bodies),beforeAdditions=author(M);
need(pretty(beforeAdditions)===raws.additions,"old author with old HIA word model reproduces entire old additions");
need(old.cases.length===88&&beforeAdditions.cases.length===8,"exact88 old cases and8 new-operator cases");
for(let i=0;i<8;i++)need(pretty(old.cases[80+i])===pretty(beforeAdditions.cases[i]),"whole old Exp case "+i);
const rows=new Map(controls.complete_forward_rows.map(r=>[r.input_word,r]));
need(rows.size===70&&controls.all_bounded_mathematical_words_agree===true&&controls.full_binary32_domain_proved===false,"bound complete70-input repaired evidence without whole-domain claim");
const repairDraft=JSON.parse(raws.repair_draft),candidateBodies={expf:repairDraft.complete_expf_after};
for(const row of repairDraft.complete_original_helpers){need(!Object.hasOwn(candidateBodies,row.name),"unique repaired helper "+row.name);candidateBodies[row.name]=row.body;}
need(Object.keys(candidateBodies).length===18&&U.identity(candidateBodies.expf).bytes===1048&&repairDraft.original_guard_prefix_preserved===true,"fixed original18-body repaired closure and870-byte guard");
const H=new Function("return ("+repairDraft.complete_evaluator_after+");")()(candidateBodies);
const forwardUses=[],arithmeticUses=[],extraSourceRows=[];
const current={...M,
 expWord(word){let r=rows.get(word);
  if(!r){need(word===3011510272,"only explicit negative2^-24 missing fixture anchor");
   const oldSource=A.evaluate("expf",[BigInt(word)]),candidate=H.evaluate("expf",[BigInt(word)]),interval=M.exactExpReference(word);
   need(candidate.word===interval.word,"new negative2^-24 original HIA SOURCE agrees exact rational interval");
   r={input_word:word,old_source:oldSource,candidate_source:candidate,exact_mathematical_interval:interval,candidate_agrees_mathematical_rounding:true,native_executed:false,Torch_executed:false};
   rows.set(word,r);extraSourceRows.push(r);
  }
  need(!!r,"fixture input belongs to complete original70 or explicit extra1 bounded repair evidence "+word);
  const w=r.candidate_source.word;need(Number.isSafeInteger(w)&&w>=0&&w<=0xffffffff,"candidate binary32 output word");
  if(r.exact_mathematical_interval)need(r.exact_mathematical_interval.word===w&&r.candidate_agrees_mathematical_rounding===true,"exact interval agrees with actual HIA SOURCE model "+word);
  forwardUses.push({input_word:word,output_word:w,original_word:r.old_source.word,complete_source_steps:r.candidate_source.complete_steps,exact_interval:r.exact_mathematical_interval||null});
  return w;
 },
 mulWord(a,b){const r=A.evaluate("mulf",[BigInt(a),BigInt(b)]),word=M.exactMulReference(a,b);
  need(r.word===word,"original whole mulf body and independent dyadic product "+a+"/"+b);
  arithmeticUses.push({operator:"mulf",left:a,right:b,word,whole_source_result:r});return word;
 },
 addWord(a,b){const r=A.evaluate("addf",[BigInt(a),BigInt(b)]),word=M.exactAddReference(a,b);
  need(r.word===word,"original whole addf body and independent dyadic sum "+a+"/"+b);
  arithmeticUses.push({operator:"addf",left:a,right:b,word,whole_source_result:r});return word;
 }
};
const newAdditions=author(current);
newAdditions.scope="NON_NATIVE exact finite repaired-HIA-source binary32 expectations. Forward words are bound to the complete original HIA evaluator and exact rational interval evidence; backward uses the original mulf/addf bodies and independent dyadic rounding. Native/Torch/lifecycle remain unexecuted.";
newAdditions.forward_expected_order="original870-byte guard, widen32, complete original trans64_2448_exp, narrow64; backward saves this rounded binary32 result";
newAdditions.known_mathematical_differences_retained_in_fixtures=false;
newAdditions.original_discrepancies_preserved_as_beforeimage=true;
newAdditions.repaired_bounded_discrepancy_words=controls.complete_changed_words;
newAdditions.mathematical_correct_rounding_claimed=false;
const next=JSON.parse(raws.fixture);next.cases=next.cases.slice(0,80).concat(newAdditions.cases);
const after=pretty(next);
for(let i=0;i<80;i++)need(pretty(next.cases[i])===pretty(old.cases[i]),"complete unchanged original case "+i);
for(const k of Object.keys(old))if(k!=="cases")need(pretty(old[k])===pretty(next[k]),"whole unchanged non-case field "+k);
const changes=[];
function walk(a,b,path){
 if(typeof a==="number"&&typeof b==="number"){if(!Object.is(a,b))changes.push({path,before:a,after:b,before_binary32_word:M.bits(a),after_binary32_word:M.bits(b)});return;}
 if(a===b)return;
 if(a&&b&&typeof a==="object"&&typeof b==="object"){
  need(Array.isArray(a)===Array.isArray(b)&&JSON.stringify(Object.keys(a))===JSON.stringify(Object.keys(b)),"same complete field/sequence shape "+path.join("/"));
  for(const k of Object.keys(a))walk(a[k],b[k],path.concat(Array.isArray(a)?Number(k):k));return;
 }
 changes.push({path,before:a,after:b});
}
walk(old,next,[]);
need(changes.length===13,"exact13 changed scalar/hex leaves for3 repaired input words");
for(const row of changes)need(row.path[0]==="cases"&&[81,84].includes(row.path[1])&&row.path[2]==="actions"&&row.path[4]==="expected"&&["values","values_binary32_hex"].includes(row.path[5]),"only original strict expected values/words change");
let restored=JSON.parse(after);
for(const row of changes){let cur=restored;for(const k of row.path.slice(0,-1))cur=cur[k];cur[row.path.at(-1)]=row.before;}
need(pretty(restored)===raws.fixture,"all13 exact leaf inverses restore complete original435415-byte fixture");
let start=0;while(start<raws.fixture.length&&start<after.length&&raws.fixture[start]===after[start])start++;
let endBefore=raws.fixture.length,endAfter=after.length;
while(endBefore>start&&endAfter>start&&raws.fixture[endBefore-1]===after[endAfter-1]){endBefore--;endAfter--;}
const edit={offset:start,before:raws.fixture.slice(start,endBefore),after:after.slice(start,endAfter)};
need(raws.fixture.slice(0,start)+edit.after+raws.fixture.slice(endBefore)===after,"complete coordinate forward");
need(after.slice(0,start)+edit.before+after.slice(endAfter)===raws.fixture,"complete coordinate inverse");
const addedOps=newAdditions.cases.flatMap(c=>c.actions);
need(next.cases.reduce((n,c)=>n+c.actions.length,0)===1127&&addedOps.length===91,"all1127 actions and91 Exp actions preserved");
need((raws.fixture.match(/-0\.0\b/g)||[]).length===(after.match(/-0\.0\b/g)||[]).length,"all original signed-zero numeric lexemes retained");
const result={schema:"heptatorch.public.tensor-main3908.exp-repaired-fixture.v1",
 status:"PASS_EXACT_BOUNDED_SOURCE_FIXTURE_DERIVATION_NATIVE_HOLD",
 complete_read_roster:reads,complete_checks:checks,checks:checks.length,
 complete_before:raws.fixture,complete_after:after,before_identity:pin(raws.fixture),after_identity:pin(after),
 complete_leaf_changes:changes,complete_coordinate_edit:edit,complete_inverse_equals_original:true,
 complete_before_additions:beforeAdditions,complete_after_additions:newAdditions,
 complete_forward_source_uses:forwardUses,complete_original_arithmetic_uses:arithmeticUses,
 complete_extra_fixture_anchor_source_results:extraSourceRows,
 API_candidate:pin(raws.API),profile_candidate:pin(raws.profile),API_and_profile_unchanged:true,
 source_profile_candidate:input.new_source,original_exp_component:input.original_component,
 actual_new_native_image:null,full_binary32_domain_qualified:false,native_executed:false,Torch_executed:false,
 SOURCE_only:true,comparison_tolerance_changed:false,original80_cases_preserved:true,baseline8_preserved:true,
 complete_population:{cases:88,actions:1127,captures:604,grad_actions:206},
 frontend_profile_requires_new_source_and_new_actual_image_before_activation:true,qualification:"HOLD"};
return{result,fixture_raw:after,additions_raw:pretty(newAdditions)};
}