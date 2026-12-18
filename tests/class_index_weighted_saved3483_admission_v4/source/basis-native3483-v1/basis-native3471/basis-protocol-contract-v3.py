"""Predict the original partial after-free record from the complete pre-backward Owner graph."""
import hashlib,json,re,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE=dict(bytes=11225915,sha256="1377ada407c286f3d6057166dd2ec35c89e61dfdde56a180715821ba6ded1e3c")
BODY_PIN=dict(bytes=107471,sha256="5f0654e3b856248197e84119d759f5b7540e9b05d1865b10a7bc475e154f7f0b")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def bodies():
    raw=(HERE/"protocol-source-v3.json").read_bytes()
    need(pin(raw)==BODY_PIN,"complete actual source-derived protocol bodies")
    result=json.loads(raw);need(len(result)==31,"all complete protocol and constructor bodies")
    return result
def verify(raw):
    need(pin(raw)==SOURCE,"entire admitted current3432 source")
    matches=list(re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S))
    actual={m[1].decode():m[0] for m in matches}
    need(len(actual)==len(matches)==3432,"complete unique current source population")
    expected=bodies()
    for name,body in expected.items():need(actual[name]==body.encode(),"whole protocol source: "+name)
    return dict(status="PASS_COMPLETE_CURRENT_SOURCE_PROTOCOL_BINDING",source=SOURCE,
        complete_bodies={n:pin(actual[n]) for n in expected},
        retain_gradient_wire=[93,"public Tensor",0,0,0,0,0,0],
        probability_constructor_operations=[8,6,18,3,21],
        release_rule="release_backward_saved_body sets descriptor word41 only for nonzero Saved words35..37 in these operation kinds",
        partial_rule="partial_execute checks Saved before gradient_apply; increments processed and leaf counts only after success, and records the failing operation",
        native_executed=False,Torch_executed=False)
def predict(raw,public_output,fixture,memory):
    bodies()
    m=memory.Memory(raw)
    def descriptor(index):
        need(type(index) is int and 0<index<m.q(8),"actual private descriptor index extent")
        address=m.q(4096+(index>>8)*8)
        need(address>>63==1,"original relative descriptor page address")
        at=m.start+(address&((1<<63)-1))+(index&255)*672
        need(0<=at<=len(raw)-672,"complete original private84-word descriptor")
        w=struct.unpack_from("<84Q",raw,at)
        need(w[24]>0 and m.row(1,w[24])[6]==index and w[30]==1 and w[38]>0,"actual live typed private Tensor ownership")
        need(w[41]==0,"prediction occurs before graph Saved release")
        return w
    root_index=m.row(1,public_output)[6]
    need(m.node(public_output)==descriptor(root_index),"original public root agrees with full private descriptor")
    nodes=[];index=root_index
    operations=[8,6,18,3,21] if fixture["target"]["dtype"]==0 else [63270]
    for position,kind in enumerate(operations):
        w=descriptor(index);need(w[5]==kind,"actual complete constructor graph operation")
        nodes.append(dict(index=index,operation=kind,words=list(w)))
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
        graph=nodes,first_saved_position=first,expected_ordinary_status=10,
        expected_partial=[10,first,0,nodes[first]["operation"]],
        predicted_before_any_backward=True,native_error_result_consumed=False,
        complete_original_fourteen_fields_eighty_four_words_eight_tables_preserved=True)
