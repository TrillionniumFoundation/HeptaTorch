import ast,base64,hashlib,json,pathlib,re
R=pathlib.Path('/tmp/heptatorch-class-index-ce-v3');OLD=R/'native-v3';OUT=R/'native-v4';OUT.mkdir(exist_ok=True);assert not any(OUT.iterdir())
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def js(v):return json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n'
files={p.name:p.read_text() for p in OLD.iterdir()}
raw=(R/'actual-source-v3/aggregate.hepta').read_bytes();assert pin(raw)==dict(bytes=11225915,sha256='1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c')
bodies={m[1].decode():m[0].decode() for m in re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S)};assert len(bodies)==3432
names=set(['dptr','descriptor_page','node_retain','node_release','record_body','graph_collect_since','graph_collect','graph_node_release','graph_release_edge','gradient_gc_enqueue','dtype_original_gradient_gc_enqueue','retained_gc_enqueue_original','drop_tensor','public_node','rankn_previous_public_node','valid','rankn_previous_valid','native_softmin_protocol_public_count','rankn_previous_retained_row_release_original','retained_temporary_root','retained_row','so_slot_new','so_slot_drop','so_slot_lookup','so_slot_at','so_handle','so_tensor_live','so_saved_live','so_storage_live','so_version_live','saved_create','saved_release','graph_saved_check','so_saved_check','tversion','gradient_unbind','binary_saved_bind','binary_saved_retain_one','binary_saved_release','private_tensor','rankn_previous_private_tensor','private_tensor_retain','private_tensor_release','ranknmmad3128_gc_selected','ranknmmad3128_selected','ranknmmad3128_held_plain_input'])
names.update(n for n in bodies if 'tensor_row_release' in n)
assert names<=set(bodies), sorted(names-set(bodies))
graph={n:bodies[n] for n in sorted(names)};graphraw=js(graph);files['graph-retention-bodies-v4.json']=graphraw
contract=files['protocol_contract.py'];files['basis-protocol-contract-v3.py']=contract
edits=[]
def edit(before,after):
    global contract
    assert contract.count(before)==1,(before[:100],contract.count(before));contract=contract.replace(before,after);edits.append(dict(before=before,after=after,count=1))
edit('import hashlib,json,re,struct','import hashlib,importlib.util,json,re,struct')
edit('def verify(raw):', '''GRAPH_PIN='''+repr(pin(graphraw))+'''
def graph_bodies():
    raw=(HERE/"graph-retention-bodies-v4.json").read_bytes()
    need(pin(raw)==GRAPH_PIN,"complete current ownership and graph retention bodies")
    result=json.loads(raw);need(len(result)=='''+str(len(graph))+''',"all complete ownership source bodies")
    return result
def verify(raw):''')
edit('    for name,body in expected.items():need(actual[name]==body.encode(),"whole protocol source: "+name)', '''    for name,body in expected.items():need(actual[name]==body.encode(),"whole protocol source: "+name)
    for name,body in graph_bodies().items():need(actual[name]==body.encode(),"whole graph ownership source: "+name)''')
edit('        complete_bodies={n:pin(actual[n]) for n in expected},', '''        complete_bodies={n:pin(actual[n]) for n in expected},
        complete_graph_ownership_bodies={n:pin(actual[n]) for n in graph_bodies()},''')
before='''    m=memory.Memory(raw)
    def descriptor(index):'''
after='''    m=memory.Memory(raw)
    graph_bodies()
    spec=importlib.util.spec_from_file_location("ce_graph_full_original_lifetime",HERE/"lifetime.py")
    lifetime=importlib.util.module_from_spec(spec);spec.loader.exec_module(lifetime)
    complete=lifetime.capture(memory,raw)
    all_nodes=complete["complete_descriptor_words"]
    def descriptor(index):'''
edit(before,after)
edit('''        need(w[24]>0 and m.row(1,w[24])[6]==index and w[30]==1 and w[38]>0,"actual live typed private Tensor ownership")
        need(w[41]==0,"prediction occurs before graph Saved release")
        return w''','''        need(list(w)==all_nodes[str(index)] and w[38]==1 and w[40]>0,"actual complete live graph descriptor and incarnation")
        need(w[41]==0,"prediction occurs before graph Saved release")
        return w
    def graph_owned(index,w,position,predecessor):
        if position==0:
            need(w[24]==public_output and w[25]==1 and w[30]==1 and m.row(1,w[24])[6]==index,"entire original live public root ownership")
            return dict(kind="LIVE_PUBLIC_ROOT",public_row=list(m.row(1,w[24])))
        need(fixture["target"]["dtype"]==0 and position in (1,2,3,4),"only the exact predeclared probability constructor graph has private intermediates")
        need(w[0]<=4 and w[4]==1 and w[25]==0 and w[30]==0 and w[26]==1 and w[39]==w[11]==w[50]==w[54]==0,"original low-rank graph-live208 path after complete Tensor-row release")
        need(predecessor["words"][6]==index and predecessor["words"][9]==1,"exact enabled preceding constructor edge retains this graph node")
        incoming=[]
        for source_index,source_words in all_nodes.items():
            if source_words[38] and source_words[4] and source_words[5]:
                need(source_words[5] in (3,6,8,18,21),"entire original declared probability graph population")
                for side,parent in enumerate(source_words[6:8]):
                    if parent==index:incoming.append(dict(index=int(source_index),side=side))
        need(incoming==[dict(index=predecessor["index"],side=0)],"whole allocated descriptor population has exactly its one record_body/node_retain incoming edge")
        token=w[24];slot=token&0xffffff;generation=token>>32
        need(generation>0 and (token>>24)&255==1 and 0<slot<=m.slots,"historical typed Tensor token extent")
        current=complete["all_eight_table_rows"]["1"][slot-1]
        need(current[0]>generation or (current[0]==generation and current[1]==0),"so_slot_drop/new makes the old public token unresolvable even when its slot was reused")
        return dict(kind="LIVE_GRAPH_AFTER_TENSOR_ROW_RELEASE",historical_token=token,current_slot_row=current,incoming_edges=incoming)
    def saved_rows(w):
        rows=[]
        for position,token in enumerate(w[35:38]):
            if not token:continue
            saved=list(m.row(5,token));storage=list(m.row(2,saved[2]));version=list(m.row(3,saved[3]))
            need(saved[4]==version[2] and saved[5]+saved[6]==storage[3],"complete original pre-backward Saved version and full storage extent")
            if saved[7]:m.row(6,saved[7])
            rows.append(dict(position=position,token=token,row=saved,storage_row=storage,version_row=version))
        return rows''')
