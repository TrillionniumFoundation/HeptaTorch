(function verify(original_text,before_raw,binary_raw,after_raw,H) {
"use strict";
function unb64(s){if(!/^(?:[A-Za-z0-9+/]{4})*(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?$/.test(s))throw Error("base64");const chars="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/",o=[];for(let i=0;i<s.length;i+=4){const a=chars.indexOf(s[i]),b=chars.indexOf(s[i+1]),c=s[i+2]==="="?0:chars.indexOf(s[i+2]),d=s[i+3]==="="?0:chars.indexOf(s[i+3]);o.push((a<<2)|(b>>4));if(s[i+2]!=="=")o.push(((b&15)<<4)|(c>>2));if(s[i+3]!=="=")o.push(((c&3)<<6)|d);}return new Uint8Array(o);}
function utf8decode(b){let s="";for(let i=0;i<b.length;){const a=b[i++];let n,v,min;if(a<128){s+=String.fromCharCode(a);continue;}if(a>=194&&a<=223){n=1;v=a&31;min=128;}else if(a>=224&&a<=239){n=2;v=a&15;min=2048;}else if(a>=240&&a<=244){n=3;v=a&7;min=65536;}else throw Error("UTF8 lead");for(let j=0;j<n;j++){if(i>=b.length||(b[i]&192)!==128)throw Error("UTF8 continuation");v=(v<<6)|(b[i++]&63);}if(v<min||v>0x10ffff||(v>=0xd800&&v<=0xdfff))throw Error("UTF8 scalar");s+=String.fromCodePoint(v);}return s;}

function need(value,message){if(!value)throw new Error(message);}
const expected={"bytes":5134,"sha256":"b3606b96e281268b1d781e66ab2640ee467cdfc502c3f333ed18199f89fef04d","git":"0d42c9923b8aeda3f87e752f51eaab2276e146d7","version":"66306:94181393:5134:1798540574401919355:1798540574401919355","path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/ai-current-source-inputs-v1/logical/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1.ADJOINT_ADD_WORD_EXACT_DELTA.v1.json","top_level_fields":["schema","name","source","entry"]};
const before=JSON.parse(before_raw), read=JSON.parse(binary_raw), after=JSON.parse(after_raw);
need(before_raw===after_raw,"complete before/after file_info byte equality");
need(before.path===expected.path && before.size===expected.bytes && before.sha256===expected.sha256 && before.version===expected.version,"exact historical file identity");
need(read.path===before.path && read.version===before.version && read.offset===0 && read.size===expected.bytes && read.next_offset===expected.bytes && read.eof===true && read.chunk_sha256===expected.sha256,"one complete version-fixed binary read");
const decoded=unb64(read.data_base64);
need(decoded.length===expected.bytes && H.sha256(decoded)===expected.sha256,"complete binary length and SHA256");
need(utf8decode(decoded)===original_text && H.sha256(H.utf8(original_text))===expected.sha256 && H.git(original_text)===expected.git,"exact UTF8 original and Git identity");
const delta=JSON.parse(original_text);
need(JSON.stringify(Object.keys(delta))===JSON.stringify(["schema","name","source","entry"]),"original four fields");
need(delta.schema==="r47.current47.single-complete-adjoint-scalar-primitive-delta.v1" && delta.name==="normalization_cast_add_word_r46_v1","original delta identity");
need(delta.source.path==="/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/COMPLETE_E09_TO_CURRENT_FUNCTION_DELTA.json" && delta.source.bytes===1578963 && delta.source.sha256==="2cf391aebe36ba382e3a1846ac80cd4237c624bdfe9ce9dbb6837b2a4481191f","original source metadata retained");
const bodies={before:{bytes:1169,sha256:"c67def37254a857b8ef2fdf918254fd0dc3a7c66e7393a6626ccc4f6b3ab9f03"},after:{bytes:2831,sha256:"6b9ebfd965ba73b138628682a1f03d86214962205cf5f382e666097e793f7b50"}};
for(const name of ["before","after"]){const p=H.pin(delta.entry[name].text);need(p.bytes===bodies[name].bytes&&p.sha256===bodies[name].sha256&&delta.entry[name].bytes===p.bytes&&delta.entry[name].sha256===p.sha256,"complete "+name+" body");}
need(delta.entry.ABI_unchanged===true && delta.entry.before.text.split("\n")[0]===delta.entry.after.text.split("\n")[0],"complete ABI header identity");
const calls=["addf","half_addsub_f64","normalization_cast_word_r46_v1"];
need(JSON.stringify(delta.entry.before_calls)===JSON.stringify(calls) && JSON.stringify(delta.entry.after_calls)===JSON.stringify(calls),"original declared callee lists");
return {schema:"r56.exact-original-adjoint-delta-recovery-check.v1",status:"PASS_COMPLETE_ORIGINAL_BYTE_RECOVERY",original:{bytes:expected.bytes,sha256:expected.sha256,git:expected.git},source_path:expected.path,version:expected.version,full_file_info_before_after_equal:true,whole_binary_eof:true,original_utf8_unchanged:true,body_identities:bodies,original_metadata_preserved:true,model_executed:false,full_source_qualification:false};
})
