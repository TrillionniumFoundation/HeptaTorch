"use strict";
function parseCompleteTransportSourceConsole(raw,H,expectedNames){
 const marker="HEPTATORCH_UPSTREAM_TRANSPORT_SOURCE_V1 ";
 const names=["complete-input-readback.json","transport-controls.stdout","transport-controls.stderr","transport-controls.exit","transport-controls/source-report.json","complete-actual-readback.json"];
 let checks=0,current=null,recordCount=0;const files=[];
 function need(x,m){if(!x)throw Error(m);checks++;}
 function same(a,b){return ["blob_sha","bytes","sha256"].every(k=>a[k]===b[k]);}
 function b64(s){need(typeof s==="string"&&s.length%4===0&&/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s),"canonical base64 alphabet and padding");const abc="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",padding=s.endsWith("==")?2:s.endsWith("=")?1:0,out=new Uint8Array(s.length/4*3-padding);let p=0;for(let i=0;i<s.length;i+=4){const a=abc.indexOf(s[i]),b=abc.indexOf(s[i+1]),c=s[i+2]==="="?0:abc.indexOf(s[i+2]),d=s[i+3]==="="?0:abc.indexOf(s[i+3]);if(i+4===s.length){need(padding!==2||(b&15)===0,"canonical base64 unused four bits");need(padding!==1||(c&3)===0,"canonical base64 unused two bits");}const v=(a<<18)|(b<<12)|(c<<6)|d;if(p<out.length)out[p++]=(v>>>16)&255;if(p<out.length)out[p++]=(v>>>8)&255;if(p<out.length)out[p++]=v&255;}need(p===out.length,"all decoded base64 bytes");return out;}
 function utf8(bytes){const pieces=[],tmp=[];function emit(v){tmp.push(String.fromCodePoint(v));if(tmp.length===8192){pieces.push(tmp.join(""));tmp.length=0;}}for(let p=0;p<bytes.length;){const a=bytes[p++];if(a<128){emit(a);continue;}let n,min,v;if(a>=0xc2&&a<=0xdf){n=1;min=0x80;v=a&31;}else if(a>=0xe0&&a<=0xef){n=2;min=0x800;v=a&15;}else if(a>=0xf0&&a<=0xf4){n=3;min=0x10000;v=a&7;}else throw Error("invalid UTF8 leading byte");if(p+n>bytes.length)throw Error("incomplete UTF8 sequence");for(let j=0;j<n;j++){const c=bytes[p++];if((c&0xc0)!==0x80)throw Error("invalid UTF8 continuation");v=(v<<6)|(c&63);}if(v<min||v>0x10ffff||(v>=0xd800&&v<=0xdfff))throw Error("noncanonical UTF8 codepoint");emit(v);}pieces.push(tmp.join(""));return pieces.join("");}

 const lines=raw.split("\n");
 for(let n=0;n<lines.length;n++){
  const at=lines[n].indexOf(marker);if(at<0)continue;
  const encoded=lines[n].slice(at+marker.length).trim();if(!encoded.startsWith("{"))continue;
  const r=JSON.parse(encoded);recordCount++;
  need(r.path===names[files.length],"fixed original record order");
  if(r.kind==="begin"){
   need(current===null,"unique begin");need(r.part_bytes_bound===12288,"exact original part bound");
   need(Number.isSafeInteger(r.complete_identity.bytes)&&r.complete_identity.bytes>=0&&r.complete_identity.bytes<=2097152,"bounded actual original file");
   need(r.part_count===Math.ceil(r.complete_identity.bytes/12288),"exact part population including empty");
   current={path:r.path,identity:r.complete_identity,count:r.part_count,parts:[],offset:0,lines:[n+1]};
  }else if(r.kind==="part"){
   need(current!==null,"part after begin");need(r.ordinal===current.parts.length&&r.offset_bytes===current.offset,"ordered complete part");
   const b=b64(r.base64);need(b.length===r.bytes&&b.length>0&&b.length<=12288,"complete part length");
   need(H.digest(b)===r.sha256&&H.gitObjectSha(b,"blob")===r.blob_sha,"complete part SHA and Git identity");
   need(current.offset+b.length<=current.identity.bytes,"part within whole file");current.parts.push(b);current.offset+=b.length;current.lines.push(n+1);
  }else{
   need(r.kind==="end"&&current!==null,"complete original end");
   need(r.part_count===current.count&&r.part_count===current.parts.length&&r.complete_bytes===current.offset&&same(r.complete_identity,current.identity),"complete boundaries and whole length");
   const b=new Uint8Array(current.offset);let pos=0;for(const p of current.parts){b.set(p,pos);pos+=p.length;}
   const text=utf8(b);need(same(H.identity(text),current.identity),"whole exact original UTF8 identity");
   current.lines.push(n+1);files.push({path:current.path,identity:current.identity,part_count:current.count,terminal_lines:current.lines,raw:text});current=null;
  }
 }
 need(current===null&&files.length===6,"all six complete original files");
 const by=Object.fromEntries(files.map(f=>[f.path,f]));
 const pre=JSON.parse(by[names[0]].raw),report=JSON.parse(by[names[4]].raw),readback=JSON.parse(by[names[5]].raw);
 need(pre.schema==="heptatorch.fixed-upstream.transport-SOURCE-preflight.v1"&&pre.status==="PASS_COMPLETE_SOURCE_INPUTS","actual input admission");
 need(pre.inputs.length===12&&pre.compiled_python.length===6&&pre.actual_CPython===true&&pre.actual_native===false&&pre.actual_Torch===false&&pre.actual_HIA_compiler===false,"actual SOURCE population and boundary");
 need(by[names[2]].raw===""&&by[names[3]].raw==="0\n","complete empty stderr and actual zero exit");
 need(report.schema==="heptatorch.fixed-upstream.transport-source-controls.v1"&&report.status==="PASS_BOUNDED_HTTP_TRANSPORT_SOURCE_CONTROLS","actual original control status");
 need(report.complete_checks===35&&report.passed_checks===35&&report.checks.length===35,"actual exact 35 controls");
 need(Array.isArray(expectedNames)&&expectedNames.length===35&&new Set(expectedNames).size===35,"fixed expected names");
 need(JSON.stringify(report.checks.map(r=>r.name))===JSON.stringify(expectedNames)&&report.checks.every(r=>r.status==="PASS"),"every fixed actual control passed in order");
 for(const k of ["actual_CPython","controlled_HTTP_opener","process_globals_restored"])need(report[k]===true,"actual true flag "+k);
 for(const k of ["actual_network","native_executed","HIA_compiler_executed","Torch_executed","numerical_tensor_math_performed"])need(report[k]===false,"actual false flag "+k);
 need(readback.schema==="heptatorch.fixed-upstream.transport-SOURCE-actual-readback.v1"&&readback.status==="PASS_BOUNDED_TRANSPORT_ACTUAL_CPYTHON_SOURCE_CONTROLS_ONLY","complete actual readback status");
 need(readback.transport_source_controls===35&&readback.complete_primary===null&&readback.missing_or_unreadable_files.length===0&&readback.complete_validation_failures.length===0,"original absence of readback failure");
 need(readback.files.length===5&&readback.files.every((p,i)=>p.path===names[i]&&same(p,by[names[i]].identity)),"all five original readback file identities");
 need(readback.complete_original_exit_codes["transport-controls"]===0&&Object.values(readback.actual_workflow_step_outcomes).every(v=>v==="success"),"original process and step outcomes");
 need(readback.original_reports_modified===false&&readback.actual_native===false&&readback.actual_Torch===false&&readback.full_PyTorch_qualification===false,"qualification scope unchanged");
 need(JSON.stringify(readback.complete_original_reports["transport-controls"])===JSON.stringify(report),"whole embedded original report object");
 const start=by[names[5]].raw.indexOf('"complete_original_reports": {');
 const label='"transport-controls": ';
 const pos=by[names[5]].raw.indexOf(label,start)+label.length;
 need(start>=0&&pos>=start&&by[names[5]].raw[pos]==="{","original embedded report span");
 let depth=0,string=false,escape=false,end=-1;
 for(let p=pos;p<by[names[5]].raw.length;p++){const c=by[names[5]].raw[p];if(string){if(escape)escape=false;else if(c==="\\")escape=true;else if(c==='"')string=false;continue;}if(c==='"'){string=true;continue;}if(c==="{")depth++;if(c==="}"&&--depth===0){end=p+1;break;}}
 need(end>pos,"whole embedded original JSON boundary");
 const embedded=by[names[5]].raw.slice(pos,end).split("\n").map((line,i)=>i?line.slice(4):line).join("\n")+"\n";
 need(embedded===by[names[4]].raw,"all exact original report bytes retained within final readback");
 return {schema:"heptatorch.fixed-upstream.transport-source-complete-console-decoder-return.v1",checks,record_count:recordCount,complete_terminal:H.identity(raw),files,
  actual:{CPython:true,controls:35,complete_actual_control_names:expectedNames,controlled_HTTP_opener:true,real_file_IO:true,actual_network:false,native:false,HIA:false,Torch:false,full_PyTorch_qualification:false}};
}
