function reviewMain3722InlineReportParts(input, realSourceJSON, U) {
"use strict";
const checks=[];
const canon=x=>Array.isArray(x)?"["+x.map(canon).join(",")+"]":x&&typeof x==="object"?"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+canon(x[k])).join(",")+"}":JSON.stringify(x);
function check(label,ok,evidence){const row={ordinal:checks.length,label,pass:ok===true,evidence};checks.push(row);if(!row.pass)throw Error(JSON.stringify(row));}
function same(label,a,b){check(label,canon(a)===canon(b),{actual:a,expected:b});}
function body(source,name){const start=source.indexOf("def "+name+"(");check("complete function exists: "+name,start>=0,{start});const m=/\n(?:def |if __name__)/g;m.lastIndex=start+1;const next=m.exec(source);return source.slice(start,next?next.index:source.length);}
const original=input.original_archive,current=input.current_archive;
same("fixed complete original archive",U.identity(original),{bytes:11149,sha256:"f0babd5d210dc58675f52f46a923536eb51547fa7e46981f60e7913c1f0494de"});
same("fixed complete revised archive",U.identity(current),{bytes:16068,sha256:"6dd201772bf82804d8ec6f3b0e379f848ffa8e74684b9b2faf9ac742d0cabbfc"});
same("three complete edits",input.edits.length,3);
let source=original;
const stages=[];
for(const [i,e] of input.edits.entries()){
 same("edit "+i+" whole parent",U.identity(source),e.original);
 check("edit "+i+" unique original extent",source.indexOf(e.before)===e.at&&source.lastIndexOf(e.before)===e.at,{at:e.at});
 source=source.slice(0,e.at)+e.after+source.slice(e.at+e.before.length);
 same("edit "+i+" whole result",U.identity(source),e.derived);
 stages.push({ordinal:i,label:e.label,at:e.at,original:e.original,derived:e.derived});
}
check("all exact forward edits yield complete current source",source===current,U.identity(source));
for(let i=input.edits.length-1;i>=0;i--){
 const e=input.edits[i];
 check("edit "+i+" unique global inverse",source.indexOf(e.after)===e.at&&source.lastIndexOf(e.after)===e.at,{at:e.at});
 const inverse=source.replace(e.after,e.before);
 const coordinate=source.slice(0,e.at)+e.before+source.slice(e.at+e.after.length);
 check("edit "+i+" global and coordinate inverses agree",inverse===coordinate,U.identity(inverse));
 same("edit "+i+" whole restored source",U.identity(inverse),e.original);source=inverse;
}
check("both complete inverse chains restore original",source===original,U.identity(source));
for(const name of ["files_below","main_composition_report_members"])
 check("entire existing "+name+" unchanged",body(original,name)===body(current,name),U.identity(body(current,name)));
