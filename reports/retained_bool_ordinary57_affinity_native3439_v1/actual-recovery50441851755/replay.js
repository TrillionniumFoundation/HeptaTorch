function replayRecoveredNative3439Files(readCompleteRaw,identityTools){
 return (async()=>{
 "use strict";const I=identityTools,need=(v,m)=>{if(!v)throw Error("native3439 fixed replay: "+m);};
 const manifestRaw=await readCompleteRaw("fixed-inputs.json");const wanted={"bytes":4134,"sha256":"02712493f5bda3a237055925f91e08ca13a3fb231363e816f0621e7bf89606a6"};const mid=I.identity(manifestRaw);need(mid.bytes===wanted.bytes&&mid.sha256===wanted.sha256,"complete immutable input manifest");const manifest=JSON.parse(manifestRaw),data={};
 const entries=Object.entries(manifest.complete_inputs),reads=await Promise.allSettled(entries.map(async([path,pin])=>{const raw=await readCompleteRaw(path),id=I.identity(raw);need(typeof raw==="string"&&id.bytes===pin.bytes&&id.sha256===pin.sha256,"complete fixed file "+path);return {path,raw};}));
 for(const x of reads){need(x.status==="fulfilled","all full fixed files available");data[x.value.path]=x.value.raw;}
 const index=JSON.parse(data["complete-job.log.index.json"]);let log="";
 for(let j=0;j<index.parts.length;j++){const p=index.parts[j],raw=data[p.path];need(p.ordinal===j&&p.text_offset===log.length&&p.text_length===raw.length,"whole log part ordering");const id=I.identity(raw);need(id.bytes===p.bytes&&id.sha256===p.sha256,"whole log part identity");log+=raw;}
 const logId=I.identity(log);need(logId.bytes===index.whole.bytes&&logId.sha256===index.whole.sha256&&log.length===index.complete_ordered_text_length,"entire original log identity");
 const input={run_raw:data["run.json"],jobs_raw:data["jobs.json"],artifacts_raw:data["artifacts.json"],log_raw:log};
 const parse=new Function(data["primitives/strict-json.js"])(),dep={identity:I,codec:new Function(data["primitives/codec.js"])(),parse,utf8:new Function(data["primitives/strict-utf8.js"]+"\nreturn createStrictUtf8();")(),makeChunkReader:new Function(data["primitives/original-chunk-receiver.js"]+"\nreturn createShort32FailureReceiver;")()};
 const received=new Function("return ("+data["root-receiver.js"]+");")()(input,dep);need(JSON.stringify(received.report,null,2)+"\n"===data["root-receipt.json"],"entire655-check original root receipt");
 const reviewed=new Function("return ("+data["root-native-review.js"]+");")()(received.rawFiles,I,parse);need(JSON.stringify(reviewed,null,2)+"\n"===data["root-native-review.json"],"entire1235-check actual native report review");
 for(const[path,raw]of Object.entries(data))if(path.startsWith("received/"))need(received.rawFiles[path.slice("received/".length)]===raw,"entire readable report "+path);
 return {complete_receipt:received.report,complete_native_report_review:reviewed,complete_original_files:received.rawFiles,qualification:"HOLD",new_native_executed:false,new_Torch_executed:false};
 })();
}
