function completePythonDefinitions(raw){
 const lines=raw.match(/[^\n]*\n|[^\n]+$/g)||[],st=[];let offset=0,quote=null,triple=false,depth=0,continued=false;
 for(const line of lines){
  const wasOpen=quote!==null||depth!==0||continued;
  if(!wasOpen&&line.trim()&&!line.trimStart().startsWith("#")){
   if(/^\t/.test(line))throw Error("tab-indented Python outside declared source subset");
   st.push({offset,indent:/^ */.exec(line)[0].length,line});
  }
  continued=false;let last="";
  for(let i=0;i<line.length;i++){const c=line[i];
   if(quote){if(c==="\\"){i++;continue;}if(triple){if(line.slice(i,i+3)===quote.repeat(3)){quote=null;triple=false;i+=2;}}else if(c===quote)quote=null;continue;}
   if(c==="#")break;
   if(c==="'"||c==='"'){quote=c;triple=line.slice(i,i+3)===c.repeat(3);if(triple)i+=2;continue;}
   if("([{".includes(c))depth++;else if(")]}".includes(c))depth--;
   if(!/\s/.test(c))last=c;
  }
  if(depth<0)throw Error("unbalanced known Python source");
  continued=!quote&&last==="\\";
  offset+=line.length;
 }
 if(quote||depth||continued)throw Error("incomplete known Python source");
 const parents=[],counts={},result=[];
 for(let i=0;i<st.length;i++){const s=st[i],m=/^ *(?:(async) )?(def|class) ([A-Za-z_][A-Za-z_0-9]*)[(:]/.exec(s.line);
  if(!m)continue;while(parents.length&&parents.at(-1).indent>=s.indent)parents.pop();
  const base=[...parents.map(x=>x.name),m[3]].join("."),occ=(counts[base]=(counts[base]||0)+1),name=base+(occ>1?"#"+occ:"");
  let start=s.offset,k=i-1;while(k>=0&&st[k].indent===s.indent&&/^ *@/.test(st[k].line)){start=st[k].offset;k--;}
  let end=raw.length;for(let j=i+1;j<st.length;j++){if(st[j].indent<=s.indent){end=st[j].offset;break;}}
  while(end>start&&/\s/.test(raw[end-1]))end--;
  if(raw[end]==="\n")end++;
  result.push({name,base,kind:m[2],indent:s.indent,start,end,body:raw.slice(start,end)});
  parents.push({name:m[3],indent:s.indent});
 }
 return result;
}
async function runMainF32Current86PublicClientReview(IO,H){
 const INPUT={"path":"continuation/main_f32_current86_client_union_v1/input.json","blob_sha":"2f50cf40daf1f3c8bb488aee540c26561b4e5212","bytes":73022,"sha256":"af1aea9d3068f8bc3637e550a1768b574c8c5266ecdd1a36cd609e048997c1cf"},PARENT_ENTRY={"path":"continuation/main_f32_current86_source_union_v1/review_entry.js","blob_sha":"5555c45de5bdffe98d7ef4b23cc8877537a98533","bytes":1349,"sha256":"e5cff2350f18605e36a552eadee08e53af485bbba5c9a27210e14af815cb45d5"};
 const checks=[],reads=new Map(),raws=new Map(),id3=p=>({blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256});
 const equal=(a,b)=>{if(a===b)return true;if(a===null||b===null||typeof a!==typeof b)return false;if(Array.isArray(a)||Array.isArray(b))return Array.isArray(a)&&Array.isArray(b)&&a.length===b.length&&a.every((x,i)=>equal(x,b[i]));if(typeof a==="object"){const x=Object.keys(a).sort(),y=Object.keys(b).sort();return equal(x,y)&&x.every(k=>equal(a[k],b[k]));}return false;};
 const need=(ok,label)=>{if(!ok)throw Error(label);checks.push(label);};
 async function read(pin){const raw=await IO.read(pin);need(equal(H.identity(raw),id3(pin)),"whole complete3ID:"+pin.path);reads.set(pin.path+"\0"+pin.blob_sha,pin);raws.set(pin.path,raw);return raw;}
 const I=JSON.parse(await read(INPUT)),parentCode=await read(PARENT_ENTRY);
 const parent=await Function(parentCode+";return runMainF32Current86UnionEntry")()(IO,H);
 need(parent.status==="PASS_COMPLETE_ROOT_REPLAY"&&parent.public_API_merge_complete===false,"original complete SOURCE union replay retains original boundary");
 need(I.schema==="heptatorch.main-f32-current86-client-union.input.v1"&&I.profile==="main-f32-current86-public-source-v1","separate public SOURCE successor");
 need(I.file_count===245&&I.files.length===245&&new Set(I.files.map(p=>p.path)).size===245&&I.full_file_bytes===I.files.reduce((n,p)=>n+p.bytes,0),"complete245 dependency census");
 for(let i=0;i<I.files.length;i+=8){const pins=I.files.slice(i,i+8),results=await Promise.allSettled(pins.map(p=>IO.read(p)));for(let j=0;j<pins.length;j++){if(results[j].status!=="fulfilled")throw results[j].reason;const p=pins[j],raw=results[j].value;need(equal(H.identity(raw),id3(p)),"whole runtime:"+p.path);reads.set(p.path+"\0"+p.blob_sha,p);raws.set(p.path,raw);}}
 const fixed=p=>{const r=raws.get(p.path);need(typeof r==="string"&&equal(H.identity(r),id3(p)),"complete fixed role:"+p.path);return r;};
 const D=JSON.parse(fixed(I.derivation)),UI=JSON.parse(fixed(I.parent_input)),UR=JSON.parse(fixed(I.parent_ready));
 need(equal(I.parent_program,UI.program)&&equal(D.parent_source_program,I.parent_program)&&equal(D.parent_source_input,I.parent_input)&&equal(D.parent_source_ready,I.parent_ready),"exact frozen parent producer and input roles");
 need(equal(UR.program,I.parent_program)&&equal(UR.input,I.parent_input)&&UR.source_summary.functions===4393&&UR.source_summary.units===64&&UR.source_summary.external_calls===24362,"parent READY pins and counts");
 const SD=JSON.parse(fixed(UI.derivation));
 need(equal(SD.after_runtime,D.source_runtime)&&equal(I.source_runtime,D.source_runtime)&&D.source_bytes_unchanged===true,"unchanged4393 HIA runtime");
 for(const p of UI.files){const q=I.files.find(x=>x.path===p.path);need(q&&equal(q,p),"all227 frozen HIA runtime pins retained");}
 const main={},current={},after={};
 for(const [name,row] of Object.entries(D.origins)){
   let offset=0;main[name]=row.main.parts.map(part=>{need(part.offset===offset,"complete main client part interval");const raw=fixed(part.pin);offset+=part.pin.bytes;return raw;}).join("");
   current[name]=fixed(row.current86);
   need(equal(H.identity(main[name]),D.main_client14[name])&&equal(H.identity(current[name]),D.current86_client14[name]),"both complete parent14 identities:"+name);
 }
 need(Object.keys(main).length===14&&equal(Object.keys(main).sort(),Object.keys(current).sort())&&equal(Object.keys(main).sort(),Object.keys(D.selection).sort()),"exact two parent14 path sets");
 for(const [name,side] of Object.entries(D.selection)){
   need(["main","current","merged_main_plus_current"].includes(side),"fixed selection domain");
   if(side==="merged_main_plus_current"){
     need(name==="heptatorch/_tensor.py"&&D.tensor.operations.length===11,"only Tensor literal composition");
     let raw=main[name];
     for(const op of D.tensor.operations){need(op.count===1&&op.before&&op.after&&op.before!==op.after&&raw.split(op.before).length===2,"exact full before literal:"+op.label);const next=raw.replace(op.before,op.after);need(next.split(op.after).length===2&&next.replace(op.after,op.before)===raw,"exact local full inverse:"+op.label);raw=next;}
     let inverse=raw;for(const op of [...D.tensor.operations].reverse()){need(inverse.split(op.after).length===2,"unique reverse literal");inverse=inverse.replace(op.after,op.before);}need(inverse===main[name],"whole Tensor inverse equals main");after[name]=raw;
   }else after[name]=(side==="main"?main:current)[name];
   need(equal(H.identity(after[name]),D.after_client14[name]),"whole merged client identity:"+name);
 }
 for(const row of D.after_files)need(fixed(row.pin)===after[row.name],"whole published after file equals derivation");
 need(D.after_files.length===14&&new Set(D.after_files.map(x=>x.name)).size===14,"complete published14");
 const changedMain=Object.keys(after).filter(n=>after[n]!==main[n]),changedCurrent=Object.keys(after).filter(n=>after[n]!==current[n]);
 need(equal(changedMain,D.changed_from_main)&&changedMain.length===5&&equal(changedCurrent,D.changed_from_current86)&&changedCurrent.length===4,"exact five-main/four-current changed files");
 const amain={"heptatorch/_rankn.py":["metadata"],"heptatorch/_tensor.py":["Tensor.backward","Tensor._binary","Tensor.__neg__","Tensor.abs","Tensor.clone","Tensor.__bool__"]};
 const acurrent={"heptatorch/_functional.py":["hardswish","mish","_normalization_f32"],"heptatorch/_tensor.py":["Tensor._saved_failure_message","Tensor.backward"],"heptatorch/nn.py":["Module._load_from_state_dict","Module.load_state_dict","Module.load_state_dict.load","Hardswish.extra_repr"]};
 const files=[];
 for(const name of Object.keys(after).sort()){
   const a=completePythonDefinitions(main[name]),b=completePythonDefinitions(current[name]),q=completePythonDefinitions(after[name]);
   const make=x=>new Map(x.filter(n=>n.kind==="def").map(n=>[n.name,n])),A=make(a),B=make(b),Q=make(q);
   need(equal([...Q.keys()].sort(),[...new Set([...A.keys(),...B.keys()])].sort()),"complete function union:"+name);
   need(equal(q.filter(n=>n.kind==="class").map(n=>n.name).sort(),[...new Set([...a,...b].filter(n=>n.kind==="class").map(n=>n.name))].sort()),"complete class union:"+name);
   const da=[...A.keys()].filter(n=>A.get(n).body!==Q.get(n).body).sort(),db=[...B.keys()].filter(n=>B.get(n).body!==Q.get(n).body).sort();
   need(equal(da,(amain[name]||[]).slice().sort())&&equal(db,(acurrent[name]||[]).slice().sort()),"only explicit complete body resolutions:"+name);
   const functions=[];
   for(const [n,r] of Q){const ar=A.get(n),br=B.get(n);functions.push({name:n,after:H.identity(r.body),main:ar?H.identity(ar.body):null,current86:br?H.identity(br.body):null,main_equal:!!ar&&ar.body===r.body,current86_equal:!!br&&br.body===r.body});}
   files.push({name,main:H.identity(main[name]),current86:H.identity(current[name]),after:H.identity(after[name]),main_functions:A.size,current86_functions:B.size,after_functions:Q.size,main_changed:da,current86_changed:db,complete_functions:functions});
 }
 const tensorFiles=files.find(x=>x.name==="heptatorch/_tensor.py");
 need(tensorFiles.after_functions===220&&tensorFiles.complete_functions.filter(x=>x.current86_equal).length===212&&tensorFiles.complete_functions.filter(x=>x.main_equal).length===166,"complete Tensor function populations");
 const tensor=after["heptatorch/_tensor.py"],aTensor=new Map(completePythonDefinitions(main["heptatorch/_tensor.py"]).map(x=>[x.name,x])),bTensor=new Map(completePythonDefinitions(current["heptatorch/_tensor.py"]).map(x=>[x.name,x])),qTensor=new Map(completePythonDefinitions(tensor).map(x=>[x.name,x]));
 let backward=qTensor.get("Tensor.backward").body;
 const nh='    def backward(self, gradient=None, *, retain_graph=None, create_graph=False, inputs=None):\n        retain = 0 if retain_graph is None else _flag(retain_graph, "retain_graph")\n';
 const mh='    def backward(self, gradient=None, *, retain_graph=False, create_graph=False):\n        retain = _flag(retain_graph, "retain_graph")\n';
 const dispatch='        if inputs is not None:\n            return self._backward_inputs(gradient, retain, inputs)\n';
 need(backward.startsWith(nh)&&backward.split(dispatch).length===2,"exact existing current backward declaration and dispatch");
 backward=backward.replace(nh,mh).replace(dispatch,"");
 need(backward===aTensor.get("Tensor.backward").body,"whole main backward body preserved after removing current entry delta");
 need(qTensor.get("Tensor._backward_inputs").body===bTensor.get("Tensor._backward_inputs").body,"whole current ordered retain helper");
 need(qTensor.get("Tensor._saved_failure_message").body===aTensor.get("Tensor._saved_failure_message").body,"complete main Saved source formatting kept");
 const slots=/^    __slots__ = .*_native_selfmul_partial_backward.*$/m;
 need(slots.exec(tensor)?.[0]===slots.exec(main["heptatorch/_tensor.py"])?.[0]&&tensor.includes("__hash__ = object.__hash__"),"main normalization slot and existing current identity hash");
 const gradientMap=raw=>{const m=/_GRAD_NODE_TYPES = \{[\s\S]*?\n\}/.exec(raw);return m?.[0];};
 need(gradientMap(tensor)===gradientMap(main["heptatorch/_tensor.py"]),"main complete original grad-node mapping");
 for(const m of main["heptatorch/_tensor.py"].matchAll(/^_GRAD_NODE_TYPES\[\d+\] = [A-Za-z_][A-Za-z_0-9]*$/gm))need(tensor.includes(m[0]),"main additional grad-node mapping retained");
 need(after["heptatorch/optim.py"]===main["heptatorch/optim.py"]&&main["heptatorch/optim.py"].startsWith(current["heptatorch/optim.py"])&&!after["heptatorch/optim.py"].includes("class AdamW"),"SGD whole prefix, main Adam, no AdamW increment");
 function exports(raw){const all=[];for(const m of raw.matchAll(/^__all__\s*(?:=|\+=)\s*\[([\s\S]*?)\]/gm))for(const s of m[1].matchAll(/["']([A-Za-z_][A-Za-z_0-9]*)["']/g))all.push(s[1]);for(const m of raw.matchAll(/^__all__\.append\(["']([A-Za-z_][A-Za-z_0-9]*)["']\)/gm))all.push(m[1]);return all;}
 const exported={};for(const name of ["heptatorch/__init__.py","heptatorch/nn.py","heptatorch/optim.py"]){const ma=exports(main[name]),cu=exports(current[name]),af=exports(after[name]);need(equal([...new Set(af)].sort(),[...new Set([...ma,...cu])].sort()),"complete public exports union:"+name);exported[name]=af;}
 const program=fixed(I.program),parentProgram=fixed(I.parent_program);
 for(const name of ["require","identity","initial_read","module"]){const a=completePythonDefinitions(program).find(n=>n.name===name),b=completePythonDefinitions(parentProgram).find(n=>n.name===name);need(a&&b&&a.body===b.body,"original complete IO helper retained:"+name);}
 need(program.includes("parent = U.read_source(root, R, UI, upin, recovery_output, source_output)")&&program.includes('raw == R.encode(value) and R.same(R.decode(raw), value)')&&program.includes('source82_byte_unchanged')&&program.includes('compile(raw, name, "exec")')&&program.includes('spec.loader.exec_module(value)'),"production full parent/read/compile/import gates present");
 need(program.includes('require(set(Q) == set(A) | set(B)')&&program.includes("after_functions")&&program.includes('source82", source'),"production AST and unchanged source82 readback are executed");
 const all=[...reads.values()].sort((a,b)=>a.path.localeCompare(b.path)||a.blob_sha.localeCompare(b.blob_sha));
 return {schema:"heptatorch.main-f32-current86-client-union.hosted-review.v1",status:"PASS_COMPLETE_PUBLIC_SOURCE_COMPOSITION_HOSTED_REVIEW",input:INPUT,program:I.program,derivation:I.derivation,parent_entry:PARENT_ENTRY,parent_replay:parent,check_count:checks.length,whole_read_count:all.length,whole_read_bytes:all.reduce((n,p)=>n+p.bytes,0),whole_reads:all,source_runtime:D.source_runtime,source82_byte_unchanged:true,source_functions:4393,source_modules:64,source_external_calls:24362,client14_bytes:Object.values(after).reduce((n,r)=>n+H.identity(r).bytes,0),complete_file_and_function_bindings:files,changed_from_main:changedMain,changed_from_current86:changedCurrent,public_exports:exported,Tensor_current_only_methods_added:48,Tensor_complete_current_functions_preserved:212,Tensor_complete_main_functions_preserved:166,source_public_client_merge_complete:true,actual_CPython:false,actual_compiler:false,actual_linker:false,actual_native:false,actual_Torch:false,numerical_qualification:false,compatibility_qualification:false,qualification_transferred:false,AdamW_added:false,old_logs_or_artifacts_requested:false,refs_written:false};
}
