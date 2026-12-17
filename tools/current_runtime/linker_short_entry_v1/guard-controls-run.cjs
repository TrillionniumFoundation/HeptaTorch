"use strict";
const CONTROLLER_PIN = {"bytes":7120,"sha256":"23cbfbeeb83ba9cc6ab79eeb1e2a48bd5e5d380b01a2b88599408fbad0c171b2"};
const SOURCE_PIN = {"bytes":308943,"sha256":"7557190f9a29646f91b031a862cfaaf65b746748b142d296020ba6c33875d617"};
const FUNCTION_PINS = {
  "f0": {
    "bytes": 16804,
    "sha256": "cffa44c616ae82e1265d52cfe6d0b07a5898472dfbaa9b4feffb8445ec6641e6"
  },
  "f12": {
    "bytes": 768,
    "sha256": "f3dafee985c3114cd87b4e0f40032d9db26d2206785936dfc9c589114a9b0f53"
  },
  "f44": {
    "bytes": 1813,
    "sha256": "801523f9f2b58e46f8e1c237a79a0c70260a5b4211dccb91b3df65d8705b1878"
  }
};
(function guardControlsMain(){
 "use strict";
 const fs=require("node:fs"),path=require("node:path"),crypto=require("node:crypto");
 const need=(ok,why)=>{if(!ok)throw Error(why);};
 const identity=raw=>({bytes:raw.length,sha256:crypto.createHash("sha256").update(raw).digest("hex")});
 const same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
 const statFields=["dev","ino","mode","size","mtimeNs","ctimeNs","nlink"];
 const facts=st=>Object.fromEntries(statFields.map(k=>[k,st[k].toString()]));
 const sources=[];
 function read(name,expected){
  const absolute=path.resolve(name),before=fs.lstatSync(absolute,{bigint:true});
  need(before.isFile()&&before.nlink===1n,"one ordinary complete input file");
  const raw=fs.readFileSync(absolute),after=fs.lstatSync(absolute,{bigint:true});
  need(same(facts(before),facts(after))&&BigInt(raw.length)===before.size,"complete input physical identity and EOF");
  const actual=identity(raw);if(expected)need(same(actual,expected),"exact whole input: "+absolute);
  const row={path:absolute,identity:actual,stat:facts(before),mode:Number(before.mode&4095n)};
  sources.push({row,raw});return raw;
 }
 const args=process.argv.slice(2),requests=[];let source=null,output=null;
 for(let i=0;i<args.length;i++){
  const key=args[i],value=args[++i];need(typeof value==="string"&&value.length>0,"complete CLI value");
  if(key==="--source"){need(source===null,"one source");source=value;}
  else if(key==="--output"){need(output===null,"one output");output=value;}
  else if(key==="--request")requests.push(value);
  else throw Error("unknown argument: "+key);
 }
 need(source!==null&&output!==null,"--source and --output required");
 const outputPath=path.resolve(output);fs.mkdirSync(path.dirname(outputPath),{recursive:true});
 const fd=fs.openSync(outputPath,"wx",0o600);
 const report={schema:"heptatorch.linker-short-entry.actual-node-guard-controls.v1",
  status:"FAIL_COMPLETE_EXACT_SHORT_ENTRY_GUARD_SOURCE_CONTROLS",
  native_executed:false,compiler_executed:false,Torch_executed:false,
  actual_linker_process_executed:false,application_qualified:false,public_qualification:"HOLD"};
 try{
  const controller=read(path.join(__dirname,"guard-controls.js"),CONTROLLER_PIN);
  const raw=read(source,SOURCE_PIN),text=raw.toString("ascii");
  need(Buffer.from(text,"ascii").equals(raw),"whole actual HIA source is ASCII");
  const functions=Object.fromEntries([...text.matchAll(/^fn (\w+)\([^\n]*\n[\s\S]*?^end\n/gm)].map(m=>[m[1],m[0]]));
  need(Object.keys(functions).length===45&&Array.from({length:45},(_,i)=>"f"+i).every(n=>Object.hasOwn(functions,n)),
       "all45 complete current function names");
  for(const [name,pin]of Object.entries(FUNCTION_PINS))need(same(identity(Buffer.from(functions[name],"ascii")),pin),"whole interpreted/entry body "+name);
  const actualRequests=requests.map(name=>({label:path.resolve(name),bytes:read(name)}));
  const check=new Function(controller.toString("utf8"))();
  need(typeof check==="function","pure whole controller factory");
  const result=check(functions,actualRequests);
  need(result.actual_request_count===requests.length&&result.all_records.length===2
       &&result.all_records.every(r=>r.accepted===true&&r.all_one_byte_mutations_refused===6375
           &&r.buffer_lengths_checked===81&&r.offsets_checked===66&&r.widths_checked===18)
       &&result.full_f0_length_control_count===164&&result.guard_writes===0,
       "complete unchanged finite guard and optional actual request controls");
  for(const {row,raw:original}of sources){
   const before=fs.lstatSync(row.path,{bigint:true}),current=fs.readFileSync(row.path),after=fs.lstatSync(row.path,{bigint:true});
   need(same(facts(before),row.stat)&&same(facts(after),row.stat)&&current.equals(original),
        "every complete original source/request unchanged after controls");
  }
  report.status="PASS_COMPLETE_EXACT_SHORT_ENTRY_GUARD_SOURCE_CONTROLS";
  report.complete_result=result;
  report.complete_inputs=sources.map(v=>v.row);
  report.complete_source=SOURCE_PIN;
  report.complete_controller=CONTROLLER_PIN;
  report.actual_request_file_count=requests.length;
  report.every_input_read_before_after_equal=true;
  report.interpreted_source_functions=["f44","f12"];
  report.f0_length_predicate_checked_separately=true;
  process.stdout.write(JSON.stringify({schema:report.schema,status:report.status,
   actual_request_file_count:requests.length,one_byte_mutations_refused:12750,
   f0_length_controls:164,native_executed:false,public_qualification:"HOLD"})+"\n");
 }catch(error){
  report.error={name:error.name,message:String(error.message),stack:String(error.stack)};
  report.complete_inputs=sources.map(v=>v.row);
  throw error;
 }finally{
  try{fs.writeFileSync(fd,JSON.stringify(report,null,2)+"\n");}finally{fs.closeSync(fd);}
 }
})();
