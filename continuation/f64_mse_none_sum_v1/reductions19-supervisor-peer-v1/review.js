return async function reviewSupervisor19(input,read,U,G){
const checks=[],bodies={};
function need(ok,label){if(!ok)throw Error(label);checks.push(label);}
function identity(raw,p,label){const id=U.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256&&G(raw,U)===p.blob_sha,label);}
function fn(raw,name){const i=raw.indexOf("def "+name+"(");need(i>=0,"complete function "+name);const j=raw.indexOf("\ndef ",i+1);return raw.slice(i,j<0?raw.length:j);}
function replace(raw,e,label){const count=raw.split(e.before).length-1;need(count===(e.count||1),label+" exact occurrence");return raw.split(e.before).join(e.after);}
for(const p of input.complete_inputs){const raw=await read(p);identity(raw,p,"whole input "+p.role);bodies[p.role]=raw;}
const d=JSON.parse(bodies.supervisor_derivation),s=bodies.supervisor_R2,parent=bodies.parent_supervisor;
identity(d.before.complete_utf8,d.before,"complete before identity");identity(d.after.complete_utf8,d.after,"complete after identity");
need(d.before.complete_utf8===parent,"derivation entire parent exact");
need(d.after.complete_utf8===s,"derivation entire R2 exact");
let v=parent;for(let i=0;i<d.literal_edits.length;i++)v=replace(v,d.literal_edits[i],"whole forward "+i);
need(d.literal_edits.length===4&&v===s,"four edits complete forward");
for(let i=d.literal_edits.length-1;i>=0;i--){const e=d.literal_edits[i];v=replace(v,{before:e.after,after:e.before},"whole inverse "+i);}
need(v===parent,"complete original supervisor restored");
let h=fn(parent,"read_reference_custody");
for(let i=0;i<d.reference_reader_literal_edits.length;i++)h=replace(h,d.reference_reader_literal_edits[i],"reference custody "+i);
need(d.reference_reader_literal_edits.length===8&&h===fn(s,"read_reference_custody"),"only eight exact reference-role edits");
for(const n of ["source_inputs","complete_error"])need(fn(s,n)===fn(bodies.worker,n),"same complete worker "+n);
need(fn(s,"read_fact")===fn(parent,"read_fact"),"entire original physical reader unchanged");
const prior=d.prior_unpublished_draft;identity(bodies.supervisor,prior,"whole prior draft");
need(replace(bodies.supervisor,prior.delta,"inventory order delta")===s,"only complete relative-string inventory-order fix");
need(s.includes('C.need(sorted(actual)==sorted(custody["complete_files"]),'),"complete directory equality retains census");
need(s.includes('and fact["path"]==str(path)')||s.includes('C.need(fact["path"]==str(path) and C.whole'),"directory physical path still bound");
need(s.includes('gate.prior_populations(C,inputs,parent,roots[0],roots[1],proof)'),"exact predecessor delegate signature");
need(s.includes('rows=gate.prior_populations')&&s.includes('type(rows) is list and len(rows)==2'),"both original predecessor populations required");
need(s.includes('[(population,label) for population in ("mse","shared") for label in ("a","b","reference")]'),"all six original MSE processes retained");
need(s.includes('mse["actual_comparisons"]==32')&&s.includes('mse["original135_comparisons"]==270 and mse["separate126_comparisons"]==252'),"original 270 plus 252 plus 32 populations preserved");
need(s.includes('parent["public_installation_contract"]==execution["public_installation_contract"]')&&s.includes('and parent["native_contract"]==execution["native_contract"]'),"same installation and native declaration required");
need(s.includes('C.decode(saved)')&&s.includes('saved==C.encode(value)'),"new family strict decode plus full original encoded-byte equality");
need(s.includes('C.whole(fact["path"],fact["identity"])[1]==fact and saved==C.encode(value)'),"new family complete physical readback retained");
need(s.indexOf('family["complete_result_receipt"]=fact')>s.indexOf('saved==C.encode(value)'),"family receipt accepted only after complete comparison");
need(s.includes('value=C.decode(inputs.read(child/"report.json"))'),"worker comparison starts from strict decoded child JSON");
need(s.includes('value==process_row["complete_worker_terminal_before_validation"]'),"two complete decoded child observations compared");
need(s.includes('retention["complete_original_return"]==complete'),"whole retained original collector return preserved");
need(s.includes('process_row["complete_return"]=receipt')&&s.includes('process_row["complete_process_primary"]=complete_error(error)'),"complete original process return and primary retained");
need(s.includes('("complete_original_runner",process_root/"runner.json")')&&s.includes('("complete_worker_terminal_before_validation",child/"report.json")'),"both runner and child terminal retained");
need(s.includes('if process_primary is None and retention_primary is not None:\n                    raise retention_primary'),"secondary retention cannot replace known original process primary");
need(s.includes('process_primary.add_note("whole process retention also failed: "+repr(error))'),"secondary retention failure remains attached");
need(s.includes('primary.add_note("complete nineteen-case report/custody persistence also failed: "+repr(error))'),"final persistence preserves original primary");
need(s.includes('S.execute(argv,process_root,600,cwd=ROOT)')&&s.includes('H.supervise(S,argv,process_root,600,ROOT,bound)'),"native and fixed reference keep original 600-second supervisors");
need(s.includes('prepared.read_native(C,inputs,J,W,owner_root,')&&s.includes('prepared.compare(reference,*cold,binding,report["complete_comparison_retention"])'),"real wire and comparator interfaces used");
need(s.includes('len(compared["complete_checks"])==38')&&s.includes('numeric_tolerance_added"] is False'),"all 38 exact comparisons and no added tolerance");
need(s.includes('report["complete_observer_inputs_after"]=prepared.recheck()'),"complete observer sources rechecked after actual work");
need(s.includes('after=A.admit(')&&s.includes('C.need(after==proof'),"same full native admission reapplied");
need(bodies.entry.includes('def read_native(self, C, inputs, J, W, owner_root, complete, binding):'),"actual Prepared read_native signature");
need(bodies.entry.includes('def compare(self, reference, cold_a, cold_b, binding, retained):'),"actual Prepared compare signature");
need(bodies.entry.includes('retained["complete_original_return"] = value')&&bodies.entry.indexOf('retained["complete_original_return"] = value')<bodies.entry.indexOf('retained["complete_inputs_after"] = self.recheck()'),"Prepared original return retained before final recheck");
need(bodies.readback.includes('complete_original_Owner=wire.portable(owner)'),"complete Owner bytes encoded by existing portable reader");
need(bodies.readback.includes('MSE_calls_per_cold=21')&&bodies.readback.includes('backward_calls_per_cold=20')&&bodies.readback.includes('Saved_refusals_per_cold=3'),"comparator actual counts match supervisor");
need(s.includes('42ebaa636859069bc93ecabded86488273bcca2fc864e5c88e82445582f65fc1'),"whole installation common identity");
return {schema:"heptatorch.reductions19.supervisor-r2.finite-peer.v1",status:"PASS_FINITE_SOURCE_INTERFACE_ONLY_PENDING_FINAL_EXECUTION_BINDINGS",
checks,check_count:checks.length,complete_inputs:input.complete_inputs,
reviewed_source:input.complete_inputs.find(p=>p.role==="supervisor_R2"),
findings:[
"Four complete parent-to-R2 edits and eight narrower original custody role edits reverse exactly.",
"The complete new family result is strictly decoded and compared as original encoded bytes with unchanged physical-fact validation.",
"Read-worker and predecessor comparisons receive strict-decoded complete JSON, not original tuple-bearing in-memory observations.",
"All original270/252/32 and new38 comparisons remain distinct; one exact installation/source/native proof is required.",
"Original subprocess return/primary and both runner/child terminals are retained before success validation; failure notes preserve the primary.",
"No additional confirmed blocker in the reviewed actual Prepared/Owner/custody interfaces."
],
pending:["Final execution declaration and derived parent_execution_contract/parent_mse_gate identities were not supplied for this peer; final role/pin closure remains to be reviewed.","No CPython, Torch, native compiler, numerical population or original graph was executed."],
actual_CPython:false,actual_native:false,actual_Torch:false,refs_written:false};
};