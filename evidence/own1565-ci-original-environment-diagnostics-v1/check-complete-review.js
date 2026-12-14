return function checkEnvironmentDiagnostics(review,U){
"use strict";
function need(x,m){if(!x)throw Error(m);}
function same(a,b){return U.canonical(a)===U.canonical(b);}
const files=new Map(review.complete_files.map(x=>[x.name,x]));
for(const f of files.values()){const p=U.pin(f.text);need(p.bytes===f.bytes&&p.sha256===f.sha256&&p.git_blob_sha1===f.actual_git,"complete leaf identity "+f.name);}
function get(n){need(files.has(n),"missing "+n);return files.get(n).text;}
function inverse(d){let x=d.before.text;for(const e of d.edits){need(x.split(e.before).length===2,"forward unique");x=x.replace(e.before,e.after);}need(x===d.after.text,"whole forward");for(const e of [...d.edits].reverse()){need(x.split(e.after).length===2,"reverse unique");x=x.replace(e.after,e.before);}need(x===d.before.text,"whole reverse");need(same(U.pin(d.before.text),{bytes:d.before.bytes,sha256:d.before.sha256,git_blob_sha1:d.before.git_blob_sha1}),"before identity");}
const d=JSON.parse(get("workflow-complete-derivation.json")),r=JSON.parse(get("receiver-complete-derivation.json"));
inverse(d);inverse(r);need(d.edits.length===8&&r.edits.length===4,"exact edit counts");
need(d.after.text===get("own1565-ci-source-cold-v3-environment-diagnostics.yml")&&r.after.text===get("receive-environment.js"),"whole outputs");
const selection=JSON.parse(get("exact-original-member-selection.json")),dir=JSON.parse(get("original-member-directory.json"));
need(same(U.pin(get("original-member-directory.json")),selection.original_directory),"original directory whole pin");
const paths=selection.paths;need(paths.length===46&&new Set(paths).size===46&&same(paths,[...paths].sort()),"exact paths");
const rows=dir.entries.filter(x=>paths.includes(x.name));need(same(rows,selection.rows)&&rows.every(x=>!x.directory),"exact original rows");
need(rows.reduce((s,x)=>s+x.bytes,0)===2251059,"actual selected extents");
need(selection.whole_ZIP.bytes===42445567&&selection.whole_ZIP.sha256==="43cfd641221c9189db40c76423b500a7d1e975924555de6fa856e904f7915268","original ZIP");
const py=get("inline.py"),wf=d.after.text,marker="          /usr/bin/python3 -I -S -B - <<'PY'\n";
need(wf.split(marker).length===2&&wf.split("          PY\n").length===2,"one inline execution");
const raw=wf.slice(wf.indexOf(marker)+marker.length,wf.lastIndexOf("          PY\n"));
need(raw.split("\n").map(x=>{need(x===""||x.startsWith("          "),"indent");return x===""?"":x.slice(10);}).join("\n")===py,"exact complete inline Python");
for(const p of paths)need(py.includes("        "+JSON.stringify(p)+","),"every exact selected name");
function fns(text){const a=text.split("\n"),o={};for(let i=0;i<a.length;i++){const m=/^def (\w+)\(/.exec(a[i]);if(!m)continue;let j=i+1;while(j<a.length&&(!a[j]||/^\s/.test(a[j])))j++;o[m[1]]=a.slice(i,j).join("\n");}return o;}
const beforeRaw=d.before.text.slice(d.before.text.indexOf(marker)+marker.length,d.before.text.lastIndexOf("          PY\n"));
const beforePy=beforeRaw.split("\n").map(x=>x?x.slice(10):"").join("\n"),a=fns(beforePy),b=fns(py);
need(Object.keys(a).length===12&&Object.keys(b).length===12,"complete12 function catalog");
for(const n of Object.keys(a))if(n!=="diagnostic_paths")need(a[n]===b[n],"whole original function "+n);
need(wf.includes("branches: ['**']")&&wf.includes("actions: read")&&wf.includes("timeout-minutes: 10"),"trigger/permissions/job bound");
need(py.includes("resource.setrlimit(resource.RLIMIT_AS, (536870912, 536870912))")&&py.includes("resource.setrlimit(resource.RLIMIT_CPU, (60, 60))")&&py.includes("signal.alarm(300)"),"same fixed limits");
need(get("receive-environment.js").includes("\\uFEFF?"),"actual BOM handling remains");
return {schema:"heptatorch.own1565.environment-diagnostics.full-static-result.v1",status:"PASS",complete_files:files.size,workflow_edits:8,receiver_edits:4,unchanged_functions:11,selected_files:46,selected_bytes:2251059,original_directory_entries:dir.entries.length,Python_AST_executed:false,workflow_executed:false,product_executed:false};
};