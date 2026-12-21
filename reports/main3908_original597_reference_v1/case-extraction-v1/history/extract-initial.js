function extractOriginal597Specs(referenceRaw, suiteRaw, U, G, parseLossless) {
"use strict";
const REFERENCE={bytes:22502680,sha256:"f300e92e6c3f5e090d34ac87a83b8e677aec99895d797d4c4c9d27b38fe20fcf"};
const SUITE={bytes:1459217,sha256:"e90a90867567d6e0a29136fcdd79883c884489c100f7174d745b04dd3ef211b6"};
const OLD_POPULATION={bytes:4685651,sha256:"0465dbd76b18ffdf5daa22afcf86d937a4b6951931e8b6f355dadb703601d2f3"};
let checks=0;
function need(ok,message){checks++;if(!ok)throw new Error("original597 case extraction: "+message);}
function same(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function exact(raw,pin,label){need(typeof raw==="string"&&same(U.identity(raw),pin),label+" complete raw identity");}
exact(referenceRaw,REFERENCE,"reference");exact(suiteRaw,SUITE,"suite");
need(!/[^\x00-\x7f]/.test(referenceRaw),"original report ASCII makes byte/character ranges identical");
const suite=parseLossless(suiteRaw).value;
need(suite.status==="PASS_COMPLETE_PRIVATE_ACTUAL_F64_AD597_REFERENCE"&&suite.Torch_executed===true&&suite.native_executed===false,"original suite flags");
need(same(suite.reference_report,REFERENCE),"suite binds entire reference");
need(suite.population.population_sha256===OLD_POPULATION.sha256,"historical population SHA remains evidence only");
const spans=[],number=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/;
const numberAt=/-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/y;
let p=0,unsafe=0,numberTokens=0,strings=0,maxDepth=0;
function ws(){while(p<referenceRaw.length&&/[\x20\x09\x0a\x0d]/.test(referenceRaw[p]))p++;}
function str(){const begin=p;need(referenceRaw[p++]==='"',"string opening");while(p<referenceRaw.length){const c=referenceRaw.charCodeAt(p++);if(c===34){strings++;return JSON.parse(referenceRaw.slice(begin,p));}need(c>=32,"no unescaped string control");if(c===92){need(p<referenceRaw.length,"complete string escape");const e=referenceRaw[p++];if(e==="u"){need(/^[0-9a-fA-F]{4}$/.test(referenceRaw.slice(p,p+4)),"complete unicode escape");p+=4;}else need('"\\/bfnrt'.includes(e),"legal string escape");}}throw Error("unterminated original string");}
function value(path,depth){
  ws();need(depth<=32,"bounded original JSON depth");maxDepth=Math.max(maxDepth,depth);
  const begin=p,c=referenceRaw[p];
  if(c==="{"){
    p++;ws();const keys=new Set();
    if(referenceRaw[p]!=="}")while(true){
      ws();const key=str();need(!keys.has(key),"unique complete object key");keys.add(key);
      ws();need(referenceRaw[p++]===":","object colon");value(path.concat(key),depth+1);ws();
      if(referenceRaw[p]!==",")break;p++;
    }
    need(referenceRaw[p++]==="}","object closing");
  }else if(c==="["){
    p++;ws();let i=0;
    if(referenceRaw[p]!=="]")while(true){value(path.concat(i++),depth+1);ws();if(referenceRaw[p]!==",")break;p++;}
    need(referenceRaw[p++]==="]","array closing");
  }else if(c==='"')str();
  else if(referenceRaw.slice(p,p+4)==="true"||referenceRaw.slice(p,p+4)==="null")p+=4;
  else if(referenceRaw.slice(p,p+5)==="false")p+=5;
  else{
    numberAt.lastIndex=p;const m=numberAt.exec(referenceRaw);need(m!==null,"complete JSON number");
    const token=m[0];p=numberAt.lastIndex;numberTokens++;
    if(!/[.eE]/.test(token)){const n=BigInt(token);if(n>9007199254740991n||n< -9007199254740991n)unsafe++;}
  }
  if(path.length===3&&path[0]==="rows"&&Number.isInteger(path[1])&&path[2]==="spec")spans.push({index:path[1],source_byte_offset:begin,source_character_offset:begin,bytes:p-begin});
}
value([],0);ws();need(p===referenceRaw.length,"whole original JSON EOF");
need(spans.length===597&&unsafe===216851,"complete 597 specs and all 216851 unsafe report integer lexemes");
const prefix='{"schema":"heptatorch.current3908.original597-extracted-cases.v1","historical_population_identity_recreated":false,"cases":[\n';
const suffix='\n]}\n';
const joins=[],mapping=[],groups={},ranks={},ops={};let at=prefix.length,forward=0,backward=0,elements=0,specUnsafe=0;
function uint64(x){if(typeof x==="number")return Number.isSafeInteger(x)&&x>=0&&!Object.is(x,-0);return x&&typeof x==="object"&&Object.keys(x).length===1&&typeof x.exact_integer==="string"&&/^(?:0|[1-9][0-9]*)$/.test(x.exact_integer)&&BigInt(x.exact_integer)<=18446744073709551615n;}
for(let i=0;i<spans.length;i++){
 const span=spans[i];need(span.index===i,"exact original case ordinal");
 const raw=referenceRaw.slice(span.source_character_offset,span.source_character_offset+span.bytes);
 const parsed=parseLossless(raw),spec=parsed.value;
 need(Object.keys(spec).sort().join("|")==="dtype|gradient_seeds|index|logical_words|name|operations|origin|requires_grad|retain_each_nonleaf|retain_graph|root_layout|shape","all twelve original spec fields");
 need(spec.index===i&&spec.dtype===4&&spec.requires_grad===true&&spec.retain_each_nonleaf===true&&spec.root_layout==="independent contiguous leaf","original F64 AD root semantics");
 need(Array.isArray(spec.shape)&&spec.shape.length<=4&&spec.shape.every(x=>Number.isSafeInteger(x)&&x>=0),"original rank and shape");
 const count=spec.shape.reduce((a,b)=>a*b,1);need(Number.isSafeInteger(count)&&count===spec.logical_words.length,"whole original literal input count");
 need(spec.logical_words.every(uint64),"all original binary64 input words retain exact integer tokens");
 need(Array.isArray(spec.operations)&&spec.operations.length>=1&&spec.operations.every(x=>[12,13,14,15].includes(x)),"original unary operation sequence");
 need(same(spec.retain_graph,[true,true,false])&&spec.gradient_seeds.length===3&&spec.gradient_seeds.every(a=>Array.isArray(a)&&a.length===count&&a.every(uint64)),"all three independent original gradient seeds and graph-retention flags");
 need(typeof spec.name==="string"&&spec.name.length>0&&spec.origin&&typeof spec.origin.group==="string","original name and group provenance");
 if(i){joins.push(",\n");at+=2;}
 const identity=U.identity(raw);
 mapping.push({...span,derived_byte_offset:at,derived_character_offset:at,identity,unsafe_integer_tokens:parsed.stats.unsafeIntegers??parsed.stats.unsafe_integer_tokens??null});
 joins.push(raw);at+=raw.length;forward+=spec.operations.length;backward+=3;elements+=count;
 groups[spec.origin.group]=(groups[spec.origin.group]||0)+1;ranks[String(spec.shape.length)]=(ranks[String(spec.shape.length)]||0)+1;
 for(const op of spec.operations)ops[op]=(ops[op]||0)+1;
}
const derived=prefix+joins.join("")+suffix;
need(derived.length===at+suffix.length,"complete extracted output extent");
const sorted=o=>Object.fromEntries(Object.entries(o).sort(([a],[b])=>a.localeCompare(b)));
const census={cases:597,forward_calls:forward,backward_calls:backward,input_elements:elements,by_rank:sorted(ranks),groups:sorted(groups)};
const want={cases:597,forward_calls:777,backward_calls:1791,input_elements:59968,by_rank:{"0":251,"1":202,"2":48,"3":48,"4":48},groups:{"complete422-literal-inputs":422,"empty-gradient-allocation":16,"every-ordered-unary-pair":80,"four-and-eight-edge-chains":20,"preserved-2449-tanh-inputs-vector-and-tail":27,"raw-independent-gradient-seeds":32}};
need(same(census,want),"complete fixed original census without replacement or sampling");
for(const key of ["cases","forward_calls","backward_calls","input_elements"])need(suite.population[key]===census[key],"suite census "+key);
need(same(sorted(suite.population.by_rank),census.by_rank)&&same(sorted(suite.population.groups),census.groups),"suite complete rank/group census");
let end=prefix.length;
for(const row of mapping){if(row.index)end+=2;need(row.derived_character_offset===end,"contiguous declared join structure");const saved=derived.slice(end,end+row.bytes);need(saved===referenceRaw.slice(row.source_character_offset,row.source_character_offset+row.bytes),"full forward and inverse selected-span equality");need(same(U.identity(saved),row.identity),"entire selected span identity");end+=row.bytes;}
need(derived.slice(0,prefix.length)===prefix&&derived.slice(end)===suffix,"all and only new explicit wrapper bytes");
const inversePieces=[];let sourceAt=0;
for(const row of mapping){inversePieces.push(referenceRaw.slice(sourceAt,row.source_character_offset),derived.slice(row.derived_character_offset,row.derived_character_offset+row.bytes));sourceAt=row.source_character_offset+row.bytes;}
inversePieces.push(referenceRaw.slice(sourceAt));
need(inversePieces.join("")===referenceRaw,"whole original report reconstructed using exact selected spans and original complement");
return {derived,proof:{schema:"heptatorch.original597.complete-verbatim-case-extraction.v1",status:"PASS_ALL_597_ORIGINAL_SPEC_BYTES_EXTRACTED_ONLY",original_reference:REFERENCE,original_suite:SUITE,historical_population:OLD_POPULATION,historical_population_identity_recreated:false,derived_identity:{...U.identity(derived),blob_sha:G(derived,U)},prefix,suffix,separator:",\n",mapping,census,operation_edge_counts:sorted(ops),original_json_lexemes:{unsafe_integer_tokens:unsafe,number_tokens:numberTokens,string_tokens:strings,maximum_depth:maxDepth},complete_checks:checks,all_597_original_spec_bytes_unchanged:true,whole_original_report_inverse_verified:true,reference_binary_observation_files_recovered:false,original597_numerical_qualified:false,current_native_qualified:false,native_executed:false,Torch_executed:false}};
}
