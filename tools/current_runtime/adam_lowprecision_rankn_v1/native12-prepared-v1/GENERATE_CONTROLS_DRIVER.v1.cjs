#!/usr/bin/env node
"use strict";
// Pure controller derivation from an actual new completed native65 record.
const fs=require('node:fs'),path=require('node:path'),crypto=require('node:crypto'),vm=require('node:vm');
const expected={runtime:{bytes:16091283,sha256:'bcf7293f6aacc85c64f73a0128e363c8b17679540fa14c3b5ec9b233823b920b'},profile:{bytes:29401,sha256:'9def2c9ccb7bd1168838ba5f293fcdd3da7ad76b583aa791c84cd313b2ad452d'}};
function need(x,m){if(!x)throw Error(m);}
function pin(b){if(typeof b==='string')b=Buffer.from(b);return {bytes:b.length,sha256:crypto.createHash('sha256').update(b).digest('hex')};}
function same(a,b,m){need(a.bytes===b.bytes&&a.sha256===b.sha256,m);}
function read(p,want){need(path.isAbsolute(p),'absolute input');const a=fs.lstatSync(p,{bigint:true});need(a.isFile()&&!a.isSymbolicLink(),'regular exact input');const b=fs.readFileSync(p),z=fs.lstatSync(p,{bigint:true});for(const k of ['dev','ino','size','mtimeNs','ctimeNs'])need(a[k]===z[k],'stable exact read');if(want)same(pin(b),want,p);return b;}
const args={};for(let i=2;i<process.argv.length;i+=2){need(process.argv[i].startsWith('--')&&process.argv[i+1],'key/value arguments');const k=process.argv[i].slice(2);need(!(k in args),'unique option');args[k]=path.resolve(process.argv[i+1]);}
need(Object.keys(args).sort().join(',')==='cold,frozen,helpers,output,package','complete exact options');
need(!fs.existsSync(args.output),'fresh controller output');
const allInputs=[];function input(p,w){const b=read(p,w);allInputs.push({path:p,content:pin(b)});return b;}
const pr=input(path.join(args.package,'PROFILE.json'),expected.profile),profile=JSON.parse(pr);
const runtime=input(path.join(args.package,'source82/tools/current_runtime/source/runtime.hepta'),expected.runtime);
need(profile.source_counts.functions===4626&&profile.source_counts.blocks===44972&&profile.source_counts.instructions===212856&&profile.source_counts.units_planned===64,'exact full source population');
const reportPath=path.join(args.cold,'..','REPORT.json'),rr=input(reportPath),report=JSON.parse(rr);
need(report.status==='PASS_NEW_LOCAL_FRESH65_BUILD_DIAGNOSTIC_ONLY'&&report.exit_code===0&&report.stdout_EOF===true&&report.stderr_EOF===true&&report.whole_inputs_after_equal===true,'actual complete original native65 outer status');
const br=input(path.join(args.cold,'build.json')),build=JSON.parse(br);
need(build.status==='PASS_NATIVE_BUILD_ONLY'&&build.objects_reused===false&&build.all_inputs_unchanged===true&&build.link_exit===0&&build.source_sha256===expected.runtime.sha256,'actual new source compile/link identity');
need(build.units.length===64&&build.processes.length===65&&build.complete_core_bodies_matched===4626,'complete actual population');
for(const row of build.processes)need(row.started===true&&row.exit_code===0&&row.stdout_EOF===true&&row.stderr_EOF===true&&row.elapsed_seconds<=120,'all original actual process terminals');
const image=input(path.join(args.cold,'heptatorch'));same(pin(image),{bytes:build.native_bytes,sha256:build.native_sha256},'actual image matches build');need(image.length>0&&image.length<=16777216,'unchanged original image cap');
const gs=input(path.join(args.frozen,'GENERATE_CONTROLS.v2.js'),{bytes:7931,sha256:'bd4d7c7f660f84c932a1ce6d77f3d6710dbe4b180ec9b254e152f0e243d09d32'}).toString();
const originals=input(path.join(args.frozen,'COMPLETE_ORIGINAL_CONTROLS.json'),{bytes:49426,sha256:'1e35fc6d8e6872da675b94699c8749adb1e964d98926ac1b5df1d7d64ea8b807'});
const generate=vm.runInNewContext('('+gs+')',{}, {timeout:1000});
const pins={runtime:expected.runtime,profile:expected.profile,image:pin(image),build:pin(br),native_report:pin(rr),actual_native65_status:report.status,actual_native65_exit:report.exit_code,source_units:64,actual_native_processes:65};
const generated=generate(JSON.parse(originals),pins,pin);
const helpers={};for(const [name,want]of Object.entries({'PROC_EXIT_NATIVE_HELPERS.v2.py':{bytes:43508,sha256:'1fffb931430480a70c57d31b1c4974c50eac401b2048572feb4fb87dcf6b4c13'},'PROC_EXIT_PIPE_SUPERVISOR.v3.py':{bytes:15445,sha256:'26bc6800d11dc5f832bdd7e9ec209ab98e791fc9fe7f6cd82ba6a88df80c20e0'}}))helpers[name]=input(path.join(args.helpers,name),want);
fs.mkdirSync(args.output,{recursive:false});function put(name,b){if(typeof b==='string')b=Buffer.from(b);const p=path.join(args.output,name);fs.writeFileSync(p,b,{flag:'wx'});need(fs.readFileSync(p).equals(b),'whole output readback');return {path:name,...pin(b),git_blob_sha:crypto.createHash('sha1').update(Buffer.from('blob '+b.length+'\0')).update(b).digest('hex')};}
const files=[];for(const [name,s]of Object.entries(generated.files))files.push(put(name,s));for(const [name,b]of Object.entries(helpers))files.push(put(name,b));
files.push(put('ACTUAL_NATIVE_PINS.json',JSON.stringify(pins,null,2)+'\n'));
files.push(put('COMPLETE_CONTROL_RELATIONS.json',JSON.stringify({schema:'heptatorch.adam-lowp-rankn.native12-full-control-relations.v1',relations:generated.relations,actual_native_pins:pins,scope:'Controller derivation only. All old/new full controller bodies are preserved. Full source113/65 image reader and lawful public native12 remain separate required executions.'},null,2)+'\n'));
for(const r of allInputs)same(pin(read(r.path)),r.content,'every generator input unchanged');
put('REPORT.json',JSON.stringify({schema:'heptatorch.adam-lowp-rankn.native12-controls-prepared.v1',status:'PREPARED_BOUND_TO_REPORTED_NATIVE65_FULL_READER_PENDING',files,inputs:allInputs,actual_native_pins:pins,new_native_execution:false,Torch_execution:false,source_VM_execution:false,application_qualification:false,aggregate_cgroup_qualification:false},null,2)+'\n');
process.stdout.write(JSON.stringify({status:'PREPARED_BOUND_TO_REPORTED_NATIVE65_FULL_READER_PENDING',files:files.length,image:pin(image),application_execution:false})+'\n');
