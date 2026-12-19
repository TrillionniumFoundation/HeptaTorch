function verify_component_originals(archive, helpers, support) {
  const {decode,encode,pinBytes,utf8}=support;
  const need=(ok,message)=>{if(!ok)throw Error(message)};
  need(archive.schema==="heptatorch.complete-original-records-lossless.v1" && archive.records.length===55,"complete 55 original records");
  const records=new Map();
  for(const row of archive.records){
    need(!records.has(row.relative),"unique original record");
    const raw=row.encoding==="base64"?decode(row.content):utf8(row.content);
    need(row.encoding==="utf-8"||encode(raw)===row.content,"canonical original base64");
    const p=pinBytes(raw);need(p.bytes===row.original.bytes&&p.sha256===row.original.sha256,"whole original bytes "+row.relative);
    records.set(row.relative,{row,raw});
  }
  const raw=p=>{need(records.has(p),"required entire original "+p);return records.get(p).raw};
  const text=p=>records.get(p).row.content;
  const json=p=>JSON.parse(text(p));
  const eq=(a,b)=>a.length===b.length&&a.every((v,i)=>v===b[i]);
  const prefix="passed7863/order-component-native-v1/",prepared="passed7863/order-component-prepared-v1/";
  const plan=json(prepared+"cases.json"),report=json(prefix+"report.json");
  need(plan.cases===576&&plan.rows.length===576&&report.status==="PASS_F64_COMPARISON_COMPONENT_NATIVE_ONLY","actual component-only success");
  need(report.cases===576&&report.word_comparisons===2304&&report.word_differences===0&&!report.whole_optimizer_qualified&&!report.fixed_Torch_semantics_qualified&&!report.full_PyTorch_rewrite_complete,"complete scope and original word counts");
  need(eq(raw(prepared+"cases.json"),raw("failed781c/order-component-prepared-v1/cases.json")),"unchanged cases across actual link refusal");
  const words=plan.rows.filter((r,i)=>i%24===0).map(r=>r.a);
  need(words.length===24&&new Set(words).size===24,"all 24 distinct IEEE words");
  const request=raw(prefix+"observe.input"),observed=raw(prefix+"observe.stdout"),expected=raw(prefix+"expected.stdout");
  need(request.length===576*32&&observed.length===576*48&&eq(observed,expected),"all complete request and output frames");
  const reqView=new DataView(request.buffer,request.byteOffset,request.byteLength),outView=new DataView(observed.buffer,observed.byteOffset,observed.byteLength);
  const scratch=new DataView(new ArrayBuffer(8));
  const number=w=>{scratch.setBigUint64(0,w,true);return scratch.getFloat64(0,true)};
  const magic=(b,at,s)=>[...s].every((c,i)=>b[at+i]===c.charCodeAt(0));
  let compared=0,negativeZeroWords=0,nanOperands=0;
  for(let i=0;i<576;i++){
    const row=plan.rows[i],a=BigInt("0x"+row.a),b=BigInt("0x"+row.b),af=number(a),bf=number(b);
    need(row.a===words[Math.floor(i/24)]&&row.b===words[i%24],"complete Cartesian order");
    const less=af<bf?1n:0n,maximum=Number.isNaN(af)?a:Number.isNaN(bf)?b:af<bf?b:a;
    need(row.less===Number(less)&&row.maximum===maximum.toString(16).padStart(16,"0"),"independent DataView oracle");
    need(magic(request,i*32,"HTOWNR01")&&reqView.getBigUint64(i*32+8,true)===16n&&reqView.getBigUint64(i*32+16,true)===a&&reqView.getBigUint64(i*32+24,true)===b,"actual original request frame");
    need(magic(observed,i*48,"HTOWNS01")&&outView.getBigUint64(i*48+8,true)===32n,"actual original output frame");
    const wanted=[less,maximum,a,b];
    for(let j=0;j<4;j++){need(outView.getBigUint64(i*48+16+8*j,true)===wanted[j],"full exact u64 word "+i+"/"+j);compared++;}
    need(Object.keys(report.rows[i]).sort().join(",")==="a,b,index,less,maximum"&&report.rows[i].index===i&&["a","b","less","maximum"].every(k=>report.rows[i][k]===row[k]),"original complete report row");
    negativeZeroWords+=Number(a===0x8000000000000000n)+Number(b===0x8000000000000000n);nanOperands+=Number(Number.isNaN(af))+Number(Number.isNaN(bf));
  }
  for(const phase of ["compile","link","observe"]){
    const terminal=json(prefix+phase+".terminal.json"),request=json(prefix+phase+".request.json");
    need(terminal.exit_code===0&&terminal.started&&terminal.stdout_EOF&&terminal.stderr_EOF&&!terminal.timed_out&&raw(prefix+phase+".stderr").length===0,"actual phase terminal");
    need(request.timeout_seconds===120,"original fixed phase budget");
    for(const stream of ["stdout","stderr"]){const actual=pinBytes(raw(prefix+phase+"."+stream));need(actual.bytes===terminal[stream].bytes&&actual.sha256===terminal[stream].sha256,"complete phase stream pin");}
  }
  const failedPrefix="failed781c/order-component-native-v1/";
  need(json(failedPrefix+"compile.terminal.json").exit_code===0&&json(failedPrefix+"link.terminal.json").exit_code===2&&!records.has(failedPrefix+"observe.stdout"),"actual original link refusal retained and no invented observe");
  const source=text(prepared+"source.hepta"),extract=(s,n)=>{const start=s.indexOf("fn "+n+"(");need(start>=0,"complete function present");const end=s.indexOf("\nend\n",start);need(end>start,"whole function end");return s.slice(start,end+5)};
  for(const name of ["adam_f64_less","adam_f64_maximum"])need(extract(source,name)===extract(helpers,name),"entire original frozen helper");
  need(source.includes("state:buffer,entropy:readbuf) -> (buffer,u32) effects(alloc,read,write,trap)"),"actual four-argument production session ABI");
  const object=raw(prefix+"compile.stdout"),link=raw(prefix+"link.input"),image=raw(prefix+"link.stdout");
  need(eq(link.slice(44),object)&&magic(link,0,"HIACGS01")&&new DataView(link.buffer,link.byteOffset,link.byteLength).getBigUint64(36,true)===BigInt(object.length),"whole object in original linker request");
  need(eq(image,raw(prefix+"comparison-native"))&&records.get(prefix+"comparison-native").row.original.mode===320,"actual whole image and mode0500");
  return {schema:"heptatorch.adam-f64-comparison.independent-full-record-review.v1",status:"PASS_ALL55_ORIGINALS_AND_576_NATIVE_COMPONENT_CASES",records:55,failed_original_records:24,successful_original_records:31,cases:576,exact_u64_words:compared,differences:0,negative_zero_operands:negativeZeroWords,nan_operands:nanOperands,request:pinBytes(request),stdout:pinBytes(observed),actual_report:pinBytes(raw(prefix+"report.json")),image:pinBytes(image),original_link_refusal_retained:true,original_phase_timeout_seconds:120,whole_optimizer_qualified:false,fixed_Torch_semantics_qualified:false};
}
