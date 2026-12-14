#!/usr/bin/env python3
"""Pure controls for the added legal mutation-proxy observer; never a runtime."""
import copy,struct,types

def run(gate,wire,actual_outputs,case_plan,rejects):
    need=gate.need;negative=[];positives=[]
    def refuse(label,fn):
        rejects("mutation-proxy-"+label,fn);negative.append(label)
    need(set(actual_outputs)==set(gate.NAME_DTYPES),"all six original output dtype positives")
    need(len(case_plan)==30464 and len({p[0]for p in case_plan})==30464
         and [p[0]for p in case_plan]==sorted(p[0]for p in case_plan)
         and all(type(p[0])is int and type(p[1])is int and type(p[2])is int
                 and 0<=p[1]<=64 and 0<=p[2]<=258 and p[3]in gate.DTYPES for p in case_plan),
         "every original success has one bounded proxy declaration in exact case order")
    def request_positive(cap,label):
        before=copy.deepcopy(cap);proxy=gate.mutation_proxy_expected(cap)
        need(cap==before,"proxy geometry derivation cannot mutate the frozen snapshot")
        need(proxy==dict(cap,shape=[cap["numel"]],strides=[1],contiguous=True,channels_last=False),
             "all other original snapshot fields, including bytes and Version, remain exact")
        geometry=gate.alias_geometry(proxy)
        command=gate.native.Run.alias(types.SimpleNamespace(wire=wire),0x101000001,geometry)
        raw=wire.packet([command])
        words=struct.unpack_from("<8Q",raw,32)
        need(words[:4]==(147,1,6,0x101000001)and words[5:]==(48,0,0)
             and words[4]%8==0 and len(raw)==words[4]+48,
             "complete public alias request with exactly one six-word rank1 geometry payload")
        need(struct.unpack_from("<6Q",raw,words[4])==
             (gate.NAME_DTYPES[cap["dtype"]][0],1,0,cap["numel"],cap["numel"],1),
             "rank1 proxy uses the original dtype, exact complete Storage extent and C stride")
        positives.append(dict(label=label,dtype=cap["dtype"],numel=cap["numel"],
                              original_rank=len(cap["shape"]),request_bytes=len(raw),
                              request_sha256=gate.sha(raw),native_executed=False))
    for dtype,cap in sorted(actual_outputs.items()):request_positive(cap,"actual-reference-"+dtype)
    # Synthetic controls exercise exact public bounds; they are not added cases
    # and are never reported as observed Torch/native values.
    def sample(count):
        return dict(shape=[count],strides=[1],numel=count,storage_offset=0,storage_bytes=count,
          version=0,requires_grad=0,is_leaf=True,grad_fn=None,physical_hex="00"*count,
          logical_hex="00"*count,contiguous=True,channels_last=False,dtype="torch.bool",
          element_width=1,is_view=False,base_is_none=True)
    for count in (0,1,262144):request_positive(sample(count),"synthetic-domain-%d"%count)
    positive=sample(2)
    for field in sorted(gate.SNAPSHOT_FIELDS):
        bad=copy.deepcopy(positive);del bad[field]
        refuse("missing-snapshot-"+field,lambda bad=bad:gate.mutation_proxy_expected(bad))
    bad=dict(positive,extra=True)
    refuse("extra-snapshot-field",lambda:gate.mutation_proxy_expected(bad))
    changes=[("boolean-count","numel",True),("negative-count","numel",-1),
      ("dimension-too-large","numel",262145),("wrong-dtype","dtype","torch.int32"),
      ("wrong-width","element_width",2),("nonzero-offset","storage_offset",1),
      ("padded-storage","storage_bytes",3),("physical-bytes","physical_hex","000000"),
      ("logical-bytes","logical_hex","000000"),("shape-count","shape",[3]),
      ("shape-stride-rank","strides",[]),("noncontiguous-flag","contiguous",False),
      ("requires-grad","requires_grad",1),("not-leaf","is_leaf",False),
      ("history","grad_fn",1),("is-view","is_view",True),
      ("base","base_is_none",False),("noncontiguous-stride","strides",[2])]
    for label,field,value in changes:
        bad=dict(positive,**{field:value})
        refuse(label,lambda bad=bad:gate.mutation_proxy_expected(bad))
    need(len(negative)==36,"all complete-snapshot and public rank1-domain negative controls")
    identity={5:dict(storage=0x102000001,version_handle=0x103000001)}
    original={5:dict(storage=[1,1,64,2,1,2,0,0],version=[1,1,0,2,0,0,0,0])}
    class Rows:
        def __init__(self,storage,version):self.storage,self.version=storage,version
        def row(self,kind,handle):
            need((kind,handle)in((2,0x102000001),(3,0x103000001)),"exact synthetic reference handle")
            return tuple(self.storage if kind==2 else self.version)
    for retain,version in ((0,0),(1,0),(1,1),(0,1)):
        storage=list(original[5]["storage"]);counter=list(original[5]["version"])
        storage[5]+=retain;counter[3]+=retain;counter[2]+=version
        memory=Rows(storage,counter)
        gate.mutation_proxy_references(memory,identity,original,retain,version,"source-positive")
        for kind in (2,3):
            for word in range(8):
                left=list(storage);right=list(counter)
                (left if kind==2 else right)[word]+=1;bad=Rows(left,right)
                refuse("refs-%d-%d-kind%d-word%d"%(retain,version,kind,word),
                  lambda bad=bad,retain=retain,version=version:
                    gate.mutation_proxy_references(bad,identity,original,retain,version,"negative"))
    memory=Rows(list(original[5]["storage"]),list(original[5]["version"]))
    for kind,word in (("storage",5),("version",3),("version",2)):
        bad=copy.deepcopy(original);bad[5][kind][word]+=1
        refuse("baseline-"+kind+"-"+str(word),
          lambda bad=bad:gate.mutation_proxy_references(memory,identity,bad,0,0,"negative"))
    for label,identities,previous in (("missing-identity",{},original),("missing-baseline",identity,{})):
        refuse(label,lambda identities=identities,previous=previous:
          gate.mutation_proxy_references(memory,identities,previous,0,0,"negative"))
    for name in ("retain","version"):
        for value in (-1,2,True):
            retain=value if name=="retain"else 0;version=value if name=="version"else 0
            refuse("invalid-"+name+"-"+repr(value),lambda retain=retain,version=version:
              gate.mutation_proxy_references(memory,identity,original,retain,version,"negative"))
    for kind in ("storage","version"):
        for width in (7,9):
            bad=copy.deepcopy(original);bad[5][kind]=(bad[5][kind]+[0])[:width]
            refuse("baseline-width-"+kind+"-"+str(width),lambda bad=bad:
              gate.mutation_proxy_references(memory,identity,bad,0,0,"negative"))
    need(len(negative)==115 and len(set(negative))==115,"exact complete115 new proxy refusal controls")
    return dict(schema="heptatorch.masked161.mutation-proxy-source-controls.v1",
      negative_controls=negative,negative_count=115,positive_requests=positives,
      positive_requests_count=9,positive_reference_row_transitions=4,
      actual_reference_successes=len(case_plan),all_original_reference_snapshots_unchanged=True,
      original585_controls_retained=True,native_executed=False,Torch_executed=False,
      fake_Owner_rows_are_only_negative_control_inputs=True,
      actual_Storage_Version_lifetime_qualified=False)