const selection=input.edits[0].before.replace("def emit(root):","def inline_member_names(root):")+"    return names\n";
check("entire original inline selection preserved in original order",body(current,"inline_member_names").trimEnd()===selection.trimEnd(),U.identity(selection));
const loopStart="    rows, total = [], 0\n";
const oldEmit=body(original,"emit"),newEmit=body(current,"emit");
check("entire original compression, chunk framing and budget loop byte-identical",oldEmit.slice(oldEmit.indexOf(loopStart))===newEmit.slice(newEmit.indexOf(loopStart)),U.identity(oldEmit.slice(oldEmit.indexOf(loopStart))));
for(const fragment of [
 "need(len(raw) <= 1048576", "total += len(encoded)", "need(total <= 4194304",
 "chunk = encoded[index * 16384:(index + 1) * 16384]",
 'complete_zlib_EOF_and_byte_roundtrip=True', 'qualification="HOLD"'
])check("original emit predicate: "+fragment,newEmit.includes(fragment),fragment);
const prefix=body(current,"inline_report_parts_prefix"),verify=body(current,"verify_inline_report_parts"),prepare=body(current,"prepare_inline_report_parts"),expand=body(current,"expanded_inline_member_names"),main=body(current,"main");
check("only JSON names are admitted for splitting",prefix.includes('need(name.endswith(".json")')&&prefix.includes('return "inline-proof-parts/" + name + ".parts"'),U.identity(prefix));
for(const fragment of [
 'whole.decode("utf-8")','decode(whole)',
 'index["schema"] == "heptatorch.complete-native-inline-report-parts.v1"',
 'index["original_member"] == name','index["whole"] == identity(whole)',
 'index["whole_physical_file"] == whole_fact','index["encoding"] == "utf-8"',
 'index["maximum_part_bytes"] == 900000','index["original_single_payload_limit"] == 1048576',
 'index["join"] == "concatenate complete part bytes in ordinal order without separators"',
 'type(index["parts_count"]) is int','index["parts_count"] == len(index["parts"]) > 0',
 'type(row["ordinal"]) is int and row["ordinal"] == ordinal',
 'type(row["offset"]) is int and row["offset"] == offset','row["path"] == part_name',
 'type(row["bytes"]) is int and 0 < row["bytes"] <= 900000',
 'dict(bytes=row["bytes"], sha256=row["sha256"])','raw.decode("utf-8")',
 'offset == len(whole) and b"".join(pieces) == whole',
 'read(common.relative(root, name)) == (whole, whole_fact)'
])check("complete readback verification: "+fragment,verify.includes(fragment),fragment);
for(const fragment of [
 "names = inline_member_names(root)", "len(names) == len(set(names))",
 "if not path.exists():\n            continue",
 "if len(whole) <= 1048576:\n            continue",
 "prefix = inline_report_parts_prefix(name)",
 'whole.decode("utf-8")', "decode(whole)",
 "if index_path.exists():\n            verify_inline_report_parts(root, name, whole, whole_fact)\n            continue",
 "directory.mkdir(parents=True, exist_ok=False)",
 "end = min(offset + 900000, len(whole))",
 "while end < len(whole) and (whole[end] & 192) == 128:\n                end -= 1",
 'need(end > offset, "positive complete UTF8 JSON report part")',
 'part_name = prefix + "/part-" + str(len(rows)).zfill(3) + ".txt"',
 "common.write_new(common.relative(root, part_name), raw)",
 "rows.append(dict(ordinal=len(rows), offset=offset, path=part_name, **identity(raw)))",
 "save(index_path, index)",
 "verify_inline_report_parts(root, name, whole, whole_fact)"
])check("bounded preparation predicate: "+fragment,prepare.includes(fragment),fragment);
check("new helpers never overwrite original full report",!prepare.includes("write_new(path")&&!prepare.includes("save(path")&&!prepare.includes("write_bytes")&&!prepare.includes("unlink"),U.identity(prepare));
for(const fragment of [
 "if len(whole) <= 1048576:\n            names.append(name)",
 "names.extend(verify_inline_report_parts(root, name, whole, whole_fact))",
 "len(names) == len(set(names))"
])check("complete inline expansion: "+fragment,expand.includes(fragment),fragment);
const prepAt=main.indexOf("prepare_inline_report_parts(root)"),inventoryAt=main.indexOf("names = files_below(root)"),tarAt=main.indexOf('with tarfile.open(bundle, "x:gz"'),saveAt=main.indexOf('save(output / "complete-archive.json", result)'),raiseAt=main.indexOf("raise inline_preparation_error"),emitAt=main.indexOf("    emit(root)");
check("sidecars prepared before complete inventory and TAR",prepAt>=0&&prepAt<inventoryAt&&inventoryAt<tarAt,{prepAt,inventoryAt,tarAt});
check("preparation failures saved as original exception",main.includes("except BaseException as error:\n        inline_preparation_error = error"),null);
check("original archive saved before rethrow; inline export remains after it",tarAt<saveAt&&saveAt<raiseAt&&raiseAt<emitAt,{tarAt,saveAt,raiseAt,emitAt});
for(const fragment of [
 'member.mode = fact["mode"]','roster.append(dict(path=name, identity=identity(raw), mode=fact["mode"], physical=fact["stat"]))',
 'need(files_below(root) == names','member.isfile() and member.mode == row["mode"]',
 'raw == original and identity(raw) == row["identity"]','fact["stat"] == row["physical"]',
 'earlier_failure_conclusions_changed=False','application_executed=False, Torch_executed=False, runtime_qualified=False, qualification="HOLD"'
])check("whole original attempted archive preserved: "+fragment,main.includes(fragment),fragment);
const oldPacket=JSON.parse(input.original_controller_raw),newPacket=JSON.parse(input.updated_controller_raw);
same("updated seven controller names",Object.keys(newPacket.complete_current_files),Object.keys(oldPacket.complete_current_files));
for(const [name,raw] of Object.entries(oldPacket.complete_current_files)){
 if(name==="archive.py")check("updated archive exact controller source",newPacket.complete_current_files[name]===current,U.identity(current));
 else check("other complete controller unchanged: "+name,newPacket.complete_current_files[name]===raw,U.identity(raw));
}
same("updated source/controller interface checks",input.updated_interface_report.checks,205);
check("updated source/controller complete interface review passed",input.updated_interface_report.status==="PASS_COMPLETE_SOURCE_INTERFACES_ONLY_FINAL_PARTITION_PENDING"&&input.updated_interface_report.complete_checks.every(x=>x.pass===true),U.identity(JSON.stringify(input.updated_interface_report,null,2)+"\n"));
const expectedReal={bytes:1756858,sha256:"5857d337ec4bed10e91288d4bf7da5992998468e19b7cd595fdaf3398ece2458"};
same("actual existing complete source capsule identity",U.identity(realSourceJSON),expectedReal);
JSON.parse(realSourceJSON);
check("actual existing source JSON exceeds old member limit",expectedReal.bytes>1048576,{bytes:expectedReal.bytes,limit:1048576});
const bytes=U.utf8(realSourceJSON),parts=[];let offset=0;
while(offset<bytes.length){let end=Math.min(offset+900000,bytes.length);while(end<bytes.length&&(bytes[end]&192)===128)end--;check("positive bounded complete real-source part",end>offset&&end-offset<=900000,{offset,end});const raw=bytes.slice(offset,end);parts.push({ordinal:parts.length,offset,...U.identity(raw),raw});offset=end;}
const independent=[];let text="",size=0;
for(const char of realSourceJSON){const n=U.utf8(char).length;if(size+n>900000){independent.push(text);text="";size=0;}text+=char;size+=n;}if(text)independent.push(text);
same("independent Unicode-codepoint segmentation count",independent.length,parts.length);
for(const [i,p] of parts.entries())same("real source complete part agrees with independent segmentation "+i,U.identity(independent[i]),{bytes:p.bytes,sha256:p.sha256});
const joined=new Uint8Array(bytes.length);for(const p of parts)joined.set(p.raw,p.offset);
check("every actual source byte restored exactly",joined.length===bytes.length&&joined.every((x,i)=>x===bytes[i]),U.identity(joined));
same("complete actual source whole SHA retained",U.identity(joined),expectedReal);
check("selected actual small contract remains below original limit",U.identity(input.real_small_json).bytes<=1048576,U.identity(input.real_small_json));
JSON.parse(input.real_small_json);
const partRows=parts.map(({raw,...p})=>p);
return {schema:"heptatorch.main3722.complete-inline-report-parts.source-review.v1",status:"PASS_EXACT_SOURCE_DERIVATION_AND_EXISTING_JSON_BYTE_ROUNDTRIP",checks:checks.length,complete_checks:checks,complete_edits:stages,original:U.identity(original),current:U.identity(current),controllers:{original:U.identity(input.original_controller_raw),current:U.identity(input.updated_controller_raw)},updated_interface_report:U.identity(JSON.stringify(input.updated_interface_report,null,2)+"\n"),real_source_byte_roundtrip:{source_blob:"f21259ded83b8f745ef1da4041a5556b790f830b",source_identity:expectedReal,kind:"existing complete frozen source JSON, not native evidence",parts:partRows,whole:U.identity(joined),non_ascii_source_characters:(realSourceJSON.match(/[^\x00-\x7f]/g)||[]).length,all_bytes_restored:true},UTF8_argument:"Preparation first validates complete UTF-8. A cut below EOF retreats while the following byte is a continuation, at most three bytes for valid UTF-8. Thus each positive part ends before a complete next code point. This is source reasoning; the existing roundtrip input is ASCII.",unchanged_limits:{single_raw_payload_bytes:1048576,total_encoded_characters:4194304,chunk_characters:16384},new_report_part_bytes:900000,whole_reports_remain_in_TAR:true,over_total_encoded_budget_still_rejects:true,actual_runtime_report_sizes:null,actual_archive_received:false,Python_executed:false,filesystem_roundtrip_executed:false,compression_executed:false,HIA_VM_executed:false,compiler_executed:false,native_executed:false,Torch_executed:false,qualification:"HOLD"};
}