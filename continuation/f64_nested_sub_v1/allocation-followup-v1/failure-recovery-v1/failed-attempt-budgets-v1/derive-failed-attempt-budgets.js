function deriveAllocationFailedAttemptBudgets(I,B,H){
"use strict";
const checks=[];function need(x,n){checks.push({name:n,passed:!!x});if(!x)throw Error(n);}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function id(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function read(p){const r=B[p.blob_sha];need(typeof r==="string","whole before available "+p.path);need(eq(H.identity(r),id(p)),"whole before identities "+p.path);return r;}
function apply(raw,edits,name){let out=raw;for(const [n,e] of edits.entries()){need(out.slice(e.offset,e.offset+e.before.length)===e.before,name+" forward literal "+n);out=out.slice(0,e.offset)+e.after+out.slice(e.offset+e.before.length);}let inverse=out;for(let n=edits.length-1;n>=0;n--){const e=edits[n];need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,name+" inverse literal "+n);inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}need(inverse===raw,name+" whole inverse");return {before_body:raw,after_body:out,edits,inverse_body:inverse};}
function defs(raw){const m=[...raw.matchAll(/^(?:def|class)\s+([A-Za-z_]\w*)[\s(:]/gm)];return m.map((x,i)=>({name:x[1],body:raw.slice(x.index,m[i+1]?.index??raw.length)}));}
need(I.schema==="heptatorch.allocation-recovery.failed-attempt-budget-input.v1","fixed input schema");
const sourceBefore=read(I.before.program),inputBefore=read(I.before.input),yamlBefore=read(I.before.workflow);
need(I.source_edits.length===15,"exact fifteen source edits");
const source=apply(sourceBefore,I.source_edits,"source");
need(eq(H.identity(source.after_body),id(I.after.program)),"full after program identity");
const input=JSON.parse(inputBefore),updated=JSON.parse(inputBefore);
updated.program_identity=H.identity(source.after_body);
const inputAfter=JSON.stringify(updated,null,2)+"\n";
need(eq(H.identity(inputAfter),id(I.after.input)),"full after input identity");
const back=JSON.parse(inputAfter);back.program_identity=input.program_identity;
need(JSON.stringify(back,null,2)+"\n"===inputBefore,"whole JSON inverse");
for(const field of Object.keys(input).filter(k=>k!=="program_identity"))
 need(eq(updated[field],input[field]),"unchanged fixed input field "+field);
need(eq(updated.limits,input.limits)&&updated.limits.max_member_bytes===16777216
 &&updated.limits.max_selected_bytes===67108864&&updated.limits.max_transferred_bytes===134217728
 &&updated.limits.max_single_range_bytes===33554432&&updated.limits.max_requests===256,
 "all original 16/64/128/32 MiB and request limits unchanged");
need(updated.selectors.length===9&&updated.required_roles.length===3,"nine original roles and three mandatory reports");
need(I.workflow_edits.length===3,"three workflow SHA literals only");
const yaml=apply(yamlBefore,I.workflow_edits,"workflow");
need(eq(H.identity(yaml.after_body),id(I.after.workflow)),"whole after workflow identity");
need(yaml.after_body.includes(I.after.program.sha256)&&(yaml.after_body.split(I.after.input.sha256).length-1)===2,"workflow complete identities actual caller");
const old=defs(sourceBefore),after=defs(source.after_body),oldMap=Object.fromEntries(old.map(x=>[x.name,x.body]));
need(eq(old.map(x=>x.name),after.map(x=>x.name)),"original complete definition population and order");
const changed=after.filter(x=>x.body!==oldMap[x.name]).map(x=>x.name);
need(eq(changed,["RangeFile","selected_members","selftest","main"]),"only four scoped complete definitions change");
const unchanged=[];
for(const row of after.filter(x=>!changed.includes(x.name))){need(row.body===oldMap[row.name],"complete original helper unchanged "+row.name);unchanged.push({name:row.name,identity:H.identity(row.body)});}
const bodies=Object.fromEntries(after.map(x=>[x.name,x.body]));
need(bodies.response_range.includes("response.read(end - start + 2)"),"actual maximum HTTP body read includes length plus one");
need(bodies.RangeFile.includes("reserved = length + 1"),"reserve exact maximum body read before fetch");
need(bodies.RangeFile.indexOf("self.attempts.append(attempt)")<bodies.RangeFile.indexOf("raw = self.fetch(left, right - 1)"),"request slot consumed before fetch");
need(bodies.RangeFile.indexOf("self.reserved_body_bytes += reserved")<bodies.RangeFile.indexOf("raw = self.fetch(left, right - 1)"),"full read reservation before fetch");
need(bodies.RangeFile.includes('self.reserved_body_bytes + reserved <= self.limits["max_transferred_bytes"]'),"failed reservations retain total budget");
need(bodies.RangeFile.includes('len(self.attempts) < self.limits["max_requests"]'),"failed attempts retain request slot");
need(bodies.RangeFile.includes('reserved <= self.limits["max_single_range_bytes"]'),"probe included in unchanged single-request limit");
need(bodies.RangeFile.includes('"failed exact range is not retried"'),"failed exact ranges not retried");
need(bodies.RangeFile.indexOf("self.transferred += length")>bodies.RangeFile.indexOf('need(type(raw) is bytes and len(raw) == length'),"confirmed transferred remains successful complete responses");
need(bodies.selected_members.indexOf("attempted += info.file_size")<bodies.selected_members.indexOf('with archive.open(info, "r")'),"selected member budget reserved before open");
need(bodies.selected_members.includes('if attempted + info.file_size > limits["max_selected_bytes"]'),"failed CRC budget never refunded");
need(bodies.selected_members.indexOf("total += len(raw)")>bodies.selected_members.indexOf('retained = save(output /'),"complete selected bytes require complete saved bytes");
need(bodies.selected_members.indexOf('save(output / "selection-index.json"')<bodies.selected_members.indexOf('with archive.open(info, "r")'),"whole metadata precedes all member attempts");
need(bodies.main.includes('set(config["required_roles"]) <= present'),"three required reports remain mandatory");
need(bodies.main.includes('report["actual_archive_bytes_transferred"] = reader.transferred'),"old successful transfer fact retained");
for(const field of ["complete_HTTP_range_attempts","requested_HTTP_range_bytes","reserved_HTTP_response_read_bytes","HTTP_attempt_count","transferred_bytes_are_confirmed_successes_only"])
 need(bodies.main.includes('report["'+field+'"]'),"separate actual diagnostic field "+field);
need(bodies.selftest.includes('damaged[central+16:central+20] = (expected_crc ^ 1).to_bytes(4, "little")'),"real DEFLATED ZIP with deliberately bad CRC control");
need(bodies.selftest.includes('opened == ["fixed/crc-first.bin", "fixed/last-small.bin"]'),"actual ZipFile.open spy excludes over-budget member");
need(bodies.selftest.includes('observed["attempted_selected_bytes"] == 48')&&bodies.selftest.includes('observed["complete_selected_bytes"] == 16'),"actual CRC-control expected attempted and complete bytes");
need(bodies.selftest.includes('calls == [(0, 3), (4, 7)]')&&bodies.selftest.includes("reader.reserved_body_bytes == 10"),"failed fetch control checks exact attempts and reservations");
need(bodies.selftest.includes("request_reader.reserved_body_bytes == 5")&&bodies.selftest.includes("probe_calls == []"),"failed request slots and length-plus-one bound controlled");
return {schema:"heptatorch.allocation-recovery.failed-attempt-budget-complete-derivation.v1",
status:"PASS_FINITE_SOURCE_CONSTRUCTION_PENDING_ACTUAL_SELFTEST",
checks,checks_passed:checks.length,outputs:[
 {path:I.after.program.path,...H.identity(source.after_body),body:source.after_body},
 {path:I.after.input.path,...H.identity(inputAfter),body:inputAfter},
 {path:I.after.workflow.path,...H.identity(yaml.after_body),body:yaml.after_body}],
complete_source_forward_inverse:source,
complete_input_forward_inverse:{before_body:inputBefore,after_body:inputAfter,inverse_body:inputBefore,only_changed_field:"program_identity"},
complete_workflow_forward_inverse:yaml,
unchanged_complete_original_helpers:unchanged,
diagnostic_scope:"Only failed-attempt resource accounting and its real selftest cases change. Original URLs, redirect policy, token boundary, selected roles, mandatory report identities and budgets remain fixed. Old successful 206 observations are not modified.",
HTTP_accounting:"Requested range length plus the existing one-byte overlong-response probe is reserved before every request. Failures consume reservations and request slots. Confirmed complete responses alone remain in transferred/ranges.",
member_accounting:"Declared uncompressed bytes are reserved before every eligible ZIP open; CRC/save failures do not refund them. Completed selected bytes count only complete saved original bodies.",
validation:{actual_CPython:false,actual_HTTP:false,actual_ZIP_selftest:false,actual_native:false,actual_Torch:false}};
}