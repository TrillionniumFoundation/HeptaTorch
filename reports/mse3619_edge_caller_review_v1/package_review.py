from pathlib import Path
import hashlib,json,gzip,zlib,importlib.util
ROOT=Path('/tmp/heptatorch-mse3619-edge-caller-review-v1')
OUT=ROOT/'publication-v1'
OUT.mkdir(exist_ok=False)
PKG=Path('/tmp/heptatorch-mse-gradient-hooks-v1/package')
SOURCE=Path('/tmp/heptatorch-mse-gradient-hooks-v1/actual-source-v1/aggregate.hepta')
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write_json(name,value): (OUT/name).write_text(json.dumps(value,sort_keys=True,indent=2)+'\n')
raw=SOURCE.read_bytes()
assert pin(raw)==dict(bytes=11677305,sha256='e2941f12d913f46fab22b872a1e0ff2c26e9d29a7cbe48828bfe820869f38195')
spec=importlib.util.spec_from_file_location('mse_edge_package_functions',PKG/'basis-call-checker.py')
C=importlib.util.module_from_spec(spec);spec.loader.exec_module(C)
functions=C.functions(raw.decode())
selected={}
for name in ['complete-support-functions.json','complete-extra-functions.json']:
    obj=json.loads((ROOT/name).read_bytes());assert obj['source']==pin(raw)
    for fn,record in obj['functions'].items():
        assert record['body']==functions[fn] and pin(record['body'].encode())=={k:record[k] for k in ['bytes','sha256']}
        if fn in selected: assert selected[fn]==record
        selected[fn]=record
for fn in ['mse3608_backward','mse3608_selected','mse3608_shape_count','mse3608_gradient_word','mse3602_tensor','partial_apply_node','record_body','saved_create','saved_release','release_backward_saved_body']:
    body=functions[fn]
    selected[fn]=dict(pin(body.encode()),body=body)
support=dict(schema='heptatorch.mse-edge-caller.complete-support.v1',source=pin(raw),functions=selected,scope='Complete bodies at the stated source. Focused caller, contribution, layout and Saved review; this is not an export of every transitive callee.')
support_raw=(json.dumps(support,sort_keys=True,indent=2)+'\n').encode()
compressed=gzip.compress(support_raw,compresslevel=9,mtime=0)
dec=zlib.decompressobj(31);restored=dec.decompress(compressed)+dec.flush()
assert restored==support_raw and dec.eof and not dec.unused_data and not dec.unconsumed_tail
assert json.loads(restored)==support
(OUT/'complete-support-functions.json.gz').write_bytes(compressed)
write_json('storage-map.json',dict(schema='heptatorch.lossless-json-gzip.v1',compressed=pin(compressed),uncompressed=pin(support_raw),members=1,body_count=len(selected),gzip_crc_and_eof=True,no_trailing_bytes=True,full_bytes_equal=True))
for name in ['basis-mse3608_backward.hepta','mse3608_backward.hepta','whole-inverse.json']:
    (OUT/name).write_bytes((ROOT/name).read_bytes())
(OUT/'actual-source-review.py').write_bytes(Path('/tmp/heptatorch-mse3619-edge-caller-review.py').read_bytes())
inputs=[]
for name in ['basis-call-checker.py','basis-source-checker.py','basis-dense-builder.py']:
    b=(PKG/name).read_bytes();(OUT/name).write_bytes(b)
    inputs.append(dict(path=name,**pin(b),immutable_ref='597a9dcebc728676e550038e8c9af1f9d0dcd0e1',repository_path='tools/current_runtime/mse_gradient_contribution_v1/'+name))
