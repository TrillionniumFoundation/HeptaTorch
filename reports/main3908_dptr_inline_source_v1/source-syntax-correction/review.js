function review3908DptrVerifierQuoteCorrection(input,U){
"use strict";const checks=[],N=(ok,name)=>{checks.push({name,pass:!!ok});if(!ok)throw Error(name);},same=(a,b)=>JSON.stringify(a)===JSON.stringify(b),id=x=>U.identity(x);
const before='raise ValueError("main3908 dptr-inline source preflight:  + reason)',after='raise ValueError("main3908 dptr-inline source preflight: " + reason)';
const a=input.complete_before_verify,b=input.complete_after_verify,x=input.complete_before_workflow,y=input.complete_after_workflow;
N(a.split(before).length===2&&b===a.replace(before,after),"exactly one missing closing quote restored");
N(b.replace(after,before)===a,"complete original failed verifier recovered");
N(id(b).bytes===id(a).bytes+1,"only one source byte added");
const old=JSON.parse(x),now=JSON.parse(y),clone=JSON.parse(x),s=clone.jobs.source_preflight.steps[1];
const op=JSON.stringify(id(a)),np=JSON.stringify(id(b));N(s.run.split(op).length===2,"one exact full bootstrap verifier identity");s.run=s.run.replace(op,np);
N(JSON.stringify(clone,null,2)+"\n"===y,"entire workflow differs only in verifier bootstrap pin");
const inv=JSON.parse(y);inv.jobs.source_preflight.steps[1].run=inv.jobs.source_preflight.steps[1].run.replace(np,op);N(JSON.stringify(inv,null,2)+"\n"===x,"whole old workflow inverse");
N(now.jobs.source_preflight.steps.length===7,"same seven workflow steps");
for(let i=0;i<7;i++)if(i!==1)N(same(old.jobs.source_preflight.steps[i],now.jobs.source_preflight.steps[i]),"unchanged complete workflow step "+i);
N(same(old.permissions,now.permissions)&&same(old.on,now.on),"original permissions and triggers");
N(now.jobs.source_preflight.steps[1].run.includes('compile(raw,str(path),"exec",dont_inherit=True,optimize=0)'),"real CPython compile occurs before controller invocation");
N(now.jobs.source_preflight.steps[1].run.indexOf('compile(raw,str(path),"exec"')<now.jobs.source_preflight.steps[1].run.indexOf('verify.py --phase before'),"entire verifier is compiled before source admission");
function quotes(raw){let quote=null,triple=false,escaped=false,comment=false,line=1;for(let i=0;i<raw.length;i++){const c=raw[i];if(c==="\n"){if(quote&&!triple&&!escaped)return{ok:false,line,reason:"unterminated ordinary quoted literal"};if(!quote)comment=false;escaped=false;line++;continue;}if(comment)continue;if(quote){if(escaped){escaped=false;continue;}if(c==="\\"){escaped=true;continue;}if(c===quote){if(triple){if(raw.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else quote=null;}continue;}if(c==="#"){comment=true;continue;}if(c==="'"||c==='"'){quote=c;triple=raw.slice(i,i+3)===c.repeat(3);if(triple)i+=2;}}return{ok:quote===null,line,reason:quote?"unterminated quoted literal":null};}
N(quotes(a).ok===false,"finite lexical reader detects original unterminated literal");
N(quotes(b).ok===true,"corrected verifier has balanced literal boundaries");
for(const row of input.complete_other_python)N(quotes(row.complete_source).ok===true,"finite lexical boundaries "+row.name);
for(const [raw,wanted]of [['x = "ok"\n',true],['x = "bad\n',false],['# "comment\nx=1\n',true],['x = """line\nmore"""\n',true],["x='a\\'b'\n",true],['x="a\\\\b"\n',true]])N(quotes(raw).ok===wanted,"limited lexical control "+JSON.stringify(raw));
N(input.original_ready.blob==="9c77efc2b4296ccb20f77a313f4079c77de10e39","failed original ready remains immutable");
N(input.actual_Python_executed===false,"no fabricated Python compile or native result");
return{schema:"heptatorch.main3908.dptr-inline.verifier-quote-correction-review.v1",status:"PASS_LIMITED_SOURCE_CORRECTION_ONLY",complete_before:{verify:id(a),workflow:id(x)},complete_after:{verify:id(b),workflow:id(y)},complete_checks:checks,checks:checks.length,original_failure:{kind:"confirmed source syntax defect",line:quotes(a).line,actual_CPython_run:false,old_913_scope_did_not_include_Python_syntax:true},original87_source_package_unchanged:true,actual_Python_executed:false,actual_native_executed:false,Python_compile_required_in_first_source_gate:true,qualification:"HOLD"};}