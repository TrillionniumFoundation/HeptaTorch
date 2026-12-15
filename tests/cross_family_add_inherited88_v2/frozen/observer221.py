#!/usr/bin/env python3
"""Complete physical221 chain ownership; unchanged220 gradient decoder is inherited."""
import math,struct,hashlib,inspect
from pathlib import Path
import gradient_observer
from adview_observer import BASE_ZERO_WORDS,VIEW_ZERO_WORDS
from observer import need,TAG
MAGIC=0x4849414348323231
class Memory(gradient_observer.Memory):
    def _base_layout(self,token,*,public=None):
        p=self._ad_layout(token);n=p["descriptor"]
        need(all(n[i]==0 for i in BASE_ZERO_WORDS if i not in(45,48,49)),"all unassigned base-only fields zero")
        need(n[53]==n[54]==0 and n[11]<=n[75]<self.q(8)and n[26]==n[11]+n[75],"exact separate immediate edges and all ViewInfo leaf retains")
        need(n[25]!=0 or n[26]!=0,"private leaf has real incoming owners")
        if public is not None:need(n[25]==int(public),"exact public leaf wrapper flag")
        p.update(role="AD-base",graph_incoming=n[11],total_incoming=n[26],viewinfo_incoming=n[75]);return p
    def gradient(self,token,*,public=None):
        seen=self._gradient_layout(token);node=self.node(seen["node"]);row=self.row(1,token)
        allowed={0,1,2,8,12,13,14,15,16,17,24,25,26,27,28,30,38,40,50,72}
        need(all(node[i]==0 for i in range(84)if i not in allowed),"every unassigned gradient descriptor word is zero")
        need(5<=seen["rank"]<=64 and seen["dtype"]in(5,6)and seen["width"]==2 and 0<seen["numel"]<=262144,"bounded typed gradient shape")
        need(node[8]==seen["node"]and node[40]!=0 and node[26]==node[50]and node[50]in(0,1),"real gradient root/incarnation and exact binding retain count")
        need(node[25]!=0 or node[50]==1,"private gradient is actually owned by leaf binding")
        if public is not None:need(node[25]==int(public),"exact gradient wrapper lifetime")
        stride=1
        for size,step in zip(reversed(seen["shape"]),reversed(seen["strides"])):
            need((step==stride if size!=1 else 0<step<(1<<63)),"complete positive contiguous gradient stride vector");stride*=size
        need(seen["offset"]==0 and seen["storage_bytes"]==2*seen["numel"],"exact raw16 gradient allocation")
        storage,_=self.storage(node[27]);version=self.row(3,node[28])
        need(row[2:5]==(node[27],node[28],0)and node[2]==TAG+storage[2]and version[3]>0,"full Tensor/Storage/Version/pointer binding")
        seen.update(role="typed-gradient",public_count=node[25],gradient_references=node[50],total_incoming=node[26],descriptor=list(node))
        return seen

    def view(self,token,*,public=None,base_public=None):
        p=self._ad_layout(token);n=p["descriptor"]
        need(all(n[i]==0 for i in VIEW_ZERO_WORDS if i not in(26,34)),"all unassigned view/gradient/scratch words zero")
        need(n[25]in(0,1)and n[11]==0 and(n[25]or n[26]),"real public or graph-owned intermediate Tensor")
        if public is not None:need(n[25]==int(public),"exact public intermediate wrapper flag")
        need(n[5]==44 and n[9]==n[51]==n[83]==1,"real immediate op44 edge and independently retained ViewInfo")
        hold=self.row(6,n[34]);storage,raw=self.storage(hold[2])
        need(hold[3:]==(1,0,0,0,0)and storage[3]==64 and storage[5:8]==(1,1,0),"private64-byte graph Hold with one owned Storage")
        words=struct.unpack("<8Q",raw);parent=self.node(n[6]);leaf=self.node(n[80])
        need(words==(MAGIC,1,p["node"],p["incarnation"],n[6],parent[40],words[6],n[80])and 1<=words[6]<=64,"all8 complete tagged metadata words")
        need(parent[40]<p["incarnation"]and parent[26]>0 and parent[30]==parent[38]==1,"actual older retained immediate parent descriptor")
        need(n[81]==leaf[40]and leaf[40]<p["incarnation"]and leaf[5]==0,"complete ultimate leaf incarnation")
        base=self.base(leaf[24],public=base_public)
        need(n[80]==base["node"]and n[83]==1 and base["viewinfo_incoming"]>0,"actual leaf ViewInfo ownership")
        need((p["dtype"],p["storage"],p["version_handle"])==(base["dtype"],base["storage"],base["version_handle"]),"every view shares the actual leaf Storage and Version")
        need(0<=n[82]<=p["version"],"nonfuture saved Version")
        p.update(role="AD-chain-view",base_node=base["node"],base_token=base["token"],base_incarnation=base["incarnation"],
            attr_version=n[82],graph_parent=n[6],graph_edge_live=n[9],viewinfo_live=n[83],
            graph_incoming=n[11],total_incoming=n[26],chain_hold=n[34],chain_storage=hold[2],chain_words=list(words),depth=words[6])
        return p

# The original220 decoder remains a complete unmodified producer file.
# Only this new221 subclass admits positive noncanonical singleton strides;
# every actual output still has to equal all17 fresh reference fields exactly.
def gradient_decoder_admission():
    raw=Path(gradient_observer.__file__).read_bytes()
    need(len(raw)==6923 and hashlib.sha1(b"blob "+str(len(raw)).encode()+bytes([0])+raw).hexdigest()=="e8d140ead052bb3874ec9e15f94d8e265b1fd281","whole frozen original220 gradient decoder")
    old=inspect.getsource(gradient_observer.Memory.gradient)
    new=inspect.getsource(Memory.gradient)
    before="need(step==stride,\"complete contiguous gradient stride vector\")"
    after="need((step==stride if size!=1 else 0<step<(1<<63)),\"complete positive contiguous gradient stride vector\")"
    need(old.count(before)==new.count(after)==1,"one declared exact gradient-layout predicate extension")
    need(new.replace(after,before)==old,"entire original gradient method inverse; every other ownership predicate unchanged")
    return dict(original_decoder_sha256=hashlib.sha256(raw).hexdigest(),original_method_sha256=hashlib.sha256(old.encode()).hexdigest(),current_method_sha256=hashlib.sha256(new.encode()).hexdigest(),complete_method_inverse=True,exact_full17_reference_comparison_required=True)
GRADIENT_DECODER_ADMISSION=gradient_decoder_admission()
