#!/usr/bin/env python3
"""Shared-leaf gradient interoperability and explicit finite/IEEE boundaries."""
import argparse, json, struct, sys, traceback
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
sys.path.insert(0,str(HERE))
import binding
from mixed import quarters,geometry,dump
sys.path.insert(0,str(ROOT/"tests/typed_chain2077_recovery_v1"))
import archive_reference as archive


class Shared:
    def __init__(self,core,parts,binary,directory,dtype,opcode,first):
        self.core=core;self.native,self.arena,self.audit_unused,self.wire,self.observer=parts
        self.run=self.native.CapturedRun(self.wire,self.observer,binary,directory)
        self.dtype,self.opcode,self.first=dtype,opcode,first
        self.roles={};self.public=set();self.bound=None;self.gradients={};self.versions={}
        self.observations=[];self.successful_backwards=0;self.rollbacks=0

    def call(self,label,commands,error=0,readonly=False):
        return self.run.call(commands,label=label,error=error,readonly=readonly)

    def register(self,name,token,kind,desc,chain=False):
        memory=self.observer.Memory(self.run.owner("identify-"+name,True)["bytes"])
        node=memory.row(1,token)[6]
        binding.need(all(r["node"]!=node for r in self.roles.values()),"distinct descriptor")
        self.roles[name]=dict(token=token,node=node,kind=kind,desc=desc,chain=chain,public_count=1)
        self.public.add(name)

    def token(self,name):
        return self.roles[name]["token"]

    def live(self):
        wanted=set(self.public)
        if any(self.roles[n]["kind"]=="view" for n in wanted):wanted.add("base")
        if "base"in wanted and self.bound is not None:wanted.add(self.bound)
        return wanted

    def observe(self,label):
        owner=self.run.owner(label+"-whole-owner",True);memory=self.observer.Memory(owner["bytes"])
        live=self.live();physical={n:self.core.layout(memory,self.roles[n]["node"])for n in live}
        binding.need({i for i in range(1,memory.q(8))if memory.node(i)[38]==1}=={p["node"]for p in physical.values()},
                     (label,"whole actual descriptor census"))
        views={n for n in live if self.roles[n]["kind"]=="view"};chainholds=set()
        for name,p in physical.items():
            role=self.roles[name];n=p["descriptor"];desc=role["desc"];kind=role["kind"]
            binding.need(p["shape"]==desc["shape"] and p["strides"]==desc["strides"]
                and p["offset"]==desc["offset"] and p["physical_hex"]==desc["physical_hex"]
                and p["version"]==self.versions.get(name,0), (label,name,"independent complete data/layout/version"))
            count=role["public_count"]
            public_word=count if count<=1 else (1<<32)|count
            binding.need(n[25]==public_word and (name in self.public)==bool(count)
                and all(n[i]==0 for i in range(52,72)),"exact protocol public retain count and clear scratch")
            if kind=="leaf":
                grad=physical.get(self.bound)
                binding.need(n[4]==1 and n[5]==n[51]==n[83]==0,"actual shared leaf")
                binding.need((n[11],n[75],n[50],n[26])==(len(views),len(views),0,2*len(views)),"two families retain one leaf")
                binding.need((n[45],n[48],n[49])==(int(grad is not None),grad["node"]if grad else 0,grad["incarnation"]if grad else 0),"one real shared gradient binding")
            elif kind=="view":
                base=physical["base"]
                binding.need(n[4]==n[9]==n[51]==n[83]==1 and n[5]==44 and n[6]==base["node"]
                    and n[7]==n[10]==n[11]==n[26]==n[50]==n[75]==0,"actual direct view edge")
                binding.need(n[80]==base["node"] and n[81]==base["incarnation"]
                    and n[27:29]==base["descriptor"][27:29] and n[82]==0,"view aliases real shared leaf Storage/Version")
                if role["chain"]:
                    chainholds.add(n[34]);hold=memory.row(6,n[34]);storage,raw=memory.storage(hold[2])
                    binding.need(hold[3:]==(1,0,0,0,0) and storage[3]==64 and storage[5:8]==(1,1,0),"live chain metadata Hold")
                    binding.need(struct.unpack("<8Q",raw)==(5208766201260552753,1,p["node"],p["incarnation"],
                        base["node"],base["incarnation"],1,base["node"]),"every metadata word")
                else:binding.need(n[34]==0,"untagged A or220 graph")
            else:
                retained=int("base"in live and self.bound==name)
                binding.need(n[4]==n[5]==n[51]==n[83]==n[11]==n[75]==0
                    and n[26]==n[50]==retained,"seed or bound/public gradient lifetime")
            storage,_=memory.storage(p["storage"]);version=memory.row(3,p["version_handle"])
            binding.need(storage[5:8]==(sum(v["storage"]==p["storage"]for v in physical.values()),1,0)
                and version[3]==sum(v["version_handle"]==p["version_handle"]for v in physical.values()),"all Storage/Version references")
        arena=self.arena.inspect(memory,reclaimed=not live);tables=self.arena.live_tables(memory)
        binding.need(memory.geometry_holds()=={p["geometry_hold"]:p["node"]for p in physical.values()},"all reverse geometry owners")
        holds={p["geometry_hold"]for p in physical.values()}|chainholds|{p["hold_token"]for p in arena["descriptor_pages"]}
        storage={p["storage"]for p in physical.values()}|{memory.row(6,h)[2]for h in holds}
        expected={"1":{self.token(n)for n in live},"2":storage,"3":{p["version_handle"]for p in physical.values()},
                  "4":set(),"5":set(),"6":holds,"7":set(),"8":set()}
        for table,tokens in expected.items():binding.need(set(tables[table])==tokens,(label,table,"complete eight-table census"))
        self.observations.append(dict(label=label,owner=binding.identity(owner["bytes"]),
            bound_gradient=self.bound if "base"in live else None,
            physical={name:dict(node=p["node"],token=p["token"],version=p["version"],
                shape=p["shape"],strides=p["strides"],physical_hex=p["physical_hex"])
                for name,p in physical.items()},all_eight_tables_exact=True))

    def setup(self):
        inf,nan=(0x7c00,0x7e00)if self.dtype==5 else(0x7f80,0x7fc0)
        special=struct.pack("<4H",inf,nan,0x8000,0)
        for name,count,raw in (("base",8,quarters([4]*8,self.dtype)),("seedA",4,quarters([4,8,12,16],self.dtype)),
                               ("seedB",4,quarters([-4,4,-8,8],self.dtype)),("special",4,special)):
            desc=geometry(self.dtype,[1,1,1,1,count],raw)
            row,=self.call("create-"+name,[self.run.create(desc)])
            self.register(name,row["value"],"noAD",desc)
        row,=self.call("enable-leaf",[(202,1,1,self.token("base"),0,0,0,0)])
        binding.need(row["value"]==self.token("base"),"same enabled leaf");self.roles["base"]["kind"]="leaf"
        for name,offset,opcode,action in (("A",1,218,1),("B",3,221 if self.opcode==221 else 211,7 if self.opcode==221 else 1)):
            desc=geometry(self.dtype,[1,1,1,1,4],quarters([4]*8,self.dtype),offset);raw=self.native.geometry(desc)
            row,=self.call("create-view-"+name,[(opcode,1,action,self.token("base"),self.wire.Payload(raw),len(raw),0,0)])
            self.register(name,row["value"],"view",desc,name=="B"and self.opcode==221)
        self.observe("both-families-share-one-leaf")

    def backward_command(self,family,seed=None):
        if family=="A":return (218,1,3,self.token("A"),self.token(seed or "seedA"),0,0,0)
        return (self.opcode,1,1,self.token("B"),self.token(seed or "seedB"),1,0,0)

    def getters(self,label,expected=None):
        values=[]
        for opcode in (217,self.opcode):
            acquire=opcode==217 and expected not in (None,0)
            before=self.run.owner(label+"-217-acquire-before",True) if acquire else None
            row,=self.call(label+"-"+str(opcode),[(opcode,1,2,self.token("base"),0,0,0,0)],
                          readonly=expected is not None and not acquire)
            if acquire:
                # The original217 getter acquires one public protocol retain.
                # The original220/221 getter republishes idempotently. Require
                # the exact inherited distinction, including all Owner bytes.
                after=self.run.owner(label+"-217-acquire-after",True)
                role=self.roles[self.bound];role["public_count"]+=1
                memory=self.observer.Memory(before["bytes"]);index=role["node"]
                page=memory.q(4096+(index>>8)*8)
                offset=memory.start+(page&((1<<63)-1))+(index&255)*672+200
                expected_owner=bytearray(before["bytes"])
                struct.pack_into("<Q",expected_owner,offset,(1<<32)|role["public_count"])
                binding.need(after["length"]==before["length"] and after["bytes"]==bytes(expected_owner),
                             "217 getter changes exactly its inherited public-retain word")
            binding.need(not row["payload"],"getter has no payload")
            values.append(row["value"])
        binding.need(values[0]==values[1] and (expected is None or values[0]==expected),"both entries expose the identical actual gradient")
        return values[0]

    def backward(self,family,label,new_name=None,special=False):
        row,=self.call(label,[self.backward_command(family,"special"if special else None)])
        binding.need(row["value"]==1 and not row["payload"],"actual shared-leaf backward")
        self.successful_backwards+=1
        if special:
            binding.need(self.bound is None and family=="B","IEEE first-gradient fixture")
            words=[0]*8
            words[3:7]=struct.unpack("<4H",bytes.fromhex(self.roles["special"]["desc"]["physical_hex"]))
            raw=struct.pack("<8H",*words);values=None
        else:
            values=[0]*8 if self.bound is None else list(self.gradients[self.bound])
            offset,seed=(1,[4,8,12,16])if family=="A"else(3,[-4,4,-8,8])
            for index,value in enumerate(seed):values[offset+index]+=value
            raw=quarters(values,self.dtype)
        if self.bound is None:
            binding.need(new_name is not None,"new expected gradient role")
            token=self.getters(label+"-publish")
            binding.need(token and all(r["token"]!=token for r in self.roles.values()),"new owned shared gradient")
            self.register(new_name,token,"noAD",geometry(self.dtype,[1,1,1,1,8],raw))
            self.bound=new_name;self.versions[new_name]=1
        else:
            self.versions[self.bound]+=1
            self.roles[self.bound]["desc"]=geometry(self.dtype,[1,1,1,1,8],raw)
            if "base"in self.public:self.getters(label+"-same",self.token(self.bound))
        self.gradients[self.bound]=values
        self.observe(label)

    def clear(self,opcode,label):
        row,=self.call(label,[(opcode,1,3,self.token("base"),0,0,0,0)])
        binding.need(row["value"]==1 and not row["payload"],"cross-entry clear acknowledgement")
        self.bound=None;self.getters(label+"-absent",0);self.observe(label)

    def refusal(self,label,commands,error=7):
        self.call(label,commands,error=error);self.rollbacks+=1;self.observe(label)

    def drop(self,name):
        kind=self.roles[name]["kind"]
        opcode,action=(self.opcode,6)if name in self.gradients else(221,10)if name=="B"and self.opcode==221 else(211,4)if kind in("leaf","view")else(147,5)
        while self.roles[name]["public_count"]:
            row,=self.call("release-"+name,[(opcode,1,action,self.token(name),0,0,0,0)])
            binding.need(row["value"]==1 and not row["payload"],"actual release acknowledgement")
            self.roles[name]["public_count"]-=1
            if not self.roles[name]["public_count"]:self.public.remove(name)
            self.observe("released-"+name)

    def execute(self):
        self.setup()
        order=("A","B","A")if self.first=="A"else("B","A","B")
        for index,family in enumerate(order):
            self.backward(family,str(index)+"-finite-"+family,"oldgrad"if index==0 else None)
        self.refusal("both-backwards-then-late-error",[self.backward_command("A"),self.backward_command("B"),
            (self.opcode,1,99,0,0,0,0,0)])
        if self.opcode==221:
            self.refusal("218-refuses-tagged221-root",[(218,1,3,self.token("B"),self.token("seedA"),0,0,0)],error=9)
            self.refusal("221-refuses-untagged218-root",[(221,1,1,self.token("A"),self.token("seedB"),1,0,0)])
            self.refusal("211-refuses-tagged221-release",[(211,1,4,self.token("B"),0,0,0,0)],error=9)
        self.clear(self.opcode if self.first=="A" else 217,"cross-entry-clear-keeps-old-public-gradient")
        self.backward("B","IEEE-gradient-shared-leaf","ieeegrad",special=True)
        self.refusal("finite218-refuses-existing-IEEE-gradient",[self.backward_command("A")],error=9)
        self.drop("B")
        self.refusal("finite218-still-refuses-after221-final-edge-release",[self.backward_command("A")],error=9)
        self.clear(217,"217-clear-of-IEEE-binding-keeps-public-IEEE-gradient")
        self.backward("A","A-rebind-after-IEEE-clear","finalgrad")
        self.drop("base")
        self.backward("A","A-backward-after-public-leaf-release")
        self.drop("A")
        for name in ("seedA","seedB","special","oldgrad","ieeegrad","finalgrad"):self.drop(name)
        binding.need(not self.live() and not self.public,"all shared graph, bindings and public gradients reclaimed")
        self.run.finish()
        return dict(status="PASS_NATIVE_SHARED_LEAF_BOUNDARIES",dtype=self.dtype,B_opcode=self.opcode,
            first_family=self.first,frames=len(self.run.frames),owners=len(self.run.owners),
            observations=self.observations,successful_backwards=self.successful_backwards,
            complete_owner_rollbacks=self.rollbacks,child_exit=self.run.session.exit_code,
            whole_eight_table_and_reference_census=True,exact_dyadic_and_raw_IEEE_expected=True,
            actual_Torch_executed=False,full_pytorch_rewrite_complete=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--profile",choices=tuple(binding.PROFILES),required=True)
    parser.add_argument("--build",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    binding.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"isolated asserted native gate")
    inputs=archive.WholeInputs();inputs.read(Path(__file__).resolve());inputs.read(HERE/"mixed.py")
    archive.verify_upstream(ROOT,inputs)
    import native_core as core
    proof,inverse,binary=binding.bind_build(ROOT,args.build.resolve(strict=True),args.profile,inputs)
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False)
    parts=core.framework();results=[];current=None
    try:
        for dtype in (5,6):
            for opcode in (220,221):
                for first in ("A","B"):
                    name=f"dtype{dtype}-opcode{opcode}-{first}-first"
                    current=Shared(core,parts,binary,output/name,dtype,opcode,first)
                    result=current.execute();results.append(result)
                    dump(output/name/"shared-report.json",result)
                    print(json.dumps(dict(name=name,status=result["status"],frames=result["frames"])),flush=True)
        binding.need(len(results)==8 and all(r["child_exit"]==0 for r in results),"all eight actual shared-leaf cases")
        binding.need(binding.bind_build(ROOT,args.build.resolve(strict=True),args.profile,inputs)[0]==proof,"whole build unchanged")
        final=dict(schema="heptatorch.dual-autograd.shared-leaf.v1",status="PASS_NATIVE_SHARED8_GRADIENT_BOUNDARIES",
            profile=args.profile,cases=results,case_count=8,complete_current_build=proof,artifact_reader_inverse=inverse,
            frames=sum(r["frames"]for r in results),owners=sum(r["owners"]for r in results),
            owner_audits=sum(len(r["observations"])for r in results),
            complete_owner_rollbacks=sum(r["complete_owner_rollbacks"]for r in results),
            successful_backwards=sum(r["successful_backwards"]for r in results),
            native_executed=True,actual_Torch_executed=False,complete_current_inputs=inputs.recheck(),
            finite_and_IEEE_domains_remain_distinct=True,full_pytorch_rewrite_complete=False)
        dump(output/"report.json",final)
        print(json.dumps({k:final[k]for k in ("status","case_count","frames","owners","owner_audits","complete_owner_rollbacks","successful_backwards")}))
    except BaseException:
        if current is not None:current.run.failure()
        dump(output/"failure.json",dict(status="FAIL_SHARED_LEAF_BOUNDARIES",completed=len(results),traceback=traceback.format_exc()))
        raise


if __name__=="__main__":main()

