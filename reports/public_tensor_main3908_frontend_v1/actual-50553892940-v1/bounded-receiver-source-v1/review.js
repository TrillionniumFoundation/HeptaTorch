function reviewTensor3908BoundedReceiverSource(input,U){
const checks=[];function need(v,n){if(!v)throw Error("Tensor3908 bounded source review: "+n);checks.push(n);}
function eq(a,b){return JSON.stringify(a)===JSON.stringify(b);}
function func(raw,name){const m=[...raw.matchAll(/^def (\w+)\(/gm)],i=m.findIndex(x=>x[1]===name);need(i>=0,"complete definition "+name);return raw.slice(m[i].index,i+1<m.length?m[i+1].index:raw.length);}
const r=input.result,F=r.complete_files,c=r.complete_contract,driver=F["receive.py"],disk=F["disk_zip.py"],control=F["check.py"],old=input.construction_input.sources["original_zip.py"],D=F["original_download.py"],R=F["original_controller.py"];
need(r.status==="PASS_COMPLETE_FIXED_SOURCE_AND_TERMINAL_BINDINGS_ONLY"&&Object.keys(F).length===16,"complete16 production bodies and SOURCE-only status");
for(const [name,pin]of Object.entries(r.complete_source_lock.files))need(eq(U.identity(F[name]),pin),"whole source lock "+name);
const directory=input.directory_derivation;
need(func(old,"extra_fields")===func(disk,"extra_fields")&&func(old,"zip64_fields")===func(disk,"zip64_fields"),"both complete original extra and ZIP64 bodies unchanged");
need(func(old,"zip_directory")===directory.complete_original&&func(disk,"zip_directory")===directory.complete_current,"complete before and after original directory bodies");
let inv=directory.complete_current.split("unpack_from(").join("struct.unpack_from(");
need(inv===directory.complete_after_type,"only five bounded fixed-width reads changed");
for(let i=directory.edits.length-1;i>=0;i--){const e=directory.edits[i];need(inv.slice(e.offset,e.offset+e.after.length)===e.after,"directory precise reverse "+i);inv=inv.slice(0,e.offset)+e.before+inv.slice(e.offset+e.after.length);}
need(inv===directory.complete_original,"every original directory predicate fully recovered");
const delta=input.driver_derivation;need(driver===delta.complete_after&&delta.complete_edits.length===6,"exact bounded driver");
need(func(driver,"need")==='def need(value, why):\n    if not value:\n        raise ValueError("Tensor3908 original receiver: " + why)\n\n',"complete corrected diagnostic literal and helper");
let back=driver;for(let i=delta.complete_edits.length-1;i>=0;i--){const e=delta.complete_edits[i];need(back.slice(e.offset,e.offset+e.after.length)===e.after,"driver precise reverse "+i);back=back.slice(0,e.offset)+e.before+back.slice(e.offset+e.after.length);}
need(back===delta.complete_before&&back===input.parent_preparation.complete_current,"entire initial in-memory driver preserved and reversed");
let first=back;for(let i=input.parent_preparation.complete_edits.length-1;i>=0;i--){const e=input.parent_preparation.complete_edits[i];need(first.slice(e.offset,e.offset+e.after.length)===e.after,"original parent precise reverse "+i);first=first.slice(0,e.offset)+e.before+first.slice(e.offset+e.after.length);}
need(first===input.parent_preparation.complete_parent,"entire original11828 parent recovered");
for(const name of ["original_controller.py","original_download.py","original_zip.py"])need(F[name]===input.construction_input.sources[name],"entire unchanged original helper "+name);
for(const text of ["D.download(contract, token, path)","D.member_table(manifest, contract)","D.parse_tar(archive, manifest, members, visitor)","R.stable_digest(path, contract[\"zip\"], physical)","R.export_complete(D, contract, output)"])need(driver.includes(text),"real original helper API "+text);
for(const name of ["download","member_table","parse_tar","binary_chunks"])need(/^def /.test(func(D,name)),"whole unchanged actual download/TAR/codec definition "+name);
for(const name of ["stable","stable_digest","write_raw","save","export_complete"])need(/^def /.test(func(R,name)),"whole unchanged physical/export definition "+name);

for(const text of [
'os.pread(self.stream.fileno(), size - len(result), offset + len(result))',
'0 <= size <= BLOCK',
'offset + size <= len(self)',
'os.pread(self.stream.fileno(), 1, len(self)) == b""',
'start == max(0, len(self) - 65557)',
'return struct.unpack(format, raw.read_at(offset, struct.calcsize(format)))',
'decoder.decompress(pending, min(BLOCK, row["expanded"] - size + 1))',
'decoder.decompress(b"", min(BLOCK, row["expanded"] - size + 1))',
'need(not decoder.unused_data',
'need(len(tail) < before or bool(value)',
'need(bool(value) or decoder.eof',
'crc & 4294967295 == row["crc32"]',
'fact == known_pins[row["name"]]',
'final == raw.expected',
'sum(row["expanded"] for row in rows) <= maximum',
'with zipfile.ZipFile(raw.path, "r") as independent:',
'primary.add_note("original ZIP custody check at close also failed: "'
])need(disk.includes(text),"specific bounded read/CRC/EOF/source-preserving clause "+text);
need(!disk.includes("mmap")&&!disk.includes("io.BytesIO(raw)")&&!disk.includes("decoder.flush(")&&!disk.includes("stream.read()"),"actual ZIP path has no whole mapping, whole-buffer read or unbounded flush");
need(!driver.includes('R.stable(path, contract["zip"]')&&driver.includes('with Z.FileBytes(path, contract["zip"], contract["limits"]["whole_ZIP_bytes"]) as raw:'),"actual artifact never enters original whole-buffer reader");
need(driver.includes('resource.setrlimit(resource.RLIMIT_AS, (address_limit, address_limit))')&&control.includes("resource.setrlimit(resource.RLIMIT_AS, (limit, limit))"),"actual receive/export and new synthetic controls enforce explicit address bound");
need(eq(c.memory_limits,{process_address_space_bytes:536870912,maximum_compressed_block_bytes:1048576,maximum_expanded_block_bytes:1048576,original_ZIP_memory_mapped:false,original_ZIP_whole_buffer:false}),"explicit independent512MiB process /1MiB input/output profile");
const parent=JSON.parse(input.construction_input.parent_contract);for(const key of Object.keys(parent.limits))if(key!=="whole_ZIP_bytes")need(c.limits[key]===parent.limits[key],"entire original archive/export limit "+key);
need(c.artifact_id===17337097402&&c.zip.bytes===1634123692&&c.zip.sha256==="46eba6e4270199d3201589461d6bbf712f57a5057157bddd3a23e01f9a3c1c59"&&c.members===44386&&c.original_regular_payload_bytes===4159221547,"exact actual whole object and complete original population");
need(eq(c.ZIP_members,["native-evidence.tar","manifest.json","SHA256SUMS"]),"all three exact complete original ZIP members");
need(c.original.complete_steps.length===55&&c.original.failure_steps.length===0&&eq(c.original.complete_original_artifact_ids,[17337316089,17337097402]),"all complete actual steps and both independent original artifacts");
need(c.required_members.length===16&&new Set(c.required_members).size===16,"all16 explicit original report and process prerequisites");
need(c.selected_prefixes.length===2&&c.selected_exact_paths.length===2,"both whole original subtrees and both explicit independent reports");
need(driver.includes('row["kind"] == "file" and')&&driver.includes("any(name.startswith(prefix) for prefix in prefixes) or name in exact"),"every regular original byte under both complete scopes including dynamic journal names");
need(driver.includes('while "hardlink_to" in members[terminal]:')&&driver.includes('D.MultipleFiles(terminals[row["path"]])'),"original validated hardlink terminals retain all selected paths");
need(c.actual_selected_population===null&&c.actual_selected_bytes===null&&c.actual_encoded_bytes===null&&c.public_tensor_qualified===false,"no hypothetical selected census or qualification");
for(const text of ['("ordinary-deflate",','("streaming-descriptors",','("streaming-ZIP64-descriptors",','("high-expansion-bounded-output",','("stored-block-boundary",','actual == original','actual.pop("bounded_disk_readback")','len(report["positives"]) == 5 and len(report["rejections"]) == 7','error.add_note("complete source control failure write also failed: '])need(control.includes(text),"explicit finite new disk-interface control "+text);
need(!control.includes("receiver_controls()")&&!control.includes("download(")&&!control.includes("run_owned("),"no repeated generic archive controls, original archive or native execution in new controls");
const workflow=JSON.parse(F[r.workflow_path]),steps=workflow.jobs.receive.steps;
need(steps.length===5&&workflow.permissions.contents==="read"&&workflow.permissions.actions==="read","complete original five-step readonly workflow");
need(steps[1].run.includes("/check.py --source-lock-sha256 "+r.source_lock_identity.sha256)&&steps[1].run.includes("hia-public-tensor3908-zip-controls"),"new finite CPython controls scheduled after complete source check");
for(const index of [2,3])need(steps[index].run.includes(r.source_lock_identity.sha256)&&steps[index].run.includes("hia-public-tensor3908-original-receipt")&&steps[index].run.includes("hia-public-tensor3908-original-cache"),"exact original receive/export CLI "+index);
need(steps[3].if===("$"+"{{ always() }}")&&steps[4].if===("$"+"{{ always() }}")&&steps[4].with.path.split("\n").length===2&&!steps[4].with.path.includes("original-cache"),"complete source-controls and receipt failures always retained, original ZIP cache excluded");
need(Object.keys(workflow.jobs.receive).every(k=>k!=="env")&&steps.filter(s=>s.env?.GH_TOKEN).length===1,"no job-level runner context or unnecessary credential scope");
return{schema:"heptatorch.public-tensor3908.bounded-receiver-finite-source-review.v1",status:"PASS_FINITE_SOURCE_INTERFACE_REVIEW_ONLY",checks,check_count:checks.length,complete_driver:U.identity(driver),complete_disk_reader:U.identity(disk),complete_planned_controls:U.identity(control),complete_workflow:U.identity(F[r.workflow_path]),planned_CPython_positive_controls:5,planned_CPython_rejections:7,Python_executed:false,actual_archive_received:false,native_reexecuted:false,public_tensor_qualified:false};
}
