"""Exact dense Half detach/data alias family and original complete Owner inventory."""
from common2019_half47_successors_v2.cases import require
from common2019_half47_successors_v2.owner import view_native
MASK=(1<<64)-1
class AliasFamily:
    def __init__(self,owner,before,raw,source,kind):
        self.owner,self.before,self.raw,self.source,self.kind=owner,before,raw,source,kind
        require(kind in("detach","data"),"only explicit ordinary aliases")
        self.root=owner.public_node(before,source);self.node=list(before["nodes"][str(self.root)])
        self.index=before["header"]["next"];self.counter=before["header"]["incarnation"]
        self.storage,self.version=self.node[27:29];self.alias=None;self.alias_version=None
        self.memory=view_native.Memory(raw);self.old={k:view_native.live_rows(self.memory,k)for k in range(1,9)}
        role=owner.half_role(before,self.root)
        require(role["dtype"]in(5,6)and self.node[0:2]==[1,2]and self.node[12:16]==[2,0,0,0]
            and self.node[16:20]==[1,0,0,0]and self.node[26]==self.node[75]==0,
            "literal original dense noAD source without a retained view")
        self.srow=list(owner._live_row(before,2,self.storage,"alias-source-Storage"))
        self.vrow=list(owner._live_row(before,3,self.version,"alias-source-Version"))
        require(self.srow[3:]==[4,16,1,1,0]and self.vrow[2:]==[0,1,0,0,0,0],
            "exact original allocation, sole Storage and sole initial Version")
    def capture_identity(self,after,token):
        require(self.alias is None and self.owner.public_node(after,token)==self.index,"one fresh declared alias descriptor")
        self.alias=token;node=after["nodes"][str(self.index)];self.alias_version=node[28]
        require(token!=self.source and token not in self.old[1],"fresh Tensor owner identity")
        if self.kind=="detach":
            require(self.alias_version==self.version,"detach shares the exact original Version")
        else:
            require(self.alias_version!=self.version and self.alias_version not in self.old[3],"data alias has a fresh independent Version")
    def verify(self,after,raw,active,root_version,alias_version,expected_bytes):
        require(self.alias is not None and set(active)<=set(("root","alias")),"explicit retained alias endpoints")
        owner=self.owner;memory=view_native.Memory(raw)
        root_live="root"in active;alias_live="alias"in active
        for key,node in self.before["nodes"].items():
            if owner.w(node,304)and int(key)!=self.root:
                require(after["nodes"].get(key)==node,"all84 words of each unrelated live node")
        def live(index):
            node=after["nodes"].get(str(index));return node is not None and owner.w(node,304)!=0
        require(live(self.root)==root_live and live(self.index)==alias_live,"exact source/alias liveness")
        if root_live:require(after["nodes"][str(self.root)]==self.node,"all84 source words remain unchanged")
        if alias_live:
            expected=[0]*84
            expected[0:3]=[1,2,self.node[2]];expected[8]=self.node[8]
            expected[12]=2;expected[16]=1
            expected[24:31]=[self.alias,1,0,self.storage,self.alias_version,0,1]
            expected[38]=1;expected[40]=self.counter+1;expected[72]=self.node[72]
            require(after["nodes"][str(self.index)]==expected,"all84 independently derived detached/data words; no hidden ViewInfo, AD or Saved")
            owner.half_role(after,self.index)
        old_live={int(k)for k,n in self.before["nodes"].items()if owner.w(n,304)}
        expected_live=(old_live-({self.root}if not root_live else set()))|({self.index}if alias_live else set())
        require({int(k)for k,n in after["nodes"].items()if owner.w(n,304)}==expected_live,"no undeclared live descriptor")
        require(after["header"]["next"]==self.index+1 and after["header"]["incarnation"]==self.counter+1,
            "exact single new descriptor and incarnation")
        expected={k:dict(rows)for k,rows in self.old.items()}
        for k,token in((1,self.source),(2,self.storage),(3,self.version)):expected[k].pop(token)
        if active:
            srow=list(self.srow);srow[5]=len(active);expected[2][self.storage]=tuple(srow)
        for name,token,index,version,value in(
            ("root",self.source,self.root,self.version,root_version),
            ("alias",self.alias,self.index,self.alias_version,alias_version)):
            if name not in active:continue
            expected[1][token]=(token>>32,1,self.storage,version,0,4,index,0)
            if version in expected[3]:
                row=list(expected[3][version]);require(row[2]==value,"shared Version expected value agrees");row[3]+=1
            else:row=[version>>32,1,value,1,0,0,0,0]
            expected[3][version]=tuple(row)
        pages=set()
        for page in range((memory.q(8)+255)//256):
            address=memory.q(4096+page*8);buffer=memory.q(6144+page*8)
            require(address>>63==1,"complete actual descriptor page")
            storage=memory.row(6,buffer)[2];pages.add(storage)
            srow=(storage>>32,1,address&((1<<63)-1),172032,172032,1,1,0)
            brow=(buffer>>32,1,storage,1,0,0,0,0)
            if storage in expected[2]:require(expected[2][storage]==srow,"preexisting page Storage unchanged")
            if buffer in expected[6]:require(expected[6][buffer]==brow,"preexisting page Buffer unchanged")
            expected[2][storage],expected[6][buffer]=srow,brow
        for kind in range(1,9):
            require(view_native.live_rows(memory,kind)==expected[kind],"whole actual live owner table "+str(kind))
        for storage,row in self.old[2].items():
            if storage in pages or storage==self.storage:continue
            before=self.raw[self.memory.start+row[2]:self.memory.start+row[2]+row[4]]
            current=raw[memory.start+row[2]:memory.start+row[2]+row[4]]
            require(current==before,"complete allocated bytes of every unrelated Storage unchanged")
        if active:
            at=memory.start+self.srow[2];before_at=self.memory.start+self.srow[2]
            require(raw[at:at+4]==expected_bytes and len(expected_bytes)==4,"all actual shared logical and Storage bits equal fixed Torch")
            require(raw[at+4:at+16]==self.raw[before_at+4:before_at+16],"all twelve allocated padding bytes preserved")
        return dict(all84_source_and_alias_words=True,all8_live_tables=True,all_unrelated_allocated_bytes=True,
            source_live=root_live,alias_live=alias_live,shared_storage=True,shared_version=self.kind=="detach",
            root_version=root_version,alias_version=alias_version,complete_original_owner_predicates_executed=True)
