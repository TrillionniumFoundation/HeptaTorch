"use strict";
function checkCppScalarFrontend(sources, hashesUTF8) {
  const EXPECTED = {
  "Scalar.h": {
    "bytes": 14631,
    "sha256": "1ab16ed2a30b88bd14f6338349b15b99927d78fc2e7b40f447984fdd83e57f81",
    "sha1": "5839647163cd2c8c7c906390b95bb44f8f0a26d0",
    "git_blob_sha": "4882343315c48d9463646f00a4fe8477a0517372"
  },
  "DefaultDtype.cpp": {
    "bytes": 1026,
    "sha256": "97a78d18e5bba4e19cf73dbc8aab006d7aaed4174c74f759ff221205836232cb",
    "sha1": "6070c3636bc0fc0b15ee97f909aa88bcc855e491",
    "git_blob_sha": "39b12d21e387cbe92ff0baae8a3de37846bc119b"
  },
  "TypeProperties.cpp": {
    "bytes": 5893,
    "sha256": "5b37d01b4c8658e18cbcdc122db504564373ee856ca6a9b67e076cd70695ac0e",
    "sha1": "dfd09b63de85fb4679a1bd0ed576312d32140bf1",
    "git_blob_sha": "803c7786714db8522827fb119e68d949085b302e"
  },
  "TypeProperties.h": {
    "bytes": 658,
    "sha256": "dfb3f7847231d92a41c9041f3ac7b9453c89947df5b89366cb3feb40705778d0",
    "sha1": "82cc8007636270b489c620e508d9962feeee407b",
    "git_blob_sha": "2d4845c758461c3435c83eaf7cafa3ddd6c9d784"
  },
  "ScalarTypeToTypeMeta.h": {
    "bytes": 1357,
    "sha256": "f32b81ae29e2311736a394dc42b3f6c590c4dbbdee25771ff2f92153b4fa3ac6",
    "sha1": "9e14bbbcce874f906a5bc607f460461aa6e8543f",
    "git_blob_sha": "7f5e1af2aa37cada80fe4d1c254909d4e3a4032f"
  },
  "typeid.h": {
    "bytes": 23330,
    "sha256": "2142c1fc4085704f87f786000f42beb9fec749ce47040f16e721e18563cf32e6",
    "sha1": "bc7d6861c92c71ec31118d9b52e71d46ee1b6656",
    "git_blob_sha": "76087842635f5c8fd2c0590951db14608541e559"
  },
  "typeid.cpp": {
    "bytes": 3169,
    "sha256": "f4b10b2587800a59d22ff1de64ef1969dbb9e718293bec82846f6ec5b9654144",
    "sha1": "841fff61511966bb53f5c4fa2f8a00f75d452f08",
    "git_blob_sha": "3e9ac308e5295e59d9f96dab0938ec2122ed4563"
  },
  "DefaultDtype.h": {
    "bytes": 394,
    "sha256": "8c0f1d9d12dd9f8682e1e9d879bd5888e5ee402ce042d40715f1de805b265ad3",
    "sha1": "9054c22647467ba237c01581b4e17d32bb3e5aa7",
    "git_blob_sha": "8f23051dc682395ba92b2fcc4043162abaa8ec47"
  },
  "ScalarType.cpp": {
    "bytes": 10416,
    "sha256": "1b04372058b867457e88a250a5230e0d821836bd8236bfd82ee4783572f62c4d",
    "sha1": "afd3db12573a061245b2badc8eb009cc9aa33d10",
    "git_blob_sha": "21ced3cf5a0c58c978f2990e0b1ed5c87fcd15c9"
  },
  "ScalarTypeEnum.h": {
    "bytes": 17843,
    "sha256": "0361a037ae91cf72b21085fa06c92aacc276a07784328b00f8b9b83c278a57d2",
    "sha1": "cb4241595a90089f5b228aa9fd14ba5c7776370d",
    "git_blob_sha": "79f5e6f78f886d72144f2bb2cbff345d2fdab574"
  },
  "ScalarType.h": {
    "bytes": 9475,
    "sha256": "0328f8ad7e04afa056df5959fb4337ff16a9e082b3d68b4902d93e2ab12f8379",
    "sha1": "45c92447dbf3e147c8475ce23a95029de3783abf",
    "git_blob_sha": "25e90685699f6c0f7d99042bc6ace73cbc336ec7"
  },
  "Macros.h": {
    "bytes": 44,
    "sha256": "de4d808d8f961cce54acc12bda7628257aa7ddaabeb230fd15ee516605eafaa1",
    "sha1": "bade969cbbcf30cc71bcd033df01a241a65a964d",
    "git_blob_sha": "87ebc4f422c4c670c04e439777a720897f25c0f2"
  },
  "HeaderMacros.h": {
    "bytes": 30695,
    "sha256": "03a068c76a828a34a7884c48578ceb559ae60605d63e2a3ac305e6c991955c0f",
    "sha1": "95433a85d5d4a02538ff430867ec0c3dc2b21488",
    "git_blob_sha": "718bd355b12a9cd656748c7e81072d12ada5dd4b"
  }
};
  const need = (v,m) => { if (!v) throw Error(m); };
  const same = (a,b) => JSON.stringify(a) === JSON.stringify(b);
  const clone = v => v !== null && typeof v === "object" ? JSON.parse(JSON.stringify(v)) : v;
  function lex(s) {
    const out=[]; let p=0;
    const re=/\s+|\/\/[^\n]*(?:\n|$)|\/\*[\s\S]*?\*\/|"(?:\\.|[^"\\])*"|[A-Za-z_][A-Za-z_0-9]*|[0-9]+|::|&&|\|\||==|!=|<=|>=|[{}()[\],;<>!*=.:&+-]/y;
    while (p<s.length) {
      re.lastIndex=p;const m=re.exec(s);need(m && m.index===p,"unsupported source token at "+p+": "+s.slice(p,p+40));
      p=re.lastIndex;if (!/^\s|^\/[/*]/.test(m[0])) out.push(m[0]);
    }
    return out;
  }
  function body(source, signature) {
    const start=source.indexOf(signature);need(start>=0 && source.indexOf(signature,start+1)<0,"nonunique full signature "+signature);
    let p=start+signature.length;while(/\s/.test(source[p]||"") && p<source.length)p++;
    need(source[p]==="{","body must immediately follow full signature "+signature);
    const begin=p;let level=0;
    while(p<source.length){
      if(source.startsWith("//",p)){const end=source.indexOf("\n",p+2);need(end>=0,"unterminated line comment");p=end;continue;}
      if(source.startsWith("/*",p)){const end=source.indexOf("*/",p+2);need(end>=0,"unterminated block comment");p=end+2;continue;}
      if(source[p]==='"'){p++;while(p<source.length){if(source[p]==="\\"){p+=2;continue;}if(source[p++]==='"')break;}continue;}
      if(source[p]==="{")level++;
      if(source[p]==="}" && --level===0)return source.slice(begin,p+1);
      p++;
    }
    throw Error("unclosed complete function "+signature);
  }
  class Parser {
    constructor(src){this.t=lex(src);this.i=0;}
    peek(){return this.t[this.i];}
    eat(x){if(this.peek()===x){this.i++;return true;}return false;}
    get(x){need(this.eat(x),"expected "+x+" at "+this.i+" saw "+this.peek());}
    name(){let s=this.peek();need(/^[A-Za-z_]\w*$/.test(s||""),"name expected");this.i++;while(this.eat("::")){const q=this.peek();need(/^[A-Za-z_]\w*$/.test(q||""),"qualified name expected");this.i++;s+="::"+q;}return s;}
    primary(){
      let n;const t=this.peek();
      if(this.eat("(")){n=this.expr();this.get(")");}
      else if(this.eat("!"))n=["not",this.primary()];
      else if(this.eat("*"))n=["deref",this.primary()];
      else if(this.eat("static_cast")){this.get("<");const ty=this.name();this.get(">");this.get("(");n=["cast",ty,this.expr()];this.get(")");}
      else if(this.eat("{")){this.get("}");n=["empty"];}
      else if(t==="true"||t==="false"){this.i++;n=["literal",t==="true"];}
      else if(/^[0-9]+$/.test(t||"")){this.i++;n=["literal",Number(t)];}
      else if((t||"").startsWith('"')){this.i++;n=["literal",JSON.parse(t)];}
      else n=["name",this.name()];
      while(true){
        if(this.eat("."))n=["member",n,this.name()];
        else if(this.eat("(")){const a=[];if(!this.eat(")")){do{a.push(this.expr());}while(this.eat(","));this.get(")");}n=["call",n,a];}
        else if(this.eat("[")){const ix=this.expr();this.get("]");n=["index",n,ix];}
        else break;
      }return n;
    }
    expr(min=0){let n=this.primary();const prec={"||":1,"&&":2,"==":3,"!=":3,"<":4,">":4,"<=":4,">=":4};
      while((prec[this.peek()]||0)>min){const op=this.t[this.i++];n=[op,n,this.expr(prec[op])];}return n;
    }
    statement(){
      if(this.eat("{")){const seq=[];while(!this.eat("}")){need(this.i<this.t.length,"unclosed block");seq.push(this.statement());}return["block",seq];}
      if(this.eat("if")){this.get("(");const cond=this.expr();this.get(")");const yes=this.statement();const no=this.eat("else")?this.statement():null;return["if",cond,yes,no];}
      if(this.eat("return")){const v=this.expr();this.get(";");return["return",v];}
      if(this.eat("break")){this.get(";");return["break"];}
      if(this.eat("switch")){this.get("(");const v=this.expr();this.get(")");this.get("{");const cases=[];
        while(!this.eat("}")){let key;if(this.eat("case"))key=this.expr();else{this.get("default");key=null;}this.get(":");const seq=[];while(!["case","default","}"].includes(this.peek()))seq.push(this.statement());cases.push([key,seq]);}
        return["switch",v,cases];
      }
      let save=this.i;this.eat("const");if(["auto","bool","ScalarType","ResultTypeState"].includes(this.peek())){
        const ty=this.name(),varname=this.name();this.get("=");const init=this.expr();this.get(";");return["decl",ty,varname,init];
      }this.i=save;
      const e=this.expr();if(this.eat("=")){const v=this.expr();this.get(";");return["assign",e,v];}this.get(";");return["expr",e];
    }
    full(){const a=this.statement();need(this.i===this.t.length,"unconsumed complete body tokens");return a;}
  }

  class SourceStop extends Error {constructor(kind,fn,args){super(kind);this.kind=kind;this.function=fn;this.arguments=clone(args);}}
  const definitions={},closedBodies=[],globalNames=new Set(["default_dtype","default_dtype_as_scalartype","default_complex_dtype"]);
  const enumValues={},tagValues={};
  const receiver = c => c.thisObject || null;
  function resolve(n,c){
    if(Object.prototype.hasOwnProperty.call(c.locals,n))return c.locals[n];
    if(Object.prototype.hasOwnProperty.call(c.globals,n))return c.globals[n];
    if(Object.prototype.hasOwnProperty.call(enumValues,n))return enumValues[n];
    if(Object.prototype.hasOwnProperty.call(tagValues,n))return tagValues[n];
    if(n==="NumScalarTypes")return 48;
    if(n==="INT64_MAX")return 9223372036854775807n;
    if(n==="this"){need(receiver(c),"this outside method");return receiver(c);}
    if(n==="tag"){need(receiver(c)?.kind==="Scalar","tag outside Scalar");return receiver(c).tag;}
    if(n==="index_"){need(receiver(c)?.kind==="TypeMeta","index_ outside TypeMeta");return receiver(c).index;}
    throw Error("unbound source name "+n+" in "+c.fn);
  }
  function assign(target,value,c){
    if(target[0]==="name"){
      const n=target[1],where=globalNames.has(n)?c.globals:c.locals;
      let out=clone(value);if(where[n]?.kind==="TypeMeta" && typeof value==="number")out={kind:"TypeMeta",index:value};
      where[n]=out;c.trace.push(["write",c.fn,n,clone(out)]);return;
    }
    need(target[0]==="member","unsupported source assignment target");
    const o=evaluate(target[1],c);need(o&&typeof o==="object","member target");
    o[target[2]]=clone(value);c.trace.push(["write-member",c.fn,target[2],clone(value)]);
  }
  function evaluate(n,c){
    const op=n[0];
    if(op==="literal")return n[1];
    if(op==="name"){c.reads.add(n[1]);return resolve(n[1],c);}
    if(op==="empty")return {};
    if(op==="not"){const v=evaluate(n[1],c);need(typeof v==="boolean","nonbool source not");return !v;}
    if(op==="deref")return evaluate(n[1],c);
    if(op==="member"){const o=evaluate(n[1],c);need(o&&Object.prototype.hasOwnProperty.call(o,n[2]),"missing source member "+n[2]);return o[n[2]];}
    if(op==="index"){const o=evaluate(n[1],c),ix=evaluate(n[2],c);need(Number.isInteger(ix)&&ix>=0&&ix<o.length,"array index outside source domain");return o[ix];}
    if(op==="cast"){
      const v=evaluate(n[2],c);
      if(n[1]==="ScalarType"){need(Number.isInteger(v)&&v>=0&&v<=127,"ScalarType cast outside exact positive int8 domain");return v;}
      if(n[1]==="uint16_t"){need(Number.isInteger(v)&&v>=0&&v<=65535,"uint16 cast outside exact domain");return v;}
      if(n[1]==="uint64_t")return BigInt.asUintN(64,BigInt(v));
      if(n[1]==="int64_t")return BigInt.asIntN(64,BigInt(v));
      throw Error("unsupported cast "+n[1]);
    }
    if(op==="call"){
      let key,that=null;
      if(n[1][0]==="name")key=n[1][1];
      else if(n[1][0]==="member"){
        that=evaluate(n[1][1],c);need(["Scalar","TypeMeta"].includes(that?.kind),"unbound method receiver");
        key=that.kind+"."+n[1][2];
      }else throw Error("unsupported callee expression");
      const args=n[2].map(x=>evaluate(x,c));c.trace.push(["call",c.fn,key,clone(args)]);
      if(key==="C10_LIKELY"){need(args.length===1&&typeof args[0]==="boolean","likely exact bool");return args[0];}
      if(key==="TORCH_CHECK"){need(args[0]===false,"only fixed source false error branches accepted");throw new SourceStop(c.fn==="TypeMeta.error"?"TYPEMETA_UNSUPPORTED":"UNKNOWN_SCALAR_TAG",c.fn,args.slice(1));}
      if(key==="TORCH_INTERNAL_ASSERT_DEBUG_ONLY"){need(args[0]===true,"fromScalarType debug condition");return undefined;}
      if(key==="TypeMeta"){need(args.length===1&&Number.isInteger(args[0])&&args[0]>=0&&args[0]<=65535,"TypeMeta constructor domain");return{kind:"TypeMeta",index:args[0]};}
      if(key==="promoteTypes"){need(args.length===2&&args.every(x=>Number.isInteger(x)&&x>=0&&x<48),"opaque promotion inputs");return{kind:"opaque-promoteTypes",args};}
      const aliases={"type":"Scalar.type","isFloatingPoint":"Scalar.isFloatingPoint","isIntegral":"Scalar.isIntegral","isComplex":"Scalar.isComplex","isBoolean":"Scalar.isBoolean","isScalarType":"TypeMeta.isScalarType","error_unsupported_typemeta":"TypeMeta.error","at::get_default_dtype":"get_default_dtype","at::get_default_complex_dtype":"get_default_complex_dtype","result_type":"result_type.state","update_result_type_state":"update_result_type_state.scalar","caffe2::TypeMeta::fromScalarType":"TypeMeta.fromScalarType"};
      key=aliases[key]||key;
      if(key.startsWith("Scalar.")&&!that)that=c.thisObject;
      if(key.startsWith("TypeMeta.")&&!that&&key!=="TypeMeta.error")that=c.thisObject;
      return invoke(key,args,c.globals,c.trace,c.reads,that);
    }
    if(op==="&&"||op==="||"){
      const a=evaluate(n[1],c);need(typeof a==="boolean","nonboolean logical lhs");
      if(op==="&&"&&!a)return false;if(op==="||"&&a)return true;
      const b=evaluate(n[2],c);need(typeof b==="boolean","nonboolean logical rhs");return b;
    }
    const a=evaluate(n[1],c),b=evaluate(n[2],c);need(["number","bigint","boolean"].includes(typeof a)&&["number","bigint","boolean"].includes(typeof b),"comparison outside primitive source scope");
    if(op==="==")return a===b;if(op==="!=")return a!==b;if(op==="<")return a<b;if(op===">")return a>b;if(op==="<=")return a<=b;if(op===">=")return a>=b;
    throw Error("unsupported AST operation "+op);
  }
  function statement(a,c){
    const op=a[0];if(op==="block"){for(const s of a[1]){const r=statement(s,c);if(r)return r;}return null;}
    if(op==="if"){const v=evaluate(a[1],c);need(typeof v==="boolean","if predicate not bool");c.trace.push(["branch",c.fn,clone(a[1]),v]);return v?statement(a[2],c):(a[3]?statement(a[3],c):null);}
    if(op==="return")return{control:"return",value:clone(evaluate(a[1],c))};
    if(op==="expr"){evaluate(a[1],c);return null;}
    if(op==="assign"){const v=evaluate(a[2],c);assign(a[1],v,c);return null;}
    if(op==="decl"){let v=evaluate(a[3],c);if(a[1]==="ResultTypeState"&&Object.keys(v).length===0)v={dimResult:47,wrappedResult:47,zeroResult:47};c.locals[a[2]]=clone(v);c.trace.push(["declare",c.fn,a[1],a[2],clone(v)]);return null;}
    if(op==="break")return{control:"break"};
    if(op==="switch"){
      const key=evaluate(a[1],c),matched=a[2].findIndex(x=>x[0]!==null&&evaluate(x[0],c)===key);
      let start=matched>=0?matched:a[2].findIndex(x=>x[0]===null);need(start>=0,"switch missing default");
      for(let i=start;i<a[2].length;i++)for(const s of a[2][i][1]){const r=statement(s,c);if(r){if(r.control==="break")return null;return r;}}
      return null;
    }
    throw Error("unsupported source statement "+op);
  }
  function invoke(key,args,globals,trace=[],reads=new Set(),that=null){
    const d=definitions[key];need(d,"call outside parsed source closure "+key);need(args.length===d.params.length,"source argument arity "+key);
    const locals={};d.params.forEach((p,i)=>locals[p]=clone(args[i]));
    const c={fn:key,locals,globals,trace,reads,thisObject:that};const r=statement(d.ast,c);
    if(d.returnsVoid){need(!r,"void source returned value");return undefined;}
    need(r&&r.control==="return","source function failed to return "+key);return r.value;
  }
  function add(key,file,signature,params,returnsVoid=false){
    const b=body(sources[file],signature),ast=new Parser(b).full();
    definitions[key]={params,ast,returnsVoid};closedBodies.push({key,file,signature,body:b,identity:hashesUTF8(b),params,ast,returnsVoid});
  }

  const inputPins=[];
  need(same(Object.keys(sources).sort(),Object.keys(EXPECTED).sort()),"exact thirteen source set");
  for(const key of Object.keys(EXPECTED).sort()){const observed=hashesUTF8(sources[key]);need(same(observed,EXPECTED[key]),"whole source identity "+key);inputPins.push({file:key,...observed});}
  const scalarSource=sources["Scalar.h"],enumSource=sources["ScalarTypeEnum.h"],metaSource=sources["typeid.h"];
  const tagBody=body(scalarSource,"enum class Tag");
  const tagTokens=lex(tagBody);need(tagTokens.shift()==="{"&&tagTokens.pop()==="}","tag enum body");
  const tagNames=[];for(let i=0;i<tagTokens.length;i+=2){need(/^HAS_[a-z]+$/.test(tagTokens[i]),"tag name");if(i+1<tagTokens.length)need(tagTokens[i+1]===",","tag declaration punctuation");tagNames.push(tagTokens[i]);}
  need(tagNames.length===8&&new Set(tagNames).size===8,"complete eight tag domain");tagNames.forEach((n,i)=>tagValues["Tag::"+n]=i);
  function macroText(source,name){const lines=source.split("\n"),ix=lines.findIndex(x=>x.startsWith("#define "+name+"("));need(ix>=0,"macro missing "+name);let j=ix;while(lines[j].endsWith("\\"))j++;return lines.slice(ix,j+1).join("\n");}
  const dtypeMacro=macroText(enumSource,"AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS");
  const dtypeLines=dtypeMacro.split("\n").slice(1),dtypeNames=[],dtypeCtypes=[];
  for(const line of dtypeLines){const clean=line.replace(/\/\*.*?\*\//g,"").replace(/\\\s*$/,"").trim();const m=/^_\((.+),\s*([A-Za-z_]\w*)\)$/.exec(clean);need(m,"whole scalar macro entry "+clean);dtypeCtypes.push(m[1]);dtypeNames.push(m[2]);}
  need(dtypeNames.length===47&&new Set(dtypeNames).size===47,"47 scalar macro entries");
  const enumExpected="enum class ScalarType : int8_t {\n#define DEFINE_ST_ENUM_VAL_(_1, n) n,\n  AT_FORALL_SCALAR_TYPES_WITH_COMPLEX_AND_QINTS(DEFINE_ST_ENUM_VAL_)\n#undef DEFINE_ENUM_ST_ENUM_VAL_\n      Undefined,\n  NumOptions\n};";
  need(enumSource.includes(enumExpected),"complete scalar enum expansion declaration");
  need(enumSource.includes("constexpr uint16_t NumScalarTypes =\n    static_cast<uint16_t>(ScalarType::NumOptions);"),"source NumScalarTypes alias");
  dtypeNames.push("Undefined");dtypeNames.forEach((n,i)=>enumValues["ScalarType::"+n]=i);enumValues["ScalarType::NumOptions"]=48;
  const macroSource=sources["HeaderMacros.h"];
  need(sources["Macros.h"]==="#include <torch/headeronly/macros/Macros.h>\n","macro forwarding whole file");
  const likelyLines=macroSource.split("\n").filter(x=>x.startsWith("#define C10_LIKELY("));
  need(same(likelyLines,["#define C10_LIKELY(expr) (__builtin_expect(static_cast<bool>(expr), 1))","#define C10_LIKELY(expr) (expr)"]),"both full likely definitions");
  need(macroSource.includes("namespace caffe2 {\nusing namespace c10;\n}")&&macroSource.includes("namespace at {\nusing namespace c10;\n}"),"namespace direct aliases");
  need(metaSource.includes("  TypeMeta(const TypeMeta& src) noexcept = default;")&&metaSource.includes("  TypeMeta& operator=(const TypeMeta& src) noexcept = default;"),"source default copy relation");
  need(metaSource.includes("  uint16_t index_;")&&metaSource.split("  uint16_t index_;").length===2,"one index field");
  need(metaSource.includes("explicit TypeMeta(const uint16_t index) noexcept : index_(index) {}"),"complete private index constructor");
  const defaultCtor="inline TypeMeta::TypeMeta() noexcept\n    : index_(_typeMetaData<detail::_Uninitialized>()) {}";
  need(metaSource.includes(defaultCtor),"complete default constructor");
  const uninitialized="C10_EXPORT constexpr uint16_t TypeMeta::_typeMetaData<\n    detail::_Uninitialized>() noexcept";
  const uninitializedBody=body(metaSource,uninitialized);
  need(same(lex(uninitializedBody),lex("{ return static_cast<uint16_t>(ScalarType::Undefined); }")),"default TypeMeta is Undefined not non-scalar");
  const metaAssignment=body(metaSource,"inline TypeMeta& operator=(ScalarType scalar_type) noexcept");
  need(same(lex(metaAssignment),lex("{ index_ = static_cast<uint16_t>(scalar_type); return *this; }")),"complete TypeMeta enum assignment");
  const structState=body(sources["TypeProperties.h"],"struct ResultTypeState");
  need(same(lex(structState),lex("{c10::ScalarType dimResult = ScalarType::Undefined;c10::ScalarType wrappedResult = ScalarType::Undefined;c10::ScalarType zeroResult = ScalarType::Undefined;}")),"all three source initializers");
  add("Scalar.isFloatingPoint","Scalar.h","bool isFloatingPoint() const",[]);
  add("Scalar.isIntegral","Scalar.h","bool isIntegral(bool includeBool) const",["includeBool"]);
  add("Scalar.isComplex","Scalar.h","bool isComplex() const",[]);
  add("Scalar.isBoolean","Scalar.h","bool isBoolean() const",[]);
  add("Scalar.type","Scalar.h","ScalarType type() const",[]);
  for(const name of ["isFloat8Type","isReducedFloatingType","isFloatingType","isComplexType","isBitsType"])add(name,"ScalarType.h","inline bool "+name+"(ScalarType t)",["t"]);
  add("isBarebonesUnsignedType","ScalarType.h","constexpr bool isBarebonesUnsignedType(ScalarType t)",["t"]);
  add("TypeMeta.isScalarType","typeid.h","inline bool isScalarType() const noexcept",[]);
  add("TypeMeta.toScalarType","typeid.h","inline ScalarType toScalarType() const",[]);
  add("TypeMeta.fromScalarType","typeid.h","static inline caffe2::TypeMeta fromScalarType(ScalarType scalar_type)",["scalar_type"]);
  add("TypeMeta.error","typeid.cpp","[[noreturn]] void TypeMeta::error_unsupported_typemeta(caffe2::TypeMeta dtype)",["dtype"],true);
  add("typeMetaToScalarType","ScalarTypeToTypeMeta.h","inline ScalarType typeMetaToScalarType(caffe2::TypeMeta dtype)",["dtype"]);
  add("set_default_dtype","DefaultDtype.cpp","void set_default_dtype(caffe2::TypeMeta dtype)",["dtype"],true);
  add("get_default_dtype","DefaultDtype.cpp","const caffe2::TypeMeta get_default_dtype()",[]);
  add("get_default_dtype_as_scalartype","DefaultDtype.cpp","ScalarType get_default_dtype_as_scalartype()",[]);
  add("get_default_complex_dtype","DefaultDtype.cpp","const caffe2::TypeMeta get_default_complex_dtype()",[]);
  add("promote_skip_undefined","TypeProperties.cpp","static inline ScalarType promote_skip_undefined(ScalarType a, ScalarType b)",["a","b"]);
  add("combine_categories","TypeProperties.cpp","static inline ScalarType combine_categories(ScalarType higher, ScalarType lower)",["higher","lower"]);
  add("update_result_type_state.scalar","TypeProperties.cpp","ResultTypeState update_result_type_state(const Scalar& scalar, const ResultTypeState& in_state)",["scalar","in_state"]);
  add("result_type.state","TypeProperties.cpp","ScalarType result_type(const ResultTypeState& in_state)",["in_state"]);
  add("result_type.scalars","TypeProperties.cpp","ScalarType result_type(const Scalar& scalar1, const Scalar& scalar2)",["scalar1","scalar2"]);
  function astCalls(n,out=new Set()){
    if(!Array.isArray(n))return out;
    if(n[0]==="call"){if(n[1][0]==="name")out.add(n[1][1]);else if(n[1][0]==="member")out.add("method:"+n[1][2]);}
    for(const x of n)if(Array.isArray(x))astCalls(x,out);return out;
  }
  function astNames(n,out=new Set()){
    if(!Array.isArray(n))return out;if(n[0]==="name")out.add(n[1]);for(const x of n)if(Array.isArray(x))astNames(x,out);return out;
  }
  for(const row of closedBodies){row.calls=[...astCalls(row.ast)].sort();row.names=[...astNames(row.ast)].sort();}
  const scalarClosure=closedBodies.filter(x=>x.key.startsWith("Scalar."));
  for(const row of scalarClosure){need(!row.names.some(x=>x==="v"||x==="p"||x==="this"),"Scalar type branch reads payload");need(row.names.every(x=>x.startsWith("Tag::")||x.startsWith("ScalarType::")||["tag","includeBool","isFloatingPoint","isIntegral","isComplex","isBoolean","TORCH_CHECK"].includes(x)),"unexpected Scalar dependency");}

  const tagRows=[],helperRows=[],dtypeRows=[],stateRows=[],pairRows=[];
  const scalarExpected={"HAS_d":7,"HAS_i":4,"HAS_u":29,"HAS_z":10,"HAS_b":11,"HAS_sd":7,"HAS_si":4,"HAS_sb":11};
  for(let tag=0;tag<8;tag++){
    const trace=[],reads=new Set(),scalar={kind:"Scalar",tag};
    const type=invoke("Scalar.type",[],{},trace,reads,scalar);need(type===scalarExpected[tagNames[tag]],"all tag source type relation");
    const integralFalse=invoke("Scalar.isIntegral",[false],{},trace,reads,scalar),integralTrue=invoke("Scalar.isIntegral",[true],{},trace,reads,scalar);
    const floating=invoke("Scalar.isFloatingPoint",[],{},trace,reads,scalar),complex=invoke("Scalar.isComplex",[],{},trace,reads,scalar),boolean=invoke("Scalar.isBoolean",[],{},trace,reads,scalar);
    need(![...reads].some(x=>x==="v"||x==="p"),"runtime payload read");
    tagRows.push({tag,name:tagNames[tag],type,integralFalse,integralTrue,floating,complex,boolean,read_names:[...reads].sort(),trace});
  }
  const otherTrace=[];let unknownTag=null;
  try{invoke("Scalar.type",[],{},otherTrace,new Set(),{kind:"Scalar",tag:-1});}catch(e){need(e instanceof SourceStop&&e.kind==="UNKNOWN_SCALAR_TAG","unknown tag source branch");unknownTag={kind:e.kind,source_function:e.function,arguments:e.arguments,trace:otherTrace};}
  need(unknownTag,"unknown tag must stop");
  for(let t=0;t<48;t++){
    const values={};for(const name of ["isFloat8Type","isReducedFloatingType","isFloatingType","isComplexType","isBitsType","isBarebonesUnsignedType"])values[name]=invoke(name,[t],{});
    helperRows.push({t,name:dtypeNames[t],...values});
    const trace=[],value=invoke("result_type.state",[{dimResult:47,wrappedResult:t,zeroResult:47}],{},trace);
    need(value===t,"Undefined category identity over all 48 outputs");
    need(!trace.some(x=>x[0]==="call"&&["promoteTypes","toComplexType"].includes(x[2])),"identity must not invoke opaque branch");
    stateRows.push({t,value,trace});
    const meta=invoke("TypeMeta.fromScalarType",[t],{});need(same(meta,{kind:"TypeMeta",index:t}),"fromScalarType exact valid-domain roundtrip");
    need(invoke("typeMetaToScalarType",[meta],{})===t,"bridge exact valid-domain roundtrip");
  }
  need(same(helperRows.filter(r=>r.isBarebonesUnsignedType).map(r=>r.t),[27,28,29,30,31,32,33,34,35,36]),"all ten bare unsigned types");
  function canonicalComplex(t){return t===5?8:t===7?10:9;}
  const freeOldState={
    default_dtype:{kind:"TypeMeta",index:{kind:"free-old-value",name:"default_index"}},
    default_dtype_as_scalartype:{kind:"free-old-value",name:"cached_scalar"},
    default_complex_dtype:{kind:"TypeMeta",index:{kind:"free-old-value",name:"complex_index"}}
  };
  function observeSetter(index,old=freeOldState){
    const globals=clone(old),trace=[],reads=new Set();let stop=null;
    try{invoke("set_default_dtype",[{kind:"TypeMeta",index}],globals,trace,reads);}
    catch(e){if(!(e instanceof SourceStop))throw e;stop={kind:e.kind,source_function:e.function,arguments:e.arguments};}
    return{globals,stop,trace,reads:[...reads].sort()};
  }
  function validateSetter(index,observation,old=freeOldState){
    const {globals,stop,trace}=observation;
    need(same(globals.default_dtype,{kind:"TypeMeta",index}),"new TypeMeta index must be assigned before conversion");
    const writes=trace.filter(x=>x[0]==="write").map(x=>x[2]);
    if(index<48){
      need(stop===null,"valid scalar setter unexpectedly stops");
      need(globals.default_dtype_as_scalartype===index,"scalar setter cache exact");
      need(same(globals.default_complex_dtype,{kind:"TypeMeta",index:canonicalComplex(index)}),"scalar setter complex exact");
      need(same(writes,["default_dtype","default_dtype_as_scalartype","default_complex_dtype"]),"successful setter source write order");
    }else{
      need(stop&&stop.kind==="TYPEMETA_UNSUPPORTED"&&stop.source_function==="TypeMeta.error","non scalar source error branch");
      need(same(globals.default_dtype_as_scalartype,old.default_dtype_as_scalartype),"failure preserves old scalar cache");
      need(same(globals.default_complex_dtype,old.default_complex_dtype),"failure preserves old complex dtype");
      need(same(writes,["default_dtype"]),"failed setter writes only new TypeMeta index");
    }
  }
  let toScalarVector="",setterVector="",cacheWriteVector="",complexWriteVector="";
  const setterCanonicalRows=[],nonScalarRepresentativeRows=[];
  for(let index=0;index<65536;index++){
    const meta={kind:"TypeMeta",index};let result=null,stopped=false;
    try{result=invoke("TypeMeta.toScalarType",[],{},[],new Set(),meta);}
    catch(e){need(e instanceof SourceStop&&e.kind==="TYPEMETA_UNSUPPORTED","TypeMeta full uint16 source error");stopped=true;}
    need(index<48?!stopped&&result===index:stopped,"TypeMeta full uint16 domain outcome");
    toScalarVector+=stopped?"1":"0";
    const observation=observeSetter(index);validateSetter(index,observation);
    setterVector+=observation.stop?"1":"0";
    cacheWriteVector+=typeof observation.globals.default_dtype_as_scalartype==="number"?"1":"0";
    complexWriteVector+=typeof observation.globals.default_complex_dtype.index==="number"?"1":"0";
    if(index<48)setterCanonicalRows.push({index,...observation});
    if(index===48||index===255||index===256||index===65535)nonScalarRepresentativeRows.push({index,...observation});
  }
  need(toScalarVector==="0".repeat(48)+"1".repeat(65488),"complete TypeMeta branch vector");
  need(setterVector===toScalarVector&&cacheWriteVector==="1".repeat(48)+"0".repeat(65488)&&complexWriteVector===cacheWriteVector,"complete setter branch and write vectors");
  for(let dtype=0;dtype<48;dtype++){
    const globals=observeSetter(dtype).globals;need(invoke("get_default_dtype_as_scalartype",[],globals)===dtype,"cached getter");
    need(same(invoke("get_default_dtype",[],globals),{kind:"TypeMeta",index:dtype}),"TypeMeta getter");
    need(same(invoke("get_default_complex_dtype",[],globals),{kind:"TypeMeta",index:canonicalComplex(dtype)}),"complex getter");
    const row={dtype,complex:canonicalComplex(dtype),normalized_tags:[]};
    for(let tag=0;tag<8;tag++){
      const trace=[],scalar={kind:"Scalar",tag},state={dimResult:47,wrappedResult:47,zeroResult:47};
      const result=invoke("update_result_type_state.scalar",[scalar,state],globals,trace);
      const type=tagRows[tag].type,expected=type===10?canonicalComplex(dtype):type===7?dtype:type;
      need(same(result,{dimResult:47,wrappedResult:expected,zeroResult:47}),"complete Scalar update normalization");
      row.normalized_tags.push({tag,type,normalized:expected,trace});
    }dtypeRows.push(row);
  }
  for(let dtype=0;dtype<48;dtype++)for(let left=0;left<8;left++)for(let right=0;right<8;right++){
    const globals=observeSetter(dtype).globals,trace=[],initial={dimResult:47,wrappedResult:47,zeroResult:47};
    const first=invoke("update_result_type_state.scalar",[{kind:"Scalar",tag:left},initial],globals,trace);
    const second=invoke("update_result_type_state.scalar",[{kind:"Scalar",tag:right},first],globals,trace);
    const a=dtypeRows[dtype].normalized_tags[left].normalized,b=dtypeRows[dtype].normalized_tags[right].normalized;
    const term=a===47?b:b===47?a:{kind:"opaque-promoteTypes",args:[a,b]};
    need(same(second,{dimResult:47,wrappedResult:term,zeroResult:47}),"complete two Scalar update symbolic term");
    const opaqueCalls=trace.filter(x=>x[0]==="call"&&x[2]==="promoteTypes");
    need(opaqueCalls.length===(typeof term==="object"?1:0),"exact promotion call population");
    pairRows.push({dtype,left,right,first:first.wrappedResult,second:second.wrappedResult,opaque_calls:opaqueCalls});
  }
  const scalarEntryExpected=new Parser("{ResultTypeState state = {};state = update_result_type_state(scalar1, state);state = update_result_type_state(scalar2, state);return result_type(state);}").full();
  need(same(definitions["result_type.scalars"].ast,scalarEntryExpected),"entire Scalar_Scalar entry ordered calls and return");

  const uint64Constructor=body(scalarSource,"Scalar(uint64_t vv)");
  const uint64Expected="{if (vv > static_cast<uint64_t>(INT64_MAX)) {tag = Tag::HAS_u;v.u = vv;} else {tag = Tag::HAS_i;v.i = static_cast<int64_t>(vv);}}";
  need(same(lex(uint64Constructor),lex(uint64Expected)),"complete uint64 constructor ordered body");
  const lo=0n,mid=(1n<<63n)-1n,upper=1n<<63n,hi=(1n<<64n)-1n;
  need(mid+1n===upper&&hi-lo+1n===(1n<<64n),"two disjoint exhaustive uint64 intervals");
  const uint64Partitions=[
    {lo:String(lo),hi:String(mid),tag:"HAS_i",tag_value:tagValues["Tag::HAS_i"],stored_member:"v.i",value_relation:"same mathematical integer; representable signed int64",type:scalarExpected.HAS_i},
    {lo:String(upper),hi:String(hi),tag:"HAS_u",tag_value:tagValues["Tag::HAS_u"],stored_member:"v.u",value_relation:"same uint64 integer",type:scalarExpected.HAS_u}
  ];
  const oldCanonical={default_dtype:{kind:"TypeMeta",index:7},default_dtype_as_scalartype:7,default_complex_dtype:{kind:"TypeMeta",index:10}};
  const mutantRows=[];
  function mutant(name,key,before,after,observe,validate){
    const d=definitions[key],original=d.ast,bodyBefore=closedBodies.find(x=>x.key===key).body;
    need(bodyBefore.split(before).length===2,"one full source mutation site "+name);
    const bodyAfter=bodyBefore.replace(before,after),ast=new Parser(bodyAfter).full();let observed=null,rejection=null;
    definitions[key]={...d,ast};
    try{observed=observe();validate(observed);throw Error("MUTANT_SURVIVED");}
    catch(e){if(e.message==="MUTANT_SURVIVED")throw e;rejection={name:e.name,message:e.message,source_stop:e instanceof SourceStop?{kind:e.kind,function:e.function,arguments:e.arguments}:null};}
    finally{definitions[key]=d;need(definitions[key].ast===original,"mutant restoration");}
    need(rejection,"mutant not rejected");mutantRows.push({name,key,bodyBefore,bodyAfter,before_identity:hashesUTF8(bodyBefore),after_identity:hashesUTF8(bodyAfter),observed,rejection});
  }
  mutant("conversion_before_initial_assignment","set_default_dtype",
    "default_dtype = dtype;\n  default_dtype_as_scalartype = default_dtype.toScalarType();",
    "default_dtype_as_scalartype = default_dtype.toScalarType();\n  default_dtype = dtype;",
    ()=>observeSetter(48,oldCanonical),v=>validateSetter(48,v,oldCanonical));
  mutant("old_cache_clobbered_before_failed_conversion","set_default_dtype",
    "default_dtype = dtype;","default_dtype = dtype;\n  default_dtype_as_scalartype = ScalarType::Byte;",
    ()=>observeSetter(48,oldCanonical),v=>validateSetter(48,v,oldCanonical));
  mutant("failed_assignment_rolled_back_by_omitting_first_store","set_default_dtype",
    "default_dtype = dtype;","",
    ()=>observeSetter(48,oldCanonical),v=>validateSetter(48,v,oldCanonical));
  mutant("half_selects_wrong_complex_dtype","set_default_dtype",
    "default_complex_dtype = ScalarType::ComplexHalf;","default_complex_dtype = ScalarType::ComplexFloat;",
    ()=>observeSetter(5,oldCanonical),v=>validateSetter(5,v,oldCanonical));
  mutant("typemeta_numoptions_admitted","TypeMeta.isScalarType",
    "index_ < NumScalarTypes","index_ <= NumScalarTypes",
    ()=>{let value,stop=null;try{value=invoke("TypeMeta.toScalarType",[],{},[],new Set(),{kind:"TypeMeta",index:48});}catch(e){if(!(e instanceof SourceStop))throw e;stop=e.kind;}return{value,stop};},
    v=>need(v.stop==="TYPEMETA_UNSUPPORTED","NumOptions must use unsupported source branch"));
  mutant("uint64_large_tag_loses_unsigned_result","Scalar.type",
    "return ScalarType::UInt64;","return ScalarType::Long;",
    ()=>invoke("Scalar.type",[],{},[],new Set(),{kind:"Scalar",tag:tagValues["Tag::HAS_u"]}),
    v=>need(v===29,"HAS_u must project to UInt64"));
  mutant("symbolic_boolean_tag_omitted","Scalar.isBoolean",
    "return Tag::HAS_b == tag || Tag::HAS_sb == tag;","return Tag::HAS_b == tag;",
    ()=>invoke("Scalar.type",[],{},[],new Set(),{kind:"Scalar",tag:tagValues["Tag::HAS_sb"]}),
    v=>need(v===11,"HAS_sb must project to Bool"));
  const proof={
    schema:"heptatorch.cpp.scalar-typemeta.source-branch-proof.v1",
    source_pins:inputPins,
    original_custody_ledgers:["dbce4bcab779f61784084ad68b582593c860edb3","34d4ac3fcacfba52c0275c4fd5058362e58db361"],
    target_commit:"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
    oracle_source_commit:"d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
    distinct_commits:true,whole_wheel_or_include_closure_equivalence:false,
    enum_macro:dtypeMacro,dtype_names:dtypeNames,dtype_cpp_types:dtypeCtypes,tag_declaration:tagBody,
    closed_complete_function_bodies:closedBodies,
    source_shape_relations:{scalar_enum_declaration:enumExpected,default_type_meta_constructor:defaultCtor,uninitialized_body:uninitializedBody,scalar_type_assignment:metaAssignment,result_state:structState,likely_definitions:likelyLines},
    tags:tagRows,unknown_nonconstructed_tag_branch:unknownTag,helper_predicates:helperRows,
    result_state_undefined_identity:stateRows,
    uint16_index_branches:{
      input_domain:[0,65535],index_position_encoding:"the character at zero-based position i records exact input index i",
      vector_labels:{toScalarType_and_setter:"0 = return/success, 1 = TypeMeta.error source branch",write_vectors:"1 = written to a new scalar-dependent value, 0 = symbolic old value preserved"},
      to_scalar_vector:toScalarVector,setter_vector:setterVector,cache_write_vector:cacheWriteVector,complex_write_vector:complexWriteVector,
      initial_state:freeOldState,success_rows:setterCanonicalRows,representative_failure_full_traces:nonScalarRepresentativeRows,
      every_index_output_default_dtype_relation:"TypeMeta(index i), including the unsupported branch",
      every_failed_index_cache_relation:"same unconstrained symbolic old cached_scalar",
      every_failed_index_complex_relation:"same unconstrained symbolic old complex_index",
      registered_objects_claim:false
    },
    default_scalar_normalization:dtypeRows,two_scalar_opaque_promotion_terms:pairRows,
    uint64_constructor:{complete_body:uint64Constructor,identity:hashesUTF8(uint64Constructor),partitions:uint64Partitions,coverage:String(1n<<64n),actual_cpp_executed:false},
    semantic_source_mutants:mutantRows,
    unresolved:[
      "No C++ translation unit, original header closure, linked wheel or exception runtime executed by this checker.",
      "Valid Scalar object construction, lifetime, moved-from and concurrent mutation guarantees remain external obligations.",
      "The uint16 branch domain does not assert that every index is an allocated or registered live TypeMeta object.",
      "promoteTypes is explicitly an opaque source call here; promotion values and exception text require the separately owned original contracts and actual observation.",
      "Error arguments are retained as source-branch data; exception class, formatting, stack unwinding and object destruction are not implemented here.",
      "Mutable process-global default state and concurrent access are not given a C++ data-race proof.",
      "Current HIA default setter rejects out-of-48 values without mutation; this proof does not equate that command to unrestricted C++ TypeMeta assignment.",
      "No new native image, aggregate runtime/Owner admission, or declaration qualification is granted."
    ]
  };
  const report={
    schema:"heptatorch.cpp.scalar-typemeta.source-branch-report.v1",status:"PASS_SOURCE_SCOPE_ONLY",
    full_primary_sources:inputPins.length,source_bytes:inputPins.reduce((n,r)=>n+r.bytes,0),
    complete_function_bodies:closedBodies.length,scalar_tag_classes:tagRows.length,scalar_dtype_domain:dtypeNames.length,
    typemeta_uint16_indices:65536,typemeta_scalar_indices:48,typemeta_non_scalar_branch_indices:65488,
    symbolic_old_default_state:true,successful_setter_states:48,failed_setter_preserves_old_cache_and_complex:true,failed_setter_retains_new_typemeta_index:true,
    normalization_cases:48*8,two_scalar_terms:pairRows.length,opaque_promotion_calls:pairRows.filter(x=>typeof x.second==="object").length,
    bare_unsigned_type_count:10,semantic_source_mutants_rejected:mutantRows.length,
    parsed_source_execution:true,actual_cpp_executed:false,Torch_executed:false,native_executed:false,
    source_family:"exact thirteen dual-commit primary files",whole_frontend_qualification:false,scalar_declaration_qualification:false,
    qualification_counts:{global_default:0,explicit_R53:2,explicit_current110:2,counts_not_additive:true}
  };
  return {report,proof};
}
