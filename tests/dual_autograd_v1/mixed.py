#!/usr/bin/env python3
"""Interleave original218 lifetimes and220/221 in one physically audited Owner."""
import argparse, gzip, importlib.util, itertools, json, struct, sys, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding
sys.path.insert(0,str(ROOT/"tests/typed_chain2077_recovery_v1"))
import archive_reference as archive


def dump(path,value):
    with Path(path).open("x") as stream:
        stream.write(json.dumps(value,indent=2,sort_keys=True)+"\n")


def quarters(values,dtype):
    raw=bytearray()
    for value in values:
        binding.need(type(value) is int and abs(value)<=128,"bounded exact quarter-unit fixture")
        if dtype==5:
            raw+=struct.pack("<e",value/4)
        else:
            word=struct.unpack("<I",struct.pack("<f",value/4))[0]
            binding.need(word&65535==0,"exactly representable BF16 fixture")
            raw+=struct.pack("<H",word>>16)
    return bytes(raw)


def geometry(dtype,shape,storage,offset=0):
    strides=[];step=1
    for n in reversed(shape):
        strides.append(step);step*=max(n,1)
    return dict(dtype=dtype,shape=shape,strides=list(reversed(strides)),offset=offset,
                storage_elements=len(storage)//2,physical_hex=storage.hex())


def mixed_class(core):
    class Mixed(core.ChainRun):
        def __init__(self,parts,binary,directory,row,reference,opcode):
            super().__init__(parts,binary,directory,row,reference)
            self.opcode=opcode;self.b={};self.bpublic=set();self.bbinding=None
            self.bexpected=[0]*12;self.bversion=0;self.bbackwards=0
            self.whole_audits=[];self.last_a=None;self.mixed_rollbacks=0

        def register_b(self,name,token,kind,desc,parents=(),chain=False):
            memory=self.observer.Memory(self.run.owner("B-identify-"+name,True)["bytes"])
            node=memory.row(1,token)[6]
            binding.need(node not in self.nodes.values() and all(v["node"]!=node for v in self.b.values()),
                         "independent mixed-role descriptor")
            self.b[name]=dict(node=node,token=token,kind=kind,desc=desc,parents=tuple(parents),chain=chain)
            self.bpublic.add(name)

        def live_b(self):
            wanted=set(self.bpublic)
            while True:
                old=set(wanted)
                for name in list(wanted):
                    wanted.update(self.b[name]["parents"])
                    if self.b[name]["kind"]=="view":wanted.add("base")
                    if name=="base" and self.bbinding is not None:wanted.add(self.bbinding)
                if wanted==old:return wanted

        def observe(self,label,compare=True):
            owner=self.run.owner(label+"-mixed-whole-owner",True)
            memory=self.observer.Memory(owner["bytes"])
            alive,blive=self.live_names(),self.live_b()
            roles={"A:"+n:dict(node=self.nodes[n],token=self.handles[n],kind=self.kind[n],public=n in self.public,
                   parents=tuple("A:"+p for p in self.edges.get(n,())),
                   view_base="A:"+self.views[n] if n in self.views else None,chain=False) for n in alive}
            roles.update({"B:"+n:dict(node=self.b[n]["node"],token=self.b[n]["token"],kind=self.b[n]["kind"],
                   public=n in self.bpublic,parents=tuple("B:"+p for p in self.b[n]["parents"]),
                   view_base="B:base" if self.b[n]["kind"]=="view" else None,chain=self.b[n]["chain"]) for n in blive})
            physical={n:core.layout(memory,r["node"]) for n,r in roles.items()}
            active={i for i in range(1,memory.q(8)) if memory.node(i)[38]==1}
            binding.need(active=={r["node"]for r in roles.values()},(label,"whole mixed descriptor census"))
            bindings={}
            if "base"in alive and self.binding is not None:bindings["A:base"]="A:"+self.binding
            if "base"in blive and self.bbinding is not None:bindings["B:base"]="B:"+self.bbinding
            # Repeated Add operands contribute two independently owned edges.
            incoming={n:sum(r["parents"].count(n) for r in roles.values()) for n in roles}
            viewrefs={n:sum(r["view_base"]==n for r in roles.values()) for n in roles}
            gradrefs={n:sum(g==n for g in bindings.values()) for n in roles}
            chain_holds=set()
            for name,r in roles.items():
                p=physical[name];n=p["descriptor"];kind=r["kind"]
                binding.need(n[25]==int(r["public"]) and n[24]==r["token"],(label,name,"public identity"))
                binding.need(all(n[i]==0 for i in range(52,72)),(label,name,"all steady-state queue words clear"))
                binding.need((n[11],n[75],n[50],n[26])==
                    (incoming[name] if kind=="leaf" else 0,viewrefs[name],gradrefs[name],
                     incoming[name]+viewrefs[name]+gradrefs[name]),(label,name,"all graph/view/gradient retains"))
                if kind=="leaf":
                    binding.need(n[3]==n[5]==n[51]==n[83]==0 and n[4]==1,"actual strict leaf")
                    gradient=physical.get(bindings.get(name))
                    binding.need((n[45],n[48],n[49])==(int(gradient is not None),
                        gradient["node"] if gradient else 0,gradient["incarnation"] if gradient else 0),"actual bound gradient incarnation")
                elif kind=="view":
                    parent=physical[r["parents"][0]];base=physical[r["view_base"]]
                    binding.need(n[4]==n[9]==n[51]==n[83]==1 and n[5]==44 and n[6]==parent["node"]
                        and n[7]==n[10]==0,"actual immediate op44 parent")
                    binding.need(n[80]==base["node"] and n[81]==base["incarnation"]
                        and p["storage"]==base["storage"] and p["version_handle"]==base["version_handle"]
                        and n[82]==base["version"],"actual ultimate-leaf alias and saved version")
                    if r["chain"]:
                        chain_holds.add(n[34]);hold=memory.row(6,n[34]);storage,raw=memory.storage(hold[2])
                        depth=1;cursor=r["parents"][0]
                        while roles[cursor]["kind"]=="view":
                            depth+=1;cursor=roles[cursor]["parents"][0]
                        binding.need(hold[3:]==(1,0,0,0,0) and storage[3]==64 and storage[5:8]==(1,1,0),"owned chain metadata")
                        binding.need(struct.unpack("<8Q",raw)==(5208766201260552753,1,p["node"],p["incarnation"],
                            parent["node"],parent["incarnation"],depth,base["node"]),"all eight chain metadata words")
                    else:binding.need(n[34]==0,"unchanged untagged A/220 graph edge")
                elif kind=="add":
                    lft,rgt=r["parents"]
                    binding.need(n[4]==n[5]==n[9]==n[10]==1 and n[6]==roles[lft]["node"] and n[7]==roles[rgt]["node"],"both Add edges")
                    binding.need(n[51]==n[80]==n[81]==n[82]==n[83]==0,"Add remains a nonview")
                else:binding.need(n[3]==n[4]==n[5]==n[51]==n[83]==0,"noAD seed/gradient")
                storage,_=memory.storage(p["storage"]);version=memory.row(3,p["version_handle"])
                binding.need(storage[5:8]==(sum(q["storage"]==p["storage"]for q in physical.values()),1,0)
                    and version[3]==sum(q["version_handle"]==p["version_handle"]for q in physical.values()),"complete data Storage/Version retain census")
            arena=self.arena.inspect(memory,reclaimed=not roles)
            tables=self.arena.live_tables(memory)
            geometries={p["geometry_hold"]for p in physical.values()}
            binding.need(memory.geometry_holds()=={p["geometry_hold"]:p["node"]for p in physical.values()},"whole geometry reverse census")
            holds=geometries|chain_holds|{p["hold_token"]for p in arena["descriptor_pages"]}
            storages={p["storage"]for p in physical.values()}|{memory.row(6,h)[2]for h in holds}
            expected={"1":{r["token"]for r in roles.values()},"2":storages,
                "3":{p["version_handle"]for p in physical.values()},"4":set(),"5":set(),"6":holds,"7":set(),"8":set()}
            for table,tokens in expected.items():
                binding.need(set(tables[table])==tokens,(label,table,"complete eight-table mixed ownership census"))
            selected={n:physical["A:"+n]for n in sorted(self.public)}
            if "base"in alive and "base"in self.public and self.binding is not None and self.binding not in self.public:
                selected["bound_gradient"]=physical["A:"+self.binding]
            snapshots={n:core.snapshot17(p)for n,p in selected.items()}
            if compare:
                binding.need(label in self.ref_rows,"fixed historical A checkpoint")
                self.last_a=self.ref_rows[label]
                self.used_reference.append(label)
            if self.last_a is not None:
                binding.need(snapshots==self.last_a["snapshots"],(label,"all seventeen A fields unchanged through B operations"))
                relations={a+"--"+b:dict(same_tensor=selected[a]["node"]==selected[b]["node"],
                    same_storage=selected[a]["storage"]==selected[b]["storage"],
                    left_version=selected[a]["version"],right_version=selected[b]["version"])
                    for a,b in itertools.combinations(selected,2)}
                expected_pairs={}
                for key,value in self.last_a["relations"].items():
                    a,b=key.split("--");newkey=key if key in relations else b+"--"+a
                    expected_pairs[newkey]=value if newkey==key else dict(value,left_version=value["right_version"],right_version=value["left_version"])
                binding.need(relations==expected_pairs,(label,"all historical A alias and version relations"))
            for name in blive:
                desc=self.b[name]["desc"];p=physical["B:"+name]
                binding.need(p["shape"]==desc["shape"] and p["strides"]==desc["strides"]
                    and p["offset"]==desc["offset"] and p["physical_hex"]==desc["physical_hex"]
                    and p["version"]==(self.bversion if name=="grad" else 0), (label,name,"independent exact B data/layout/version"))
            self.whole_audits.append(dict(label=label,owner=binding.identity(owner["bytes"]),
                roles={n:dict(node=p["node"],token=p["token"],storage=p["storage"],version=p["version"],
                    version_handle=p["version_handle"],shape=p["shape"],strides=p["strides"],logical_hex=p["logical_hex"])
                    for n,p in physical.items()},all_eight_tables_exact=True))
            return {n:physical["A:"+n]for n in alive}

        def setup_b(self):
            dtype=self.row["dtype"]
            for name,count,values in (("base",12,[4]*12),("seed",4,[4,-2,1,8])):
                desc=geometry(dtype,[1,1,1,1,count],quarters(values,dtype))
                row,=self.call("B-create-"+name,[self.run.create(desc)])
                self.register_b(name,row["value"],"noAD",desc)
            row,=self.call("B-enable-leaf",[(202,1,1,self.b["base"]["token"],0,0,0,0)])
            binding.need(row["value"]==self.b["base"]["token"],"same actual B leaf")
            self.b["base"]["kind"]="leaf"
            parent="base"
            for name,count,offset in ([("stem",8,1),("root",4,2)] if self.opcode==221 else [("root",4,2)]):
                desc=geometry(dtype,[1,1,1,1,count],quarters([4]*12,dtype),offset)
                raw=self.native.geometry(desc)
                opcode,action=(221,7) if self.opcode==221 else (211,1)
                row,=self.call("B-create-"+name,[(opcode,1,action,self.b[parent]["token"],self.wire.Payload(raw),len(raw),0,0)])
                self.register_b(name,row["value"],"view",desc,(parent,),self.opcode==221)
                parent=name
            self.observe("B-setup",compare=False)

        def backward_b(self,label):
            row,=self.call(label,[(self.opcode,1,1,self.b["root"]["token"],self.b["seed"]["token"],1,0,0)])
            binding.need(row["value"]==1 and not row["payload"],"actual B backward acknowledgement")
            for index,value in enumerate((4,-2,1,8)):
                self.bexpected[2+index]+=value
            self.bversion+=1;self.bbackwards+=1
            desc=geometry(self.row["dtype"],[1,1,1,1,12],quarters(self.bexpected,self.row["dtype"]))
            if self.bbinding is None:
                row,=self.call("B-publish-gradient",[(self.opcode,1,2,self.b["base"]["token"],0,0,0,0)])
                self.register_b("grad",row["value"],"noAD",desc)
                self.bbinding="grad"
            else:self.b["grad"]["desc"]=desc
            self.observe(label,compare=False)

        def drop_b(self,name):
            kind=self.b[name]["kind"]
            opcode,action=(self.opcode,6) if name=="grad" else ((221,10) if self.opcode==221 else (211,4)) if kind in ("leaf","view") else (147,5)
            row,=self.call("B-release-"+name,[(opcode,1,action,self.b[name]["token"],0,0,0,0)])
            binding.need(row["value"]==1 and not row["payload"],"B release acknowledgement")
            self.bpublic.remove(name)
            self.observe("B-released-"+name,compare=False)

        def execute_mixed(self):
            self.setup()
            self.setup_b()
            self.backward("first-backward","oldgrad")
            self.backward_b("B-first-backward")
            self.get_gradient("oldgrad","get-first-gradient")
            self.backward_b("B-repeat-backward")
            self.backward("repeat-backward")
            commands=[(218,1,3,self.handles[self.row["root"]],self.handles["seed"],0,0,0),
                (self.opcode,1,1,self.b["root"]["token"],self.b["seed"]["token"],1,0,0),
                (self.opcode,1,99,0,0,0,0,0)]
            self.call("mixed-successful-A-and-B-then-late-error",commands,error=7)
            self.mixed_rollbacks+=1
            self.observe("mixed-rollback",compare=False)
            self.clear_gradient("clear-gradient-old-public-survives")
            if self.opcode==221:self.drop_b("stem")
            self.backward("recreate-backward","newgrad")
            self.get_gradient("newgrad","get-recreated-gradient")
            self.drop_b("base")
            self.backward_b("B-backward-after-private-parent-and-leaf")
            first=["base",self.row["root"]] if self.row["release_order"]=="base-first" else [self.row["root"],"base"]
            for name in first+["seed","oldgrad","newgrad"]:
                if name in self.public:self.drop(name)
            for name in ("root","seed","grad"):self.drop_b(name)
            binding.need(not self.public and not self.live_names() and not self.bpublic and not self.live_b(),
                         "both actual graph families fully released")
            binding.need(self.used_reference==[r["label"]for r in self.reference["timeline"]],
                         "all original A historical checkpoints checked once in original order")
            self.run.finish()
            return dict(status="PASS_NATIVE_MIXED_OWNER",A_case_id=self.row["case_id"],B_opcode=self.opcode,
                dtype=self.row["dtype"],frames=len(self.run.frames),owners=len(self.run.owners),
                mixed_whole_owner_audits=self.whole_audits,mixed_transaction_rollbacks=self.mixed_rollbacks,
                A_backward_calls=3,B_backward_calls=self.bbackwards,
                A_historical_Torch_checkpoints=len(self.used_reference),fresh_Torch_executed=False,
                B_exact_dyadic_model=True,all_eight_tables_and_all_retain_counts_checked=True,
                both_graph_families_reclaimed=True,child_exit=self.run.session.exit_code)

    return Mixed


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",choices=tuple(binding.PROFILES),required=True)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
                 "isolated mixed native gate with all assertions")
    inputs=archive.WholeInputs();inputs.read(Path(__file__).resolve())
    archive.verify_upstream(ROOT,inputs)
    import native_core as core
    proof,artifact_inverse,binary=binding.bind_build(ROOT,args.build.resolve(strict=True),args.profile,inputs)
    refs,reference_proof,reference_binding=archive.read_reference(ROOT,inputs)
    reference={r["case_id"]:r for r in refs}
    plan=inputs.json(ROOT/archive.PACKAGE/"reference/fixed-inputs.json")
    selected=[r for r in plan["cases"] if r["name"] in ("shared-parent-fanin","empty-chain","empty-fanin")]
    binding.need(len(selected)==6,"fixed two-dtype, three-shape original recipe population")
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    Mixed=mixed_class(core);parts=core.framework();results=[];current=None
    try:
        for row in selected:
            for opcode in (220,221):
                name=row["case_id"]+"-mixed-"+str(opcode)
                current=Mixed(parts,binary,output/name,row,reference[row["case_id"]],opcode)
                result=current.execute_mixed();results.append(result)
                dump(output/name/"mixed-report.json",result)
                print(json.dumps(dict(name=name,status=result["status"],frames=result["frames"],owners=result["owners"])),flush=True)
        binding.need(len(results)==12 and all(r["child_exit"]==0 for r in results),"all twelve native children completed")
        binding.need(binding.bind_build(ROOT,args.build.resolve(strict=True),args.profile,inputs)[0]==proof,
                     "complete actual build unchanged after mixed execution")
        result=dict(schema="heptatorch.dual-autograd.mixed-owner.v1",status="PASS_NATIVE_MIXED12_OWNER_LIFETIMES",
            profile=args.profile,cases=results,case_count=12,complete_current_build=proof,artifact_reader_inverse=artifact_inverse,
            reference_proof=reference_proof,reference_binding=reference_binding,
            frames=sum(r["frames"]for r in results),owners=sum(r["owners"]for r in results),
            mixed_owner_audits=sum(len(r["mixed_whole_owner_audits"])for r in results),
            mixed_transaction_rollbacks=sum(r["mixed_transaction_rollbacks"]for r in results),
            native_executed=True,fresh_Torch_executed=False,historical_A_reference=True,
            B_model_is_not_Torch=True,full_pytorch_rewrite_complete=False,complete_current_inputs=inputs.recheck())
        dump(output/"report.json",result)
        print(json.dumps({k:result[k]for k in ("status","case_count","frames","owners","mixed_owner_audits","mixed_transaction_rollbacks")}))
    except BaseException:
        if current is not None:current.failure()
        dump(output/"failure.json",dict(status="FAIL_NATIVE_MIXED_OWNER",completed=len(results),traceback=traceback.format_exc()))
        raise


if __name__=="__main__":
    main()
