function(source,ledgerRaw,manifestRaw,reportRaw,U,H){
const need=(v,m)=>{if(!v)throw Error(m);},eq=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
need(H(U.bytes(source)).sha256==="cd1c05f271b27df8c945446dc292da2edc06c1f07ab5ace45bb260e409980d8f","whole prepared Python controller");
need(H(U.bytes(ledgerRaw)).sha256==="6a4f8796914822485b42e688969f9ccc0a1696d7c648bb1ca50366a5fc4ad7af","whole original transport ledger");
need(H(U.bytes(manifestRaw)).sha256==="341d28ba0a6b91af2ff18d164704c2140230866cedc96717bebc08bb108c0d32","whole original manifest");
need(H(U.bytes(reportRaw)).sha256==="504fc0be8cb8327c2d77695fa537dc362bea0cfb360dc198542a83cfb2700ebe","whole prior actual prefix report");
const L=JSON.parse(ledgerRaw),M=JSON.parse(manifestRaw),R=JSON.parse(reportRaw),constants={};
for(const k of ["LEDGER","MANIFEST","PREFIX","DECODED","CAPSULE","PARTIAL"])constants[k]=JSON.parse(source.match(new RegExp("^"+k+"=(.+)$","m"))[1]);
need(eq(constants.PREFIX,R.compressed_prefix)&&eq(constants.DECODED,R.decompressed_prefix)&&eq(constants.CAPSULE,L.expected_complete_capsule)&&eq(constants.PARTIAL,R.tar.stop),"all original fixed prefix/tail constants");
need(eq(constants.MANIFEST,H(U.bytes(manifestRaw)))&&L.fully_Git_read_back_parts.length===108&&L.expected_parts.length===170,"whole manifest and populations");
let end=0;for(let i=0;i<108;i++){const e=L.expected_parts[i],p=L.fully_Git_read_back_parts[i],a=R.complete_parts[i];need(e.index===i&&e.offset===end&&p.bytes===e.bytes&&p.sha256===e.sha256&&a.raw.git_blob_sha===p.sha&&a.raw.sha256===p.sha256&&a.raw.bytes===p.bytes&&a.chunk.bytes===98304&&a.offset===end&&a.next_offset===end+98304,"all complete part identities and offsets");end+=98304;}
need(end===10616832&&end<16695296&&92702720<1073741824,"complete prefix and output/resource caps");
const targets=JSON.parse(source.match(/^TARGETS=(\{[\s\S]*?\})\nWATCH=/m)[1]),checked=[];
for(const [name,w]of Object.entries(targets)){const r=R.recovered_objects.find(x=>x.sha256===w.sha256);need(r&&Object.entries(w).every(([k,v])=>r[k]===v)&&w.body_offset+w.bytes<=w.padded_end&&w.padded_end<=R.tar.complete_record_prefix_bytes&&w.padded_end%512===0,"whole consumer body before partial member");checked.push({name,...w});}
const logical=M.logical_files.filter(x=>R.recovered_objects.some(y=>x.sha256===y.sha256));
need(R.recovered_objects.length===113&&logical.length===168&&R.recovered_objects.reduce((n,x)=>n+x.bytes,0)===59671587&&logical.reduce((n,x)=>n+x.bytes,0)===86551602,"all recovered source population formulas");
return{schema:"heptatorch.standard-python-restorer.fixed-whole-input-formula-check.v1",status:"PASS_ALL_FIXED_INPUT_SOURCE_AND_OFFSET_FORMULAS",complete_original_parts:108,complete_recovered_objects:113,original_paths:168,targets:checked,partial_member:constants.PARTIAL,Python_AST_compiled:false,Python_zlib_executed:false,materialization_performed:false,native_executed:false,gzip_CRC_ISIZE_EOF_qualified:false};
}
