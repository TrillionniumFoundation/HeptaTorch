function verifyBoolColdPackage(p,h,canonical){
 const need=(x,m)=>{if(!x)throw Error(m);},pin=t=>{const b=h.utf8(t);return{bytes:b.length,sha256:h.sha256(b),git_blob_sha1:h.gitBlob(b)};};
 const pins={
  parent_workflow:{bytes:13719,sha256:"237f53588a890cdaba60a7448e5a9cf5df65aa25ef26d5d9e2050d960460c317"},
  workflow:{bytes:14005,sha256:"6960680b93b1ed27c374d26093fb4294bd6c1b6a778f7e81849cfb7b7400f0b7"},
  parent_helper:{bytes:37470,sha256:"154142fc14eee190965698a85380c9caa8e388d970eab686685619778f17fc90"},
  helper:{bytes:37505,sha256:"f2141b59e2d56e9fa91fb01b2fe83a0cd4b44ab42632bf9fa3cb8c9bb4ebc484"},
  parent_source:{bytes:6412437,sha256:"c068b18d6ac8c921d5b596874ce5d4e85b27cee13084cb6b2655931f76e6ba26"},
  source:{bytes:6413558,sha256:"7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a"},
  dense:{bytes:11810,sha256:"66eadfec4aaf0c5f67f9856689bf65d4cee8ce5703f785d13fa72f12b21fcf0b"}};
 for(const [name,spec]of Object.entries(pins)){const x=pin(p[name]);need(x.bytes===spec.bytes&&x.sha256===spec.sha256,"whole "+name);}
 const generated=eval("("+p.generator+")")(p.parent_workflow,pin(p.helper));
 need(generated.text===p.workflow&&generated.whole_inverse&&canonical(generated.edits)===canonical(p.edits),"complete workflow generation and14 reverse edits");
 let inverse=p.workflow;for(const e of [...p.edits].reverse()){need(inverse.split(e.after).length-1===e.count,"full workflow reverse site count");inverse=inverse.split(e.after).join(e.before);}need(inverse===p.parent_workflow,"whole workflow reverse bytes");
 const hr=h.losslessJson(p.helper_review);need(hr.before.text===p.parent_helper&&hr.after.text===p.helper,"helper complete recorded endpoints");
 let forward=hr.before.text;for(const e of hr.edits){need(forward.split(e.before).length===2,"single complete helper edit");forward=forward.replace(e.before,e.after);}need(forward===p.helper,"all4 complete helper forward edits");
 let back=p.helper;for(const e of [...hr.edits].reverse()){need(back.split(e.after).length===2,"single helper inverse");back=back.replace(e.after,e.before);}need(back===p.parent_helper,"complete helper inverse");
 function functions(t,re,last){const matches=[...t.matchAll(re)],out={};for(let i=0;i<matches.length;i++){const start=matches[i].index,end=i+1<matches.length?matches[i+1].index:(last===undefined?t.length:last);need(!Object.hasOwn(out,matches[i][1]),"unique full function");out[matches[i][1]]=t.slice(start,end);}return out;}
 const pyLast=t=>t.indexOf("\nif __name__")>=0?t.indexOf("\nif __name__")+1:t.length;
 const hp=functions(p.parent_helper,/^def ([A-Za-z_]\w*)\(/gm,pyLast(p.parent_helper)),hn=functions(p.helper,/^def ([A-Za-z_]\w*)\(/gm,pyLast(p.helper));
 need(canonical(Object.keys(hp))===canonical(Object.keys(hn)),"same complete Python function names");
 const unchanged=[];for(const name of Object.keys(hp)){if(name==="verify_source")need(hp[name]!==hn[name],"only helper policy body changes");else{need(hp[name]===hn[name],"complete helper function unchanged "+name);unchanged.push(name);}}need(unchanged.length===13,"all13 helpers retained");
 const old=functions(p.parent_source,/^fn ([A-Za-z_]\w*)\(/gm),now=functions(p.source,/^fn ([A-Za-z_]\w*)\(/gm);
 need(Object.keys(old).length===2044&&canonical(Object.keys(old))===canonical(Object.keys(now)),"same2044 complete HIA declaration order");
 const changed=Object.keys(old).filter(name=>old[name]!==now[name]);need(canonical(changed)===canonical(["rankn_transpose_copy_dense"]),"sole dense full body change");
 need(old.typed_autograd217_backward===now.typed_autograd217_backward,"repaired ADcaller retained");
 const at=p.parent_source.indexOf("fn rankn_transpose_copy_dense("),before=p.parent_source.slice(at,at+10689);
 need(pin(before).sha256==="a7c048020feb05fadbb29b3a0488db98138a8d070a120595f8e2fc4f0a58a00b","exact original dense complete body");
 need(p.parent_source.split(before).length===2&&p.source.split(p.dense).length===2&&p.parent_source.replace(before,p.dense)===p.source&&p.source.replace(p.dense,before)===p.parent_source,"whole HIA single body forward inverse");
 const expected=t=>{const m=/^          expected = (\{.*\})$/m.exec(t);need(m,"entire workflow source table");return JSON.parse(m[1]);};
 const a=expected(p.parent_workflow),b=expected(p.workflow),stable=Object.keys(a).filter(k=>canonical(a[k])===canonical(b[k]??null));
 need(Object.keys(a).length===15&&Object.keys(b).length===15&&stable.length===12&&Object.keys(b).filter(k=>k.endsWith(".py")).length===11,"15 exact sources and11 AST modules;12 unchanged");
 for(const [path,key]of [["tools/ci/transpose_bool2044_cold_discovery_v1/build.py","helper"],["tools/current_runtime/transpose_copy168_bool2044_v1/aggregate.hepta","source"],["tools/current_runtime/transpose_copy168_bool2044_v1/dense.hepta","dense"]]){const pp=pin(p[key]);need(canonical(b[path])===canonical([pp.bytes,pp.sha256]),"new whole source table endpoint "+path);}
 const segment=(t,start,end)=>{const i=t.indexOf(start),j=t.indexOf(end,i);need(i>=0&&j>i,"fixed section");return t.slice(i,j);};
 need(segment(p.parent_helper,"FIXED = {","ARCHIVE = ")===segment(p.helper,"FIXED = {","ARCHIVE = "),"nine original fixed sources unchanged");
 need(segment(p.parent_helper,"ARCHIVE = ","FIXED_BASE = ")===segment(p.helper,"ARCHIVE = ","FIXED_BASE = "),"complete archive/toolchain/process/backend limits unchanged");
 for(const s of ["runs-on: ubuntu-24.04","timeout-minutes: 90","branches: [codex/hia-native-20261210-closure]","cancel-in-progress: false","contents: read","steps.evidence.outcome == 'failure'","len(binding['artifacts']) == 117","pair['compared_files'] == 117","pair['shared_artifact_inodes_rejected']","pair['receipts_independently_bound']"])need(p.workflow.includes(s),"retained workflow gate "+s);
 need((p.workflow.match(/--source-sha256 "7658d895045f6e1ea2b57c6814a1defffacb865be81cb7f939bc58c187ee069a" --source-bytes 6413558/g)||[]).length===2,"two actual cold commands same frozen source");
 need(!p.workflow.includes("97fa28c104a41353418fc58435fcba5f630fc156853e0863568caf54889c1349"),"no inherited or guessed ELF identity");
 return{schema:"heptatorch.transpose2044-bool-cold-static.v1",status:"PASS_COMPLETE_SOURCE_BINDINGS_AND_REVERSES",workflow:pin(p.workflow),helper:pin(p.helper),source:pin(p.source),dense:pin(p.dense),workflow_edits:p.edits.length,helper_edits:hr.edits.length,unchanged_helpers:unchanged,source_functions:2044,unchanged_full_HIA_bodies:2043,changed_function:changed[0],ADcaller_retained:true,workflow_source_count:15,workflow_Python_AST_planned:11,workflow_unchanged_source_bindings:12,objects_per_build:37,links_per_build:1,builds:2,complete_artifacts_per_build:117,observed_ELF:null,Python_AST_executed:false,official_HIA_parser_executed:false,cold_executed:false,native_executed:false,Torch_executed:false,limits_lowered:false};
}