edit('''        nodes.append(dict(index=index,operation=kind,words=list(w)))''','''        ownership=graph_owned(index,w,position,nodes[-1] if nodes else None)
        nodes.append(dict(index=index,operation=kind,words=list(w),ownership=ownership,saved_rows=saved_rows(w)))''')
edit('''        graph=nodes,first_saved_position=first,expected_ordinary_status=10,''','''        graph=nodes,complete_pre_backward_lifetime=complete,graph_ownership_bodies=GRAPH_PIN,
        first_saved_position=first,expected_ordinary_status=10,''')
files['protocol_contract.py']=contract
files['protocol-contract-inverse-v4.json']=js(dict(schema='heptatorch.class-index-ce.complete-graph-retention-inverse.v1',original=pin(files['basis-protocol-contract-v3.py']),derived=pin(contract),edits=edits,whole_original_inverse=True,original_protocol_expectations_unchanged=True))
fixture=dict(schema='heptatorch.class-index-ce.complete-pre-backward-owner-fixture.v1',source=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()),native=dict(bytes=12636160,sha256='cdf5d5547ff72d0a8d0d7723557c775d5f3bd300433bb3987d921d5c0144520c'),original_case='legacy_prob_u',original_job='1a288fb050f-774e-528a',recorded_before_any_backward=True,actual_successful_after_free_result_consumed=False,public_root=4311744519,owner=dict(bytes=699024,sha256='fecfe1aa8d9a87db1b2a5aadf71d8e3a7e098f0e87cf171de52e1e5309820014'),gzip=dict(bytes=4068,sha256='35f4e48491681bb8d70de142fc77c08b4a16cc169f9d9be1a93e36ae9df6f137'),gzip_base64=(R/'probability-preowner-v3.gz.b64').read_text().strip())
files['pre-backward-owner-fixture-v4.json']=js(fixture)
files['protocol_owner_controls.py']=(R/'protocol_owner_controls-v4.py').read_text()
old=files['source_check.py'];files['basis-source-check-v3.py']=old
insert='''    inverse(files["basis-protocol-contract-v3.py"],files["protocol_contract.py"],json.loads(files["protocol-contract-inverse-v4.json"]),'''+str(len(edits))+''')
    inverse(files["basis-source-check-v3.py"],files["source_check.py"],json.loads(files["source-check-inverse-v4.json"]),4)
    import importlib.util
    spec=importlib.util.spec_from_file_location("ce_complete_graph_owner_controls",root/"protocol_owner_controls.py")
    checker=importlib.util.module_from_spec(spec);spec.loader.exec_module(checker)
    graph_controls=checker.verify(root)
'''
before='    controls=[]\n';assert old.count(before)==1
source_edits=[dict(before=before,after=insert+before,count=1)]
before='"protocol_contract.py","protocol-source-v3.json"):';after='"protocol_contract.py","protocol-source-v3.json","graph-retention-bodies-v4.json","pre-backward-owner-fixture-v4.json","protocol_owner_controls.py"):';assert old.count(before)==1
source_edits.append(dict(before=before,after=after,count=1))
before='        source_inputs={k:pin(v) for k,v in files.items()},complete_inverse_edits=[2,28,1],successor_inverse_edits=[12,3,2,1,2,2,1],corruption_controls=controls,'
after=before+'\n        graph_retention_controls=graph_controls,'
assert old.count(before)==1
source_edits.append(dict(before=before,after=after,count=1))
before='inverse(files["basis-source-check-v2.py"],files["source_check.py"],json.loads(files["source-check-inverse-v3.json"]),1)'
after=before.replace('files["source_check.py"]','files["basis-source-check-v3.py"]')
assert old.count(before)==1
source_edits.append(dict(before=before,after=after,count=1))
new=old
for e in source_edits:new=new.replace(e['before'],e['after'])
files['source_check.py']=new
files['source-check-inverse-v4.json']=js(dict(original=pin(old),derived=pin(new),edits=source_edits,whole_original_inverse=True))
index=json.loads(files['source-index.json']);index['files']={n:pin(v) for n,v in sorted(files.items()) if n!='source-index.json'};files['source-index.json']=js(index)
for n,v in files.items():
    if n.endswith('.py'):ast.parse(v)
    (OUT/n).write_text(v)
(R/'native-v4-files.json').write_text(js(files))
print(js(dict(files=len(files),graph_bodies=len(graph),graph_pin=pin(graphraw),protocol_pin=pin(contract),protocol_edits=len(edits),total_bytes=sum(len(v.encode()) for v in files.values()))))
