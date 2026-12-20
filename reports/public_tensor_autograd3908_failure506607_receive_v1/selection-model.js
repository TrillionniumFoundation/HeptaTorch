function reviewAutograd506607SelectionModel(cfg, production, U) {
 const checks=[], tests=[],need=(v,label)=>{if(!v)throw Error(label);checks.push({label,pass:true});};
 const select=(c,m)=>{
  if(JSON.stringify(c)!==JSON.stringify(cfg))throw Error("fixed complete selector configuration");
  const j=c.journal_selection,regular=Object.keys(m).filter(p=>m[p].kind==="file"),all=new Set(regular);
  const roots=regular.filter(p=>p.startsWith(j.prefix)&&p.endsWith("/runtime.json")).map(p=>p.slice(0,-13)).sort();
  if(roots.length!==3||new Set(roots).size!==3||roots.some(p=>!p.slice(j.prefix.length)||p.slice(j.prefix.length).includes("/")))throw Error("three immediate journal roots");
  const chosen=new Set(c.selected_exact_paths);
  for(const root of roots)for(const suffix of j.required_suffixes)chosen.add(root+"/"+suffix);
  if([...chosen].some(p=>!all.has(p)))throw Error("all required originals");
  for(const p of regular)if(c.selected_prefixes.some(q=>p.startsWith(q)))chosen.add(p);
  for(const root of roots)for(const suffix of j.optional_suffixes)if(all.has(root+"/"+suffix))chosen.add(root+"/"+suffix);
  return [...chosen].sort();
 };
 const members=Object.fromEntries(cfg.selected_exact_paths.map(p=>[p,{kind:"file",size:0}]));
 const j=cfg.journal_selection;
 for(let n=0;n<3;n++)for(const s of [...j.required_suffixes,...j.optional_suffixes])members[j.prefix+"explicit-non-native-session-"+n+"/"+s]={kind:"file",size:0};
 const excluded=[j.prefix+"explicit-non-native-session-0/session/owner-program","runner-temp/hia-public-tensor-autograd-main3908/autograd/a/actual/captures/0.json","runner-temp/hia-public-tensor-autograd-main3908-native/public-cli.json"];
 for(const p of excluded)members[p]={kind:"file",size:1};
 const complete=select(cfg,members);need(complete.length===44&&excluded.every(p=>!complete.includes(p)),"44 complete metadata fixtures and three excluded unrelated bodies");
 tests.push({name:"all44",complete_selected:complete,NON_NATIVE:true});
 const reduced=Object.fromEntries(Object.entries(members).filter(([p])=>!j.optional_suffixes.some(s=>p.endsWith("/"+s))));
 const required=select(cfg,reduced);need(required.length===35,"all35 required files without genuinely optional diagnostics");
 tests.push({name:"required35",complete_selected:required,NON_NATIVE:true});
 for(const label of ["missing-owner","missing-wire","symlink-wire","fourth-root","nested-root","changed-contract"]){
  const m=JSON.parse(JSON.stringify(members)),c=JSON.parse(JSON.stringify(cfg));
  const p=j.prefix+"explicit-non-native-session-0/";
  if(label==="missing-owner")delete m[c.selected_exact_paths[2]];
  if(label==="missing-wire")delete m[p+"session/requests.frames.bin"];
  if(label==="symlink-wire")m[p+"session/responses.frames.bin"].kind="symlink";
  if(label==="fourth-root")m[j.prefix+"extra/runtime.json"]={kind:"file"};
  if(label==="nested-root"){const old=j.prefix+"explicit-non-native-session-2/runtime.json";m[j.prefix+"nested/extra/runtime.json"]=m[old];delete m[old];}
  if(label==="changed-contract")c.selected_prefixes=["runner-temp/"];
  let failure;try{select(c,m);}catch(e){failure=e.message;}need(typeof failure==="string","reject "+label);
  tests.push({name:label,refused:true,complete_error:failure,NON_NATIVE:true});
 }
 const root=cfg.directory+"/",lock=JSON.parse(production[root+"source-lock.json"]);
 for(const [name,p]of Object.entries(lock.files))need(JSON.stringify(U.identity(production[root+name]))===JSON.stringify(p),"whole source lock "+name);
 need(Object.keys(lock.files).length===14&&Object.keys(production).length===16,"exact final directory and workflow population");
 return{schema:"heptatorch.autograd506607.source-selection-model.v1",status:"PASS_NON_NATIVE_METADATA_MODEL",complete_checks:checks,complete_controls:tests,source_check_count:checks.length,positive_count:2,refusal_count:6,actual_Python_executed:false,actual_archive_read:false,actual_native_executed:false,actual_first_rejected_wire_frame:null};
}