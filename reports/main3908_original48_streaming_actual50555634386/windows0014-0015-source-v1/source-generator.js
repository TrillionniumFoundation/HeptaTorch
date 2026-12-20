function deriveFinalTwoWindowSource(I,U,G){
"use strict";
const checks=[],edits=[];function need(x,m){if(!x)throw Error("W14/W15 SOURCE derivation: "+m);checks.push(m);}
need(I.schema==="heptatorch.main3908.fixed1071.windows14and15.source-derivation-input.v1"&&U.identity(I.complete_before_source).bytes===I.before.bytes&&U.identity(I.complete_before_source).sha256===I.before.sha256&&G(I.complete_before_source)===I.before.blob_sha,"whole original reviewed W13 factory");
let raw=I.complete_before_source;
function replace(a,b,label){const at=raw.indexOf(a);need(at>=0&&raw.indexOf(a,at+1)<0,"one exact complete edit "+label);const before=raw;raw=raw.slice(0,at)+b+raw.slice(at+a.length);need(raw.slice(0,at)+a+raw.slice(at+b.length)===before,"whole reverse "+label);edits.push({label,character_offset:at,before:a,after:b,complete_before:U.identity(before),complete_after:U.identity(raw)});}
replace("function createMain3908Window13Source(","function createMain3908Windows14And15Source(","independent SOURCE-only factory name");
replace('throw Error("W13 SOURCE: "+m)','throw Error("W14/W15 SOURCE: "+m)',"SOURCE diagnostic scope");
const at=raw.indexOf("  const expected=n===13?"),end=raw.indexOf('  const found=artifacts.artifacts.filter',at);
need(at>=0&&end>at,"complete original fixed output artifact and ordinal checks");
replace(raw.slice(at,end),'  const expected=n===14?{id:17371821230,bytes:56010,sha256:"7cace4e7a1e1cc6363630a3120afc85f4a21bb8ee55f0f3b4ef2f4726d3d627b"}:{id:17372291010,bytes:56345,sha256:"550d53d6ea37d21485301ba1d95178ea9d6ca20a56bfba7d5f16db1054452a8c"};\n  need(n===14||n===15,"only fixed W14 or W15 producer metadata");\n',"same original metadata checker with exact two final output artifacts");
const begin=raw.indexOf("async function prepare("),finish=raw.indexOf("return Object.freeze({prepare,bindPublishedW12});",begin);
need(begin>=0&&finish>begin&&I.complete_new_prepare.startsWith("async function prepare(")&&I.complete_new_prepare.endsWith("\n}"),"entire historical preparation and late-parent source range");
replace(raw.slice(begin,finish),I.complete_new_prepare+"\n","complete two-window pending-only preparation replaces W13-specific parent adapter");
replace("return Object.freeze({prepare,bindPublishedW12});","return Object.freeze({prepare});","no new actual or premature late-parent capability");
new Function(raw+";return createMain3908Windows14And15Source;");
let reversed=raw;for(const e of edits.slice().reverse()){need(reversed.slice(e.character_offset,e.character_offset+e.after.length)===e.after,"exact reverse site "+e.label);reversed=reversed.slice(0,e.character_offset)+e.before+reversed.slice(e.character_offset+e.after.length);}
need(reversed===I.complete_before_source,"entire factory byte-for-byte inverse");
return{schema:"heptatorch.main3908.fixed1071.windows14and15.source-derivation.v1",complete_before_source:I.complete_before_source,complete_after_source:raw,before:I.before,after:{blob_sha:G(raw),...U.identity(raw)},complete_edits:edits,checks:checks.length,complete_checks:checks,all_whole_inverses_equal:true,original12_sources_modified:false,original_loader_modified:false,actual_calls:0};
}