write_json('source-inputs.json',dict(source=pin(raw),physical_source=str(SOURCE),frozen_inputs=inputs))
report=dict(
 schema='heptatorch.mse3619.edge-caller-review.v1',
 scope=dict(source_only=True,native=False,Torch=False,compiler=False,linker=False,reference_changed=False,root_source_edited=False),
 source=pin(raw),
 derivation=json.loads((ROOT/'whole-inverse.json').read_bytes()),
 support=dict(functions=len(selected),compressed_file='complete-support-functions.json.gz',uncompressed=pin(support_raw)),
 conclusion='The two generic parent-search calls must become explicit first-edge and second-edge calls. The focused source review found no further definite blocker in the two contribution hooks for the supported rank<=4 F32 domain.',
 exact_abi=dict(incoming_gadd_first='(state:mutbuf,parent:u64,logical_index:u64,gradient_word:u64)->u64; edge=0',incoming_gadd_second='(state:mutbuf,parent:u64,logical_index:u64,gradient_word:u64)->u64; edge=1',incoming_gadd='(state:mutbuf,edge:u64,parent:u64,logical_index:u64,gradient_word:u64)->u64'),
 domains=[
  dict(name='same_parent',finding='gradient_parent_count returns two slots for the new MSE tags. gradient_prepare allocates one scratch entry for each edge. gadd searches by parent identity and returns at the first match, so x==y directs both original calls to slot0. Explicit edge calls preserve both contributions.',evidence=['gadd:b1,b2,b4','gradient_parent_count:b4','gradient_prepare:b7,b8,b10','incoming_gadd_first:b0','incoming_gadd_second:b0'],boundary='Keep both real parent edges, node retains and Saved slots. The existing merge may legitimately bump Version after combining two real contributions; no shared-parent numeric or Version qualification is claimed.'),
  dict(name='single_requires',finding='gradient_parent_at returns zero for a disabled graph edge. gradient_prepare preserves that zero entry. incoming_gadd checks this zero before comparing parent identity or accessing scratch and returns zero without setting an error. mse3608_backward returns the final global error predicate, not the raw disabled-edge return.',evidence=['gradient_parent_at:b0,b1','graph_edge_enabled:b4','gradient_prepare:b8','incoming_gadd:b4,b5,b6','mse3608_backward:done'],boundary='x==y is one descriptor and cannot independently have contradictory requires flags. Distinct parents with only either side enabled remain supported by the source path.'),
  dict(name='broadcast',finding='mse3608_bindex returns the parent logical index under the full broadcast shape. New gradient_direct is enabled only when parent numel equals broadcast numel and the original non-overlap predicate succeeds. Expanding broadcasts retain original zero-initialized accumulation, including multiple output elements mapped to one parent element.',evidence=['bshape','mse3608_bindex','gradient_direct:broadcast,count,overlap','incoming_gadd:b13,b15'],boundary='No arithmetic reorder, NaN selection, zero sign or reduction result is proved by this source review. Empty broadcast loops remain empty; the original arithmetic and error paths are retained.'),
  dict(name='transposed_and_holes',finding='New incoming_describe always executes the entire old descriptor hook first. It marks MSE contributions owned kind2. For dense layouts it preserves non-singleton parent strides and only normalizes a zero singleton stride to1 to satisfy the unchanged contract. For non-dense inputs it preserves the old contiguous contribution layout. The old construction path physically scatters logical scratch words through incoming_address for a preserved noncontiguous layout.',evidence=['incoming_describe:start,owned,dense,axis','incoming_obeys_contract:b1,b6,b7','incoming_construct','dview_previous_incoming_construct','toggle_previous_incoming_construct:b17,b18,b22,b23','incoming_address'],boundary='The existing layout and Storage bounds checks remain authoritative. This is not a claim that all arbitrary strides, overlap, or rank>4 inputs are admitted.'),
  dict(name='owned_adoption_and_saved',finding='The caller patch changes only two callee names. The two real parent edges, original Saved checking/release and owned contribution construction remain unchanged. incoming_adopt_gradient retains Storage and Version, releases the old gradient allocation, installs the real incoming storage/view and copies the existing incoming strides. It does not reset the Version counter.',evidence=['record_body','saved_create','saved_release','release_backward_saved_body','gradient_finish','tanhshrink_previous_incoming_merge_edge','gradient_accumulate','incoming_adopt_gradient'],boundary='The complete captured bodies support this focused review. Every transitive GC callee was not independently expanded, and runtime release/rollback/lifetime remains for the unchanged actual192 gate.')
 ],
 implementation_changes=['mse3608_backward:m39 gadd -> incoming_gadd_first','mse3608_backward:m40 gadd -> incoming_gadd_second'],
 unchanged=['all arithmetic, index expressions, branches and variables in mse3608_backward','the complete other3618 function bodies','the original gradient preparation, accumulation, Saved and release functions','all reference values, comparators, resources and runtime gates'],
 pending=['Integrated complete source gate and paired cold build under Root composer','Actual original192 numerical/public metadata regression on the new image','Runtime same-parent qualification if separately claimed']
)
write_json('report.json',report)
readme="""# MSE two-edge caller review

This package provides the minimal caller repair for the dedicated MSE node after the two contribution hooks in commit597a9dcebc728676e550038e8c9af1f9d0dcd0e1.

Only the two call names in mse3608_backward change: m39 calls incoming_gadd_first and m40 calls incoming_gadd_second. Their argument ABI is identical to gadd. The complete old3049-byte function is retained, the new3080-byte function is supplied, and whole-inverse.json records both exact full-line edits and both source identities.

The original gadd searches by parent identity. With x==y, both calls hit edge0 and edge1 remains unwritten. The explicit functions use edge0 and edge1, while preserving the two real graph edges and their original lifecycle. Disabled edges still return without error. Broadcast reduction still uses the original accumulation path. Dense transposed contribution construction physically scatters the scratch values using the original incoming_address function; the patch does not fabricate gradient metadata.

Primary source validation completed with exit0. It checked the exact parent, full body and parent inverse, strict whole-source parser, complete call ABI/DAG, the changed function's source/SSA rules and all3618 unchanged function bodies. The complete invoked source-review script, three original checker inputs, original stdout and terminal receipt accompany this package.

The support gzip has one complete JSON member with every captured function body, per-body pins, whole raw SHA, CRC/EOF and full byte equality. Scope is source-only: no compiler, linker, native process, Torch or reference was run. Original192 and complete lifetime/rollback qualification remain pending the Root integrated candidate.

The source identities and actual local artifact paths are recorded in source-inputs.json. actual-source-review.py records the executed fixed-path invocation; whole-inverse.json is the portable complete transformation contract.
"""
(OUT/'README.md').write_text(readme)
print(json.dumps(dict(files={x.name:pin(x.read_bytes()) for x in sorted(OUT.iterdir())},body_count=len(selected),report=pin((OUT/'report.json').read_bytes())),sort_keys=True))
