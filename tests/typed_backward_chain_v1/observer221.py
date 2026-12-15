#!/usr/bin/env python3
"""Complete physical221 chain ownership; unchanged220 gradient decoder is inherited."""
import math,struct
import gradient_observer
from adview_observer import BASE_ZERO_WORDS,VIEW_ZERO_WORDS
from observer import need
MAGIC=0x4849414348323231
class Memory(gradient_observer.Memory):
    def _base_layout(self,token,*,public=None):
        p=self._ad_layout(token);n=p["descriptor"]
        need(all(n[i]==0 for i in BASE_ZERO_WORDS if i not in(45,48,49)),"all unassigned base-only fields zero")
        need(n[53]==n[54]==0 and n[11]<=n[75]<self.q(8)and n[26]==n[11]+n[75],"exact separate immediate edges and all ViewInfo leaf retains")
        need(n[25]!=0 or n[26]!=0,"private leaf has real incoming owners")
        if public is not None:need(n[25]==int(public),"exact public leaf wrapper flag")
        p.update(role="AD-base",graph_incoming=n[11],total_incoming=n[26],viewinfo_incoming=n[75]);return p
    def view(self,token,*,public=None,base_public=None):
        p=self._ad_layout(token);n=p["descriptor"]
        need(all(n[i]==0 for i in VIEW_ZERO_WORDS if i not in(11,26,34)),"all unassigned view/gradient/scratch words zero")
        need(n[25]in(0,1)and n[26]==n[11]and(n[25]or n[26]),"real public or graph-owned intermediate Tensor")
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
