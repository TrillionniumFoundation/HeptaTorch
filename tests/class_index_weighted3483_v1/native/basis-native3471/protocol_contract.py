"""Predict the original partial after-free record from the complete pre-backward Owner graph."""
import hashlib,importlib.util,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=11316532,sha256="5df78f18e9d8296457ecd1a226485342dd83ccb4a39f6af26b8ec751cad25c6f")
BODY_PIN=dict(bytes=107471,sha256="5f0654e3b856248197e84119d759f5b7540e9b05d1865b10a7bc475e154f7f0b")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def bodies():
    raw=(HERE/"protocol-source-v3.json").read_bytes()
    need(pin(raw)==BODY_PIN,"complete actual source-derived protocol bodies")
    result=json.loads(raw);need(len(result)==31,"all complete protocol and constructor bodies")
    return result
GRAPH_PIN={'bytes': 151294, 'sha256': 'cee880f464bc8429f562cf96b85feac66dcb60e1d3f5baaea08e8ab173ce7381'}
def graph_bodies():
    raw=(HERE/"graph-retention-bodies-v4.json").read_bytes()
    need(pin(raw)==GRAPH_PIN,"complete current ownership and graph retention bodies")
    result=json.loads(raw);need(len(result)==69,"all complete ownership source bodies")
    return result
def verify(raw):
    need(pin(raw)==SOURCE,"entire admitted current3471 source")
    matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
    actual={m[1].decode():m[0] for m in matches}
    need(len(actual)==len(matches)==3471,"complete unique current source population")
    expected=bodies()
    for name,body in expected.items():need(actual[name]==body.encode(),"whole protocol source: "+name)
    for name,body in graph_bodies().items():
        if name=="private_tensor":
            alias=actual["owned_rankn_adam_previous_private_tensor"]
            before=b"fn owned_rankn_adam_previous_private_tensor(";after=b"fn private_tensor("
            need(alias.count(before)==1 and alias.replace(before,after,1)==body.encode(),"whole graph private predecessor declaration inverse")
        else:need(actual[name]==body.encode(),"whole graph ownership source: "+name)
    spec=importlib.util.spec_from_file_location("ce_joint3471_full_private_source",HERE/"private_source_bridge.py")
    bridge=importlib.util.module_from_spec(spec);spec.loader.exec_module(bridge)
    private_proof=bridge.verify(raw)
    return dict(status="PASS_COMPLETE_CURRENT_SOURCE_PROTOCOL_BINDING",source=SOURCE,
        complete_bodies={n:pin(actual[n]) for n in expected},
        complete_graph_ownership_bodies={n:pin(actual[n]) for n in graph_bodies()},
        complete_private_source_successor=private_proof,
        retain_gradient_wire=[93,"public Tensor",0,0,0,0,0,0],
        probability_constructor_operations=[8,6,18,3,21],
        release_rule="release_backward_saved_body sets descriptor word41 only for nonzero Saved words35..37 in these operation kinds",
        partial_rule="partial_execute checks Saved before gradient_apply; increments processed and leaf counts only after success, and records the failing operation",
        native_executed=False,Torch_executed=False)
def predict(raw,public_output,fixture,memory):
    bodies()
    m=memory.Memory(raw)
    graph_bodies()
    spec=importlib.util.spec_from_file_location("ce_graph_full_original_lifetime",HERE/"lifetime.py")
    lifetime=importlib.util.module_from_spec(spec);spec.loader.exec_module(lifetime)
    complete=lifetime.capture(memory,raw)
    all_nodes=complete["complete_descriptor_words"]
    def descriptor(index):
        need(type(index) is int and 0<index<m.q(8),"actual private descriptor index extent")
        address=m.q(4096+(index>>8)*8)
        need(address>>63==1,"original relative descriptor page address")
        at=m.start+(address&((1<<63)-1))+(index&255)*672
        need(0<=at<=len(raw)-672,"complete original private84-word descriptor")
        w=struct.unpack_from("<84Q",raw,at)
        need(list(w)==all_nodes[str(index)] and w[38]==1 and w[40]>0,"actual complete live graph descriptor and incarnation")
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
        return rows
    root_index=m.row(1,public_output)[6]
    need(m.node(public_output)==descriptor(root_index),"original public root agrees with full private descriptor")
    nodes=[];index=root_index
    operations=[8,6,18,3,21] if fixture["target"]["dtype"]==0 else [63270]
    for position,kind in enumerate(operations):
        w=descriptor(index);need(w[5]==kind,"actual complete constructor graph operation")
        ownership=graph_owned(index,w,position,nodes[-1] if nodes else None)
        nodes.append(dict(index=index,operation=kind,words=list(w),ownership=ownership,saved_rows=saved_rows(w)))
        if position<3 and fixture["target"]["dtype"]==0:
            need(w[35:38]==(0,0,0),"original linear prefix has no Saved and will not acquire a freed flag")
            need(w[9]==1 and w[10]==0 and w[6]>0,"single enabled differentiable prefix edge")
        if kind==3:
            need(w[9]==1 and w[10]==0 and w[35]==0 and w[36]!=0 and w[37]==0,"original multiply saves the constant target required for its only differentiable input")
        if kind==63270:
            need(w[35]!=0 and w[36]!=0 and w[37]==0,"both new class-index full input Saved records exist before backward")
        if kind==21:
            need(w[35:37]==(0,0) and w[37]!=0,"original log-softmax saves its complete output")
        if position+1<len(operations):index=w[6]
    first=next(i for i,n in enumerate(nodes) if any(n["words"][35:38]))
    need(all(n["operation"]!=0 for n in nodes[:first]),"no leaf accumulation precedes first released Saved")
    need(first==(3 if fixture["target"]["dtype"]==0 else 0),"complete declared frozen graph prefix")
    return dict(schema="heptatorch.class-index-ce.pre-backward-after-free-prediction.v1",
        status="PREDICTED_FROM_COMPLETE_SOURCE_AND_PRE_BACKWARD_OWNER",
        complete_Owner=pin(raw),source=SOURCE,protocol_bodies=BODY_PIN,
        graph=nodes,complete_pre_backward_lifetime=complete,graph_ownership_bodies=GRAPH_PIN,
        first_saved_position=first,expected_ordinary_status=10,
        expected_partial=[10,first,0,nodes[first]["operation"]],
        predicted_before_any_backward=True,native_error_result_consumed=False,
        complete_original_fourteen_fields_eighty_four_words_eight_tables_preserved=True)
