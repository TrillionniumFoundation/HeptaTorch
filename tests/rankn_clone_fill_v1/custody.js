"use strict";
// The three original validators and the bounded codec are loaded byte-for-byte.
const fs = require("node:fs");
const path = require("node:path");
const crypto = require("node:crypto");
const HERE = __dirname;
const ROOT = path.resolve(HERE, "../..");
const INPUTS = path.join(HERE, "reference_inputs");
const PINS = {
  "reference151e2.json": [4271434, "3480067dff678ef8d59b90137f4807c37b9580ab4f16a326555eda0ad0bff21d"],
  "transport153cb.json": [2166473, "b654c8fd0973a9c28ca7555b4ad5dc7f0621dfcc09352d79d36505122d5d88ff"],
  "complete-custody-root.json": [16431, "8d5b76b01f68d30ad18624f0768ec9e6dbd08e9e42b407b4030d1397f23ff6d8"],
  "bounded-codec.js": [5252, "ad4b5882a3e4b239070c84716e33afc2cdf7d3141d67de553a55dba20e47c342"],
  "prior-semantic-closure.json": [6946, "f2b7ef0048a018dd002efef7857c0f96266c6cfcdbc009f44cc615f01b6eaa5a"]
};
const need = (ok, message) => { if (!ok) throw Error(message); };
const hash = (raw, algorithm="sha256") => crypto.createHash(algorithm).update(raw).digest("hex");
const git = raw => crypto.createHash("sha1").update(Buffer.from("blob " + raw.length + "\0")).update(raw).digest("hex");
function readFixed(name) {
  const file=path.join(INPUTS,name), before=fs.lstatSync(file), raw=fs.readFileSync(file), after=fs.lstatSync(file);
  need(before.isFile() && !before.isSymbolicLink() && before.nlink===1 &&
       before.ino===after.ino && before.size===after.size && before.mtimeMs===after.mtimeMs &&
       before.ctimeMs===after.ctimeMs, "stable complete original reference input");
  need(raw.length===PINS[name][0] && hash(raw)===PINS[name][1], "entire fixed original input: "+name);
  return raw;
}
const codecRaw=readFixed("bounded-codec.js");
const codec=(new Function(codecRaw.toString("utf8")+"\nreturn {decode:boundedUtf8Decode,inflate:inflateBoundedZlib,parse:losslessJson};"))();
const {decode,inflate,parse}=codec;
const h={
  utf8: text => { need(typeof text==="string","literal UTF-8 input"); return new Uint8Array(Buffer.from(text,"utf8")); },
  sha256: raw => hash(Buffer.from(raw)),
  gitBlob: raw => git(Buffer.from(raw)),
  base64: text => {
    need(typeof text==="string" && /^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(text),
         "complete canonical base64 stream");
    const raw=Buffer.from(text,"base64");
    need(raw.toString("base64")===text,"base64 full byte roundtrip");
    return new Uint8Array(raw);
  }
};
function canon(value) {
  if (Array.isArray(value)) return "["+value.map(canon).join(",")+"]";
  if (value!==null && typeof value==="object")
    return "{"+Object.keys(value).sort().map(k=>JSON.stringify(k)+":"+canon(value[k])).join(",")+"}";
  need(value===null || typeof value!=="number" || Number.isFinite(value),"finite canonical JSON");
  return JSON.stringify(value);
}
const eq=(a,b,message)=>need(canon(a)===canon(b),message);
function ex(sdk) {
  need(sdk && sdk.isError!==true && Array.isArray(sdk.content),"positive retained SDK body");
  const parts=sdk.content.filter(x=>x.type==="text");
  need(parts.length===1 && typeof parts[0].text==="string","one complete original SDK text");
  return parts[0].text;
}
const AUTHORITIES={
  "1a2717a1c2e-10ced-151e2": {
    sha256:"147add1f086f1fbd957b3624e56abda4132cdc1ec4d3678f23ea40855757c00f",
    request_sha256:"73cc8a547e78fd9c89c865627303b4cf25c659d95f7feb801e6673e9d128c310",
    digest:"180f3a25b8e9125d6fc401fb12c8b1f5d049685611ea9c6b3686831ffdc7cb3c",
    stdout:66251,stderr:0
  },
  "1a2719f0c2b-10ced-153cb": {
    sha256:"79857fb5b564c81b58d0b46e2af0a310bd5df1959f33ac91c33333080f23b607",
    request_sha256:"acc7ec50408b1a097bbf54f73a130fdb5b34cef70bfa5b7ac78d4bf37f0e655d",
    digest:"509b25d268e19ef6bc12ae88cd0adc2c2c793dc923c9e6a67c13c128d72cbdac",
    stdout:1150,stderr:0
  }
};
function verifyH(pin,job,request) {
  const expected=AUTHORITIES[job];
  need(expected && pin.sha256===expected.sha256 && hash(h.utf8(pin.text))===pin.sha256,
       "entire separately fixed original authority");
  const authority=parse(pin.text);
  need(authority.job_id===job,"one exact original authority job");
  eq(authority.request,request,"all original request fields");
  need(hash(h.utf8(canon(request)))===expected.request_sha256,"exact approved complete original request");
  const launch=parse(authority.launch_raw),terminal=parse(authority.terminal_raw);
  need(launch.reused===false && launch.audit_recorded===true && launch.local_record_pending===false &&
       launch.launch.ok===true && launch.job.launch_state==="launched" && launch.job.launch_error===null,
       "actual unique original launch without reuse or pending record");
  need(launch.job.id===job && launch.job.request_digest===expected.digest &&
       launch.job.request_fingerprint.__hepta_exact_integer_v1__===BigInt("0x"+expected.digest.slice(0,16)).toString(),
       "original durable job/request identity with lossless fingerprint");
  for(const key of ["args","cwd","executable","host","idempotency_key"])
    eq(launch.job[key],request[key],"entire original launch "+key);
  eq(launch.job.env_keys,Object.keys(request.env).sort(),"exact original environment names");
  need(terminal.job_id===job && terminal.state==="succeeded" && terminal.exit_code===0 &&
       terminal.audit_recorded===true && terminal.terminal_publication_protocol===1,
       "original completed successful terminal");
  for(const key of ["automatic_retry","cancelled","timed_out"]) need(terminal[key]===false,"original "+key);
  for(const key of ["output_complete","output_durable","terminal_publication_confirmed"])
    need(terminal[key]===true,"original "+key);
  need(Array.isArray(authority.output_pages_raw) && authority.output_pages_raw.length>0,
       "all retained original output pages");
  const chunks={stdout:[],stderr:[]}, sizes={stdout:0,stderr:0};
  let last=null;
  for(const text of authority.output_pages_raw) {
    const page=parse(text); need(page.job_id===job,"original stream job identity");
    for(const name of ["stdout","stderr"]) {
      const row=page[name];
      need(typeof row.bytes_hex==="string" && /^(?:[0-9a-f]{2})*$/.test(row.bytes_hex),"canonical full original hex");
      const raw=Buffer.from(row.bytes_hex,"hex");
      need(row.offset===sizes[name] && row.next_offset===sizes[name]+raw.length &&
           Number.isSafeInteger(row.size) && row.size>=row.next_offset && typeof row.eof==="boolean" &&
           (!row.eof || row.size===row.next_offset),"contiguous complete original stream pages");
      need(decode(new Uint8Array(raw))===row.text,"literal original hex/text equality");
      chunks[name].push(raw); sizes[name]+=raw.length;
    }
    last=page;
  }
  const streams={};
  for(const name of ["stdout","stderr"]) {
    need(last[name].eof===true && last[name].size===sizes[name] && sizes[name]===expected[name],
         "complete original stream final EOF and extent");
    eq(terminal.log_bytes[name],{seen:sizes[name],stored:sizes[name]},"terminal exact original byte counts");
    need(terminal.log_synced[name]===true && terminal.log_truncated[name]===false &&
         terminal.log_errors[name]===null,"untruncated durable original logs");
    streams[name]=decode(new Uint8Array(Buffer.concat(chunks[name])));
  }
  return {...streams,proof:{job_id:job,stdout_bytes:sizes.stdout,stderr_bytes:sizes.stderr,
    authority_sha256:pin.sha256,original_request_launch_terminal_and_all_pages_verified:true}};
}
function writeOriginal(output,name,text) {
  need(!path.isAbsolute(name) && !name.split("/").includes(".."),"safe original body path");
  const destination=path.join(output,name);
  fs.mkdirSync(path.dirname(destination),{recursive:true});
  fs.writeFileSync(destination,text,{encoding:"utf8",flag:"wx"});
}
function main() {
  need(process.argv.length===4,"custody.js <fresh-output> <fresh-original-verification-report>");
  const output=path.resolve(process.argv[2]), checkerReportPath=path.resolve(process.argv[3]);
  need(!fs.existsSync(output),"fresh custody output"); fs.mkdirSync(output,{recursive:true});
  const complete=parse(decode(readFixed("reference151e2.json")));
  const v=parse(complete.verification_input.text);
  need(hash(h.utf8(complete.verification_input.text))==="6aed83caac9149b8a857ceb92d795445a33496201fcadb7e29782baa7ccb6df7",
       "complete original verifier input");
  const root=parse(decode(readFixed("complete-custody-root.json")));
  const transport=parse(decode(readFixed("transport153cb.json")));
  const prior=parse(decode(readFixed("prior-semantic-closure.json")));
  const actualChecker=fs.readFileSync(checkerReportPath);
  need(actualChecker.length===29129 && hash(actualChecker)==="9659d6cb7695c96abba04e3ca6a264e1a32d1286206c6870ed395cc5d5647ed7" &&
       decode(new Uint8Array(actualChecker))===complete.local_verification_report.text,
       "new original checker result equals complete historical original bytes");
  const checked=parse(decode(new Uint8Array(actualChecker)));
  need(checked.full17_snapshot_checks===prior.observed.actual_17_field_snapshots_checked &&
       checked.counts.observed===prior.observed.fixed_cases &&
       checked.counts.fill_calls===prior.observed.fill_calls &&
       checked.counts.fill_success===prior.observed.fill_successes &&
       checked.counts.fill_rejected===prior.observed.fill_refusals,
       "fresh semantic checker supplies all old custody population denominators");
  const functions={};
  for(const name of ["root_transport_decoder","root_original_body_decoder","root_custody_validator"]) {
    const original=root[name]; need(typeof original==="string","complete frozen original validator source");
    functions[name]=(new Function("return ("+original+");"))();
    writeOriginal(output,"producer/"+name+".js",original);
  }
  const anchorRaw=fs.readFileSync(path.join(ROOT,"compatibility/pytorch-official-wheel-members.json"));
  need(anchorRaw.length===2227036 && hash(anchorRaw)==="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0" &&
       git(anchorRaw)==="6f9073c409a3d7abcbe2475635a7c4f4254ef1f9","entire official member anchor");
  const anchor=parse(decode(new Uint8Array(anchorRaw)));
  const original=functions.root_original_body_decoder(v,h,ex,decode);
  const approval=parse(transport.authority.text);
  eq(approval,transport.authority.value,"entire original transport authority/value equality");
  const restored=functions.root_transport_decoder(transport,approval,v,h,canon,ex,verifyH,decode,inflate,parse);
  const custody=functions.root_custody_validator(v,original.files,restored.tables[0].table,
                restored.tables[1].table,anchor,prior,h,canon,verifyH,parse);
  eq(restored.report,root.transport_report,"fresh execution of entire original transport predicates");
  eq(original.proof,root.original_body_report,"fresh execution of entire original body predicates");
  eq(custody,root.custody_report,"fresh execution of entire original full-custody predicates");
  for(const [name,text] of Object.entries(original.files)) writeOriginal(output,"original/"+name,text);
  restored.tables.forEach((value,index)=>writeOriginal(output,"original/reference-capsule/installed-"+(index?"after":"before")+".json",value.file.text));
  for(const [name] of Object.entries(PINS)) writeOriginal(output,"producer/reference_inputs/"+name,decode(readFixed(name)));
  writeOriginal(output,"producer/official-wheel-members.json",decode(new Uint8Array(anchorRaw)));
  const report={schema:"heptatorch.clone-fill.complete-historical-custody-replay.v1",
    status:"PASS_ALL_ORIGINAL_FILL48_CUSTODY_AND_SEMANTIC_RECORDS_REEXECUTED",
    transport:restored.report,bodies:original.proof,custody,
    fixed_original_validator_source_sha256:Object.fromEntries(Object.keys(functions).map(name=>[name,hash(h.utf8(root[name]))])),
    bounded_codec_sha256:hash(codecRaw),outer_reader_sha256:hash(fs.readFileSync(__filename)),
    actual_checker_report_sha256:hash(actualChecker),all_original_function_source_strings_unchanged:true,
    all_three_original_validator_functions_executed_here:true,
    complete_original_python_checker_report_checked_here:true,
    legacy_inner_previous_checker_reexecuted_flag_retained:true,
    official_installation_members_validated_each:12567,
    original_reference_collected_again:false,new_torch_or_native_execution:false,
    full_native_fill48_qualification:false,full_pytorch_rewrite_complete:false};
  writeOriginal(output,"report.json",JSON.stringify(report,null,2)+"\n");
  process.stdout.write(JSON.stringify({status:report.status,whole_tables:2,members_each:12567,
    cases:48,calls:112,snapshots:1568})+"\n");
}
main();
