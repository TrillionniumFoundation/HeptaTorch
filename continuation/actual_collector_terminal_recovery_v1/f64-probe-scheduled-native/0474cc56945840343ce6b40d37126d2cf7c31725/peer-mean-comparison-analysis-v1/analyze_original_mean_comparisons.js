function createMeanComparisonAnalyzer(H, contractRaw, sourceBodies) {
"use strict";
const MAX_BYTES=64*1024*1024,MAX_DEPTH=256,MAX_NODES=2000000,MAX_NUMBER_CHARS=4300;
function need(v,message){if(!v)throw new Error("mean-comparison-analysis: "+message);}
const own=(o,k)=>Object.prototype.hasOwnProperty.call(o,k),eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
function identity(raw){return H.identity(raw);}
function id3(p){return {blob_sha:p.blob_sha,bytes:p.bytes,sha256:p.sha256};}
function pointer(parts){return parts.length?"/"+parts.map(x=>String(x).replace(/~/g,"~0").replace(/\//g,"~1")).join("/"):"";}
function parseLossless(raw) {
  need(typeof raw==="string","complete JSON text required");
  const size=identity(raw).bytes;need(size>0&&size<=MAX_BYTES,"new diagnostic whole-file byte budget");
  let at=0,count=0;
  const byteOffsets=new Uint32Array(raw.length+1);
  let total=0;
  for(let i=0;i<raw.length;){byteOffsets[i]=total;const c=raw.charCodeAt(i);
    if(c>=0xd800&&c<=0xdbff&&i+1<raw.length&&raw.charCodeAt(i+1)>=0xdc00&&raw.charCodeAt(i+1)<=0xdfff){byteOffsets[i+1]=total;total+=4;i+=2;}
    else {total+=c<128?1:c<2048?2:3;i++;}}
  byteOffsets[raw.length]=total;need(total===size,"complete UTF8 offset map");
  function ws(){while(at<raw.length&&(" \t\r\n".includes(raw[at])))at++;}
  function node(kind,start,fields){need(++count<=MAX_NODES,"new diagnostic node budget");return Object.assign({kind,start,end:at},fields);}
  function stringNode(){const start=at;need(raw[at++]==='"',"quoted string");
    for(;;){need(at<raw.length,"unterminated string");const c=raw.charCodeAt(at++);
      if(c===34)break;
      need(c>=32,"unescaped control character");
      if(c===92){need(at<raw.length,"incomplete escape");const e=raw[at++];
        if(e==="u"){const h=raw.slice(at,at+4);need(/^[0-9a-fA-F]{4}$/.test(h),"complete unicode escape");at+=4;}
        else need('"\\/bfnrt'.includes(e),"valid JSON escape");}}
    const lexeme=raw.slice(start,at);return node("string",start,{value:JSON.parse(lexeme),lexeme});
  }
  function numberNode(){const start=at;
    if(raw[at]==="-")at++;
    need(at<raw.length,"complete number");
    if(raw[at]==="0")at++;else {need(/[1-9]/.test(raw[at]),"number integer part");while(at<raw.length&&/[0-9]/.test(raw[at]))at++;}
    if(raw[at]==="."){at++;const first=at;while(at<raw.length&&/[0-9]/.test(raw[at]))at++;need(at>first,"fraction has digits");}
    if(raw[at]==="e"||raw[at]==="E"){at++;if(raw[at]==="+"||raw[at]==="-")at++;const first=at;while(at<raw.length&&/[0-9]/.test(raw[at]))at++;need(at>first,"exponent has digits");}
    const lexeme=raw.slice(start,at);need(lexeme.length<=MAX_NUMBER_CHARS,"new diagnostic numeric-token budget");
    const numeric_kind=/[.eE]/.test(lexeme)?"float":"int";
    const value=numeric_kind==="int"?BigInt(lexeme):Number(lexeme);
    need(numeric_kind==="int"||Number.isFinite(value),"nonfinite decimal cannot come from original allow_nan=False writer");
    return node("number",start,{lexeme,numeric_kind,value});
  }
  function value(depth){need(depth<=MAX_DEPTH,"new diagnostic depth budget");ws();const start=at,c=raw[at];
    if(c==='"')return stringNode();
    if(c==="{"){at++;ws();const entries=[],lookup=new Map();if(raw[at]!=="}"){for(;;){ws();need(raw[at]==='"',"object key is string");const key=stringNode();need(!lookup.has(key.value),"duplicate decoded JSON key");ws();need(raw[at++]===":","object colon");const child=value(depth+1);const entry={key:key.value,key_lexeme:key.lexeme,key_start:key.start,key_end:key.end,value:child};entries.push(entry);lookup.set(key.value,child);ws();if(raw[at]!==",")break;at++;}}
      need(raw[at++]==="}","object closing brace");return node("object",start,{entries,lookup});}
    if(c==="["){at++;ws();const items=[];if(raw[at]!=="]"){for(;;){items.push(value(depth+1));ws();if(raw[at]!==",")break;at++;}}need(raw[at++]==="]","array closing bracket");return node("array",start,{items});}
    for(const [token,kind,val] of [["true","boolean",true],["false","boolean",false],["null","null",null]])if(raw.slice(at,at+token.length)===token){at+=token.length;return node(kind,start,{value:val,lexeme:token});}
    need(c==="-"||(typeof c==="string"&&/[0-9]/.test(c)),"JSON value token");return numberNode();
  }
  const root=value(0);ws();need(at===raw.length,"no trailing JSON content");
  return {raw,root,byteOffsets,node_count:count,identity:identity(raw)};
}

function get(n,k){need(n&&n.kind==="object"&&n.lookup.has(k),"required object field "+k);return n.lookup.get(k);}
function text(n){need(n.kind==="string","string field");return n.value;}
function truth(n){need(n.kind==="boolean","boolean field");return n.value;}
function smallInt(n){need(n.kind==="number"&&n.numeric_kind==="int"&&n.value>=-9007199254740991n&&n.value<=9007199254740991n,"exact small integer field");return Number(n.value);}
function keys(n,expected,label){need(n.kind==="object"&&eq([...n.lookup.keys()].sort(),expected.slice().sort()),"exact "+label+" fields");}
function items(n){need(n.kind==="array","array field");return n.items;}
function numeric(n){return n.kind==="number"||n.kind==="boolean";}
function numericEqual(a,b){const av=a.kind==="boolean"?(a.value?1n:0n):a.value,bv=b.kind==="boolean"?(b.value?1n:0n):b.value;
  if(typeof av===typeof bv)return av===bv;
  const f=typeof av==="number"?av:bv,i=typeof av==="bigint"?av:bv;
  return Number.isFinite(f)&&Number.isInteger(f)&&BigInt(f)===i;
}
function pythonEqual(a,b) {
  if(numeric(a)&&numeric(b))return numericEqual(a,b);
  if(a.kind!==b.kind)return false;
  if(a.kind==="null")return true;
  if(a.kind==="string"||a.kind==="boolean")return a.value===b.value;
  if(a.kind==="array")return a.items.length===b.items.length&&a.items.every((x,i)=>pythonEqual(x,b.items[i]));
  if(a.kind==="object")return a.lookup.size===b.lookup.size&&a.entries.every(e=>b.lookup.has(e.key)&&pythonEqual(e.value,b.lookup.get(e.key)));
  throw Error("unknown JSON kind");
}
function typedValueEqual(a,b) {
  if(a.kind!==b.kind)return false;
  if(a.kind==="number")return a.numeric_kind===b.numeric_kind&&a.lexeme===b.lexeme;
  if(a.kind==="null")return true;
  if(a.kind==="string"||a.kind==="boolean")return a.value===b.value;
  if(a.kind==="array")return a.items.length===b.items.length&&a.items.every((x,i)=>typedValueEqual(x,b.items[i]));
  if(a.kind==="object")return a.lookup.size===b.lookup.size&&a.entries.every(e=>b.lookup.has(e.key)&&typedValueEqual(e.value,b.lookup.get(e.key)));
  return false;
}
function binary64Hex(value){const v=new DataView(new ArrayBuffer(8));v.setFloat64(0,value,false);return v.getUint32(0,false).toString(16).padStart(8,"0")+v.getUint32(4,false).toString(16).padStart(8,"0");}
function describe(doc,n,path) {
  if(!n)return {present:false,json_pointer:pointer(path)};
  const out={present:true,json_pointer:pointer(path),kind:n.kind,original_JSON:doc.raw.slice(n.start,n.end),
    original_UTF16_range:[n.start,n.end],original_UTF8_byte_range:[doc.byteOffsets[n.start],doc.byteOffsets[n.end]]};
  if(n.kind==="number"){out.numeric_kind=n.numeric_kind;out.original_number_lexeme=n.lexeme;
    if(n.numeric_kind==="int"){out.exact_integer_decimal=n.value.toString();out.exceeds_JS_safe_integer=n.value>9007199254740991n||n.value< -9007199254740991n;}
    else {out.JSON_float_decode_binary64_big_endian=binary64Hex(n.value);out.JSON_float_decode_negative_zero=Object.is(n.value,-0);}
  }else if(n.kind==="string"||n.kind==="boolean"||n.kind==="null")out.decoded_value=n.value;
  return out;
}
function walk(n,path,fn){fn(n,path);if(n.kind==="array")for(let i=0;i<n.items.length;i++)walk(n.items[i],[...path,i],fn);else if(n.kind==="object")for(const e of n.entries)walk(e.value,[...path,e.key],fn);}
function differences(doc,a,b,ap,bp) {
  const leaves=[],structures=[],representations=[];
  function missing(n,path,nativeSide,otherPath){walk(n,path,(v,p)=>{if(v.kind==="array"&&v.items.length||v.kind==="object"&&v.entries.length)return;const rel=p.slice(path.length);leaves.push({reason:nativeSide?"missing_Torch_leaf":"missing_native_leaf",native:nativeSide?describe(doc,v,p):describe(doc,null,[...otherPath,...rel]),Torch:nativeSide?describe(doc,null,[...otherPath,...rel]):describe(doc,v,p)});});}
  function scan(x,y,xp,yp){
    if(!x){missing(y,yp,false,xp);return;}if(!y){missing(x,xp,true,yp);return;}
    if(x.kind==="object"&&y.kind==="object"){const ks=[...x.lookup.keys(),...[...y.lookup.keys()].filter(k=>!x.lookup.has(k))];for(const k of ks)scan(x.lookup.get(k),y.lookup.get(k),[...xp,k],[...yp,k]);return;}
    if(x.kind==="array"&&y.kind==="array"){for(let i=0;i<Math.max(x.items.length,y.items.length);i++)scan(x.items[i],y.items[i],[...xp,i],[...yp,i]);return;}
    const xc=x.kind==="object"||x.kind==="array",yc=y.kind==="object"||y.kind==="array";
    if(xc||yc){
      structures.push({reason:"container_kind_mismatch",native:describe(doc,x,xp),Torch:describe(doc,y,yp)});
      if(xc&&yc){
        const children=n=>n.kind==="array"?n.items.map((v,i)=>[String(i),i,v]):n.entries.map(e=>[e.key,e.key,e.value]);
        const xl=children(x),yl=children(y),xm=new Map(xl.map(e=>[e[0],e])),ym=new Map(yl.map(e=>[e[0],e]));
        if(xl.length===0&&yl.length===0)leaves.push({reason:"different_empty_container_kinds",native:describe(doc,x,xp),Torch:describe(doc,y,yp)});
        else for(const k of [...xm.keys(),...[...ym.keys()].filter(k=>!xm.has(k))]){
          const xx=xm.get(k),yy=ym.get(k);scan(xx&&xx[2],yy&&yy[2],[...xp,xx?xx[1]:k],[...yp,yy?yy[1]:k]);}
      }else {
        leaves.push({reason:"scalar_or_null_vs_container",native:describe(doc,x,xp),Torch:describe(doc,y,yp)});
        const container=xc?x:y,base=xc?xp:yp,other=xc?yp:xp;
        const children=container.kind==="array"?container.items.map((v,i)=>[i,v]):container.entries.map(e=>[e.key,e.value]);
        for(const [key,child] of children)missing(child,[...base,key],xc,[...other,key]);
      }
      return;
    }
    const equal=pythonEqual(x,y),strict=typedValueEqual(x,y),record={reason:"unequal_original_leaf",native:describe(doc,x,xp),Torch:describe(doc,y,yp)};
    if(!equal)leaves.push(record);
    else if(!strict||doc.raw.slice(x.start,x.end)!==doc.raw.slice(y.start,y.end))representations.push({...record,reason:"different_JSON_representation_equal_under_original_Python_comparator",original_Python_equality:true});
  }
  scan(a,b,ap,bp);return {unequal_leaves:leaves,structural_differences:structures,equal_value_representation_differences:representations};
}

need(typeof contractRaw==="string","whole analysis contract raw");
const contract=JSON.parse(contractRaw),contractIdentity=identity(contractRaw);
need(contract.schema==="heptatorch.strict-mean-comparison-analyzer-contract.v1","fixed analysis contract schema");
const sourceRoles=["core_suite","public_suite","core_plan","public_plan","core_fixture","public_fixture","core_driver","public_driver"];
need(eq(Object.keys(contract.sources),sourceRoles)&&eq(Object.keys(sourceBodies),sourceRoles),"exact eight whole original source roles");
const sourceCensus=[];
for(const role of sourceRoles){need(typeof sourceBodies[role]==="string"&&eq(identity(sourceBodies[role]),id3(contract.sources[role])),"whole source three identities "+role);sourceCensus.push({role,pin:contract.sources[role],whole:true});}
function pinEqual(a,b){return a&&b&&a.path===b.path&&eq(id3(a),id3(b));}
const CF=JSON.parse(sourceBodies.core_fixture),PF=JSON.parse(sourceBodies.public_fixture);
need(pinEqual(CF.programs.suite,contract.sources.core_suite)&&pinEqual(CF.plan,contract.sources.core_plan)&&pinEqual(CF.programs.driver,contract.sources.core_driver),"original core producer fixture bindings");
need(pinEqual(PF.programs.suite,contract.sources.core_suite)&&pinEqual(PF.programs.public_suite,contract.sources.public_suite)&&pinEqual(PF.plan,contract.sources.core_plan)&&pinEqual(PF.public_plan,contract.sources.public_plan)&&pinEqual(PF.programs.driver,contract.sources.public_driver),"original public producer fixture bindings");
function originalDef(raw,name){const lines=raw.split("\n"),i=lines.findIndex(s=>s.startsWith("def "+name+"("));need(i>=0,"original whole function "+name);let j=i+1;while(j<lines.length&&(!lines[j].trim()||/^\s/.test(lines[j])))j++;return lines.slice(i,j).join("\n")+"\n";}
for(const f of contract.complete_original_functions)need(eq(identity(originalDef(sourceBodies[f.role],f.name)),f.identity),"whole original callable source "+f.role+"."+f.name);
const planDoc=parseLossless(sourceBodies.core_plan),publicPlanDoc=parseLossless(sourceBodies.public_plan);
const coreNames=items(get(planDoc.root,"expected_case_names")).map(text),publicNames=items(get(publicPlanDoc.root,"public_paired")).map(x=>text(get(x,"name")));
need(coreNames.length===71&&new Set(coreNames).size===71&&smallInt(get(planDoc.root,"paired_case_count"))===71,"all71 original names");
need(publicNames.length===4&&new Set(publicNames).size===4&&eq(items(get(publicPlanDoc.root,"call_forms")).map(text),["tensor","functional"]),"all4 public names and two exact call forms");
const roster=[
 {role:"core_mean/a",kind:"core",side:"a",call_form:null},
 {role:"core_mean/b",kind:"core",side:"b",call_form:null},
 {role:"public_mean_tensor/a",kind:"public",side:"a",call_form:"tensor"},
 {role:"public_mean_tensor/b",kind:"public",side:"b",call_form:"tensor"},
 {role:"public_mean_functional/a",kind:"public",side:"a",call_form:"functional"},
 {role:"public_mean_functional/b",kind:"public",side:"b",call_form:"functional"}];
need(eq(contract.report_roster,roster),"fixed six original comparison roles");
const coreKeys=["schema","status","complete_comparisons","finite_infinity_signed_zero_original_bits_compared","NaN_class_only_in_comparison_original_payloads_retained_in_reports","tolerance_used","source_predictions_used_as_oracle","full_F64_mean_equivalence_claimed"];
const publicKeys=["schema","status","public_call_form","complete_comparisons","complete_original_AD_comparison","original_71_case_comparator_unchanged","tolerance_used","source_predictions_used_as_oracle","NaN_class_only_original_payloads_retained","full_F64_mean_equivalence_claimed"];
function compareDocument(doc,node,kind,form,prefix,collect) {
 keys(node,kind==="core"?coreKeys:publicKeys,"original "+kind+" comparison");
 const schema=kind==="core"?"heptatorch.f64.mean-ad.strict-paired-comparison.v1":"heptatorch.f64.mean-ad.public-entry-comparison.v1";
 const pass=kind==="core"?"PASS_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES":"PASS_COMPLETE_EXACT_PUBLIC_MEAN_CASES";
 const fail=kind==="core"?"FAIL_COMPLETE_EXACT_FIXED_F64_MEAN_AD_CASES":"FAIL_COMPLETE_EXACT_PUBLIC_MEAN_CASES";
 need(text(get(node,"schema"))===schema,"exact original comparison schema");
 for(const k of ["tolerance_used","source_predictions_used_as_oracle","full_F64_mean_equivalence_claimed"])need(truth(get(node,k))===false,"original no-qualification flag "+k);
 if(kind==="core"){need(truth(get(node,"finite_infinity_signed_zero_original_bits_compared"))===true&&truth(get(node,"NaN_class_only_in_comparison_original_payloads_retained_in_reports"))===true,"original finite bits and NaN comparison scope");}
 else {need(text(get(node,"public_call_form"))===form&&truth(get(node,"original_71_case_comparator_unchanged"))===true&&truth(get(node,"NaN_class_only_original_payloads_retained"))===true,"exact public call form and original comparator flags");}
 const expected=kind==="core"?coreNames:[...publicNames,...coreNames],rows=items(get(node,"complete_comparisons")),analysis=[];
 need(rows.length===expected.length,"entire original comparison population");
 for(let i=0;i<rows.length;i++){
  const row=rows[i],name=expected[i],rp=[...prefix,"complete_comparisons",i];keys(row,["ordinal","name","equal","complete_native","complete_Torch"],"comparison row");
  need(smallInt(get(row,"ordinal"))===i&&text(get(row,"name"))===name,"original case order and integer ordinal "+i);
  const native=get(row,"complete_native"),torch=get(row,"complete_Torch");
  for(const pair of [native,torch]){keys(pair,["name","status","observed"],"complete original observed row");need(text(get(pair,"name"))===name&&text(get(pair,"status"))==="PASS"&&get(pair,"observed").kind==="object","complete original locally passed row");}
  const actual=pythonEqual(native,torch),claimed=truth(get(row,"equal"));need(actual===claimed,"stored equal flag reproduces exact original Python JSON-value equality "+name);
  if(collect){const d=differences(doc,native,torch,[...rp,"complete_native"],[...rp,"complete_Torch"]);need(actual===(d.unequal_leaves.length===0&&d.structural_differences.length===0),"complete leaf/structure enumeration agrees with original equality "+name);
   analysis.push({ordinal:i,name,original_equal:claimed,original_row_identity:identity(doc.raw.slice(row.start,row.end)),native_original_row:{json_pointer:pointer([...rp,"complete_native"]),original_UTF8_byte_range:[doc.byteOffsets[native.start],doc.byteOffsets[native.end]],complete_original_subtree_identity:identity(doc.raw.slice(native.start,native.end))},Torch_original_row:{json_pointer:pointer([...rp,"complete_Torch"]),original_UTF8_byte_range:[doc.byteOffsets[torch.start],doc.byteOffsets[torch.end]],complete_original_subtree_identity:identity(doc.raw.slice(torch.start,torch.end))},...d});}
 }
 const originalStatus=text(get(node,"status")),all=rows.every(r=>truth(get(r,"equal")));
 need(originalStatus===(all?pass:fail),"original complete PASS/FAIL state remains exactly justified");
 const links=[];
 let nestedStatus=null;
 if(kind==="public"){
  const nested=get(node,"complete_original_AD_comparison"),nestedPrefix=[...prefix,"complete_original_AD_comparison"];
  const inner=compareDocument(doc,nested,"core",null,nestedPrefix,false);nestedStatus=inner.status;
  for(let i=0;i<71;i++){
   const outer=rows[i+4],within=inner.rows[i];
   for(const key of ["name","equal","complete_native","complete_Torch"])need(typedValueEqual(get(outer,key),get(within,key)),"entire public/nested original71 alias including numeric lexemes "+i+"/"+key);
   links.push({case_name:coreNames[i],outer_ordinal:i+4,original_AD_ordinal:i,outer_JSON_pointer:pointer([...prefix,"complete_comparisons",i+4]),nested_JSON_pointer:pointer([...nestedPrefix,"complete_comparisons",i]),complete_values_types_and_numeric_lexemes_equal:true});
  }
 }
 return {schema,status:originalStatus,rows,analysis,nested_status:nestedStatus,original_AD_row_links:links,all_rows_equal:all};
}

function analyzeBound(manifest,manifestEvidence,reportBodies,synthetic) {
 need(manifest&&manifest.schema==="heptatorch.six-original-mean-comparison-analysis-input.v1","exact bound report-input schema");
 need(eq(Object.keys(manifest).sort(),["analysis_contract","evidence_kind","original_run","reports","schema"]),"exact report manifest fields");
 need(manifest.evidence_kind===(synthetic?"SYNTHETIC_TEST_ONLY":"ACTUAL_RETAINED_ORIGINAL_REPORTS"),"explicit original/synthetic evidence kind");
 need(eq(manifest.original_run,synthetic?{run_id:"SYNTHETIC_TEST_ONLY",job_id:"SYNTHETIC_TEST_ONLY",head_sha:"SYNTHETIC_TEST_ONLY"}:contract.original_run),"fixed original run binding");
 need(manifest.analysis_contract&&manifest.analysis_contract.path===contract.self_path&&eq(id3(manifest.analysis_contract),contractIdentity),"whole fixed analysis contract binding");
 need(Array.isArray(manifest.reports)&&manifest.reports.length===6&&eq(manifest.reports.map(x=>x.role),roster.map(x=>x.role))&&eq(Object.keys(reportBodies),roster.map(x=>x.role)),"exact six report role order");
 const analyzed=[];
 let totalBytes=0;
 for(let index=0;index<6;index++){
  const role=roster[index],record=manifest.reports[index],raw=reportBodies[role.role];
  need(eq(Object.keys(record).sort(),["original_identity","original_relative_path","retention","role"]),"exact fixed report binding fields");
  need(record.original_identity&&eq(Object.keys(record.original_identity).sort(),["blob_sha","bytes","sha256"]),"exact original three-identity fields");
  need(typeof raw==="string"&&record.original_identity&&Number.isSafeInteger(record.original_identity.bytes)&&record.original_identity.bytes>0&&record.original_identity.bytes<=MAX_BYTES&&/^[0-9a-f]{40}$/.test(record.original_identity.blob_sha)&&/^[0-9a-f]{64}$/.test(record.original_identity.sha256),"complete bounded original report identity");
  need(eq(identity(raw),id3(record.original_identity)),"whole actual report three identities "+role.role);
  need(typeof record.original_relative_path==="string"&&!record.original_relative_path.startsWith("/")&&!record.original_relative_path.includes("\\")&&!record.original_relative_path.split("/").includes("..")&&record.original_relative_path.split("/").pop()==="comparison-"+role.side+".json","fixed original side basename from retained mapping");
  need(record.retention&&record.retention.evidence_kind===(synthetic?"SYNTHETIC_TEST_ONLY":"IMMUTABLE_GIT_ORIGINAL_BYTES"),"explicit retained source provenance");
  need(eq(Object.keys(record.retention).sort(),synthetic?["description","evidence_kind"]:["complete_original_bytes_read","evidence_kind","original_identity_not_recomputed_as_expected","original_receipt_pins"]),"exact retained metadata fields");
  if(!synthetic){need(record.retention.complete_original_bytes_read===true&&record.retention.original_identity_not_recomputed_as_expected===true&&Array.isArray(record.retention.original_receipt_pins)&&record.retention.original_receipt_pins.length>0,"whole original custody mapping supplied by root");
    for(const p of record.retention.original_receipt_pins)need(eq(Object.keys(p).sort(),["blob_sha","bytes","path","sha256"])&&typeof p.path==="string"&&!p.path.startsWith("/")&&!p.path.split("/").includes("..")&&Number.isSafeInteger(p.bytes)&&p.bytes>0&&/^[0-9a-f]{40}$/.test(p.blob_sha)&&/^[0-9a-f]{64}$/.test(p.sha256),"fixed retained receipt pin");}
  totalBytes+=record.original_identity.bytes;need(totalBytes<=6*MAX_BYTES,"new diagnostic six-file aggregate budget");
  const doc=parseLossless(raw),comparison=compareDocument(doc,doc.root,role.kind,role.call_form,[],true),numbers=[],bits=[],nanClasses=[];
  const bitKeys=new Set(["ieee_little_endian","original_ieee_little_endian","complete_original_logical_hex","complete_original_physical_storage_hex","logical_hex","physical_storage_hex"]);
  walk(doc.root,[],(node,path)=>{
    if(node.kind==="number")numbers.push({json_pointer:pointer(path),numeric_kind:node.numeric_kind,original_number_lexeme:node.lexeme,original_UTF8_byte_range:[doc.byteOffsets[node.start],doc.byteOffsets[node.end]],exceeds_JS_safe_integer:node.numeric_kind==="int"&&(node.value>9007199254740991n||node.value< -9007199254740991n)});
    if(node.kind==="string"&&bitKeys.has(path[path.length-1])){need(/^(?:[0-9a-f]{2})*$/.test(node.value),"original complete lowercase hex bytes");if(path[path.length-1]==="ieee_little_endian"||path[path.length-1]==="original_ieee_little_endian")need(node.value.length===8||node.value.length===16,"complete original IEEE32 or IEEE64 word");bits.push({json_pointer:pointer(path),original_hex_string:node.value,decoded_value:node.value,original_JSON:doc.raw.slice(node.start,node.end),original_UTF8_byte_range:[doc.byteOffsets[node.start],doc.byteOffsets[node.end]]});}
    if(node.kind==="object"&&node.lookup.has("class")&&get(node,"class").kind==="string"&&text(get(node,"class"))==="nan")nanClasses.push({json_pointer:pointer(path),original_JSON:doc.raw.slice(node.start,node.end),original_payload_present_here:node.lookup.has("original_ieee_little_endian")});
  });
  analyzed.push({role:role.role,kind:role.kind,side_from_fixed_retained_mapping:role.side,public_call_form:role.call_form,
    original_relative_path:record.original_relative_path,complete_original_identity:id3(record.original_identity),retention:record.retention,
    original_schema:comparison.schema,original_status:comparison.status,original_comparison_status_unchanged:true,
    original_row_count:comparison.rows.length,original_unequal_rows:comparison.analysis.filter(x=>!x.original_equal).length,
    unequal_leaf_count:comparison.analysis.reduce((n,x)=>n+x.unequal_leaves.length,0),structural_difference_count:comparison.analysis.reduce((n,x)=>n+x.structural_differences.length,0),
    equal_value_representation_difference_count:comparison.analysis.reduce((n,x)=>n+x.equal_value_representation_differences.length,0),
    complete_row_analysis:comparison.analysis,complete_original_AD_status:comparison.nested_status,complete_original_AD_row_links:comparison.original_AD_row_links,
    complete_original_numeric_token_census:numbers,unsafe_integer_token_count:numbers.filter(x=>x.exceeds_JS_safe_integer===true).length,
    complete_original_bit_string_census:bits,NaN_comparison_class_nodes:nanClasses,
    NaN_payload_not_in_comparison_not_reconstructed:true,complete_JSON_parse_nodes:doc.node_count});
 }
 need(analyzed.reduce((n,x)=>n+x.original_row_count,0)===442&&analyzed.reduce((n,x)=>n+x.complete_original_AD_row_links.length,0)===284,"all2x71+4x75 rows and4x71 nested aliases");
 return {schema:"heptatorch.lossless-original-mean-comparison-analysis.v1",
   status:synthetic?"SYNTHETIC_ANALYZER_TEST_OUTPUT_NOT_ACTUAL_NATIVE_EVIDENCE":"COMPLETE_DIAGNOSTIC_OF_SIX_RETAINED_ORIGINAL_COMPARISONS",
   evidence_kind:manifest.evidence_kind,original_run:manifest.original_run,input_manifest:manifestEvidence,
   analysis_contract_identity:contractIdentity,complete_original_source_census:sourceCensus,
   original_core_case_order:coreNames,original_public_case_order:publicNames,
   original_report_count:6,complete_original_report_bytes:totalBytes,top_level_comparison_rows:442,nested_original_AD_aliases:284,
   reports_with_original_FAIL_status:analyzed.filter(x=>x.original_status.startsWith("FAIL_")).length,
   total_unequal_rows:analyzed.reduce((n,x)=>n+x.original_unequal_rows,0),
   total_unequal_leaves:analyzed.reduce((n,x)=>n+x.unequal_leaf_count,0),
   complete_reports:analyzed,
   analysis_rules:{original_Python_JSON_value_equality_reproduced:true,numeric_integer_comparison_uses_BigInt:true,
     all_numeric_lexemes_preserved:true,all_present_bit_strings_preserved:true,no_tolerance:true,no_CPU_or_AVX_cause_inference:true,
     original_verdicts_preserved:true,side_labels_are_bound_by_input_manifest_not_report_self_fields:true,
     nested_public_original71_rows_require_exact_types_values_and_numeric_lexemes:true},
   limits:{actual_reports_read:!synthetic,actual_native_executed_by_analyzer:false,actual_Torch_executed_by_analyzer:false,
     actual_HIA_executed_by_analyzer:false,numerical_qualification_granted:false,full_PyTorch_qualification:false,
     original_observation_reports_outside_six_comparisons_not_read:true,NaN_payloads_missing_from_comparison_not_reconstructed:true,
     network_actions_performed_by_analyzer:false,refs_modified:false}};
}
function analyzeActual(manifestPin,manifestRaw,reportBodies) {
 need(manifestPin&&typeof manifestPin.path==="string"&&eq(identity(manifestRaw),id3(manifestPin)),"whole root-bound actual input manifest identity");
 const parsed=parseLossless(manifestRaw);need(parsed.root.kind==="object","whole actual manifest JSON object");
 const manifest=JSON.parse(manifestRaw);
 return analyzeBound(manifest,{pin:manifestPin,whole:true},reportBodies,false);
}
function analyzeSynthetic(manifest,reportBodies) {
 return analyzeBound(manifest,{kind:"SYNTHETIC_GENERATOR_OUTPUT",complete_generated_manifest_identity:identity(JSON.stringify(manifest,null,2)+"\n"),whole:true},reportBodies,true);
}
return {parseLossless,pythonEqual,typedValueEqual,describe,differences,analyzeActual,analyzeSynthetic,
 source_census:sourceCensus,core_names:coreNames,public_names:publicNames,roster,
 contract_identity:contractIdentity,limits:{maximum_original_file_bytes:MAX_BYTES,maximum_depth:MAX_DEPTH,maximum_nodes:MAX_NODES,maximum_number_token_characters:MAX_NUMBER_CHARS}};
}
