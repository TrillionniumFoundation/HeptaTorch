#!/usr/bin/env python3
"""Declare independent Torch inputs; this module contains no optimizer arithmetic."""
import copy
PROFILES=(
 dict(name="f32_n3",numel=3,variant=0,mixed=False,near_one=False),
 dict(name="f32_n15",numel=15,variant=1,mixed=False,near_one=False),
 dict(name="f32_n16",numel=16,variant=2,mixed=False,near_one=False),
 dict(name="f32_n17",numel=17,variant=3,mixed=False,near_one=False),
 dict(name="mixed_n17",numel=17,variant=2,mixed=True,near_one=False),
 dict(name="nearone_n17",numel=17,variant=3,mixed=False,near_one=True),
)
PARAMETER0=[1.0,-2.0,0.5,-0.25,0.1,-0.3,1.25,-1.125,0.7,-0.9,0.375,2.25,-0.3125,0.5625,-1.125,1.875,-2.625]
GRADIENT0={
 1:[0.125,-0.25,0.5,-1.0,0.3,-0.7,0.0625,-0.375,1.125,-0.875,0.1875,-0.5625,0.6875,-0.4375,0.9375,-1.0625,0.8125],
 2:[-0.0625,0.125,-0.25,0.5,-0.1,0.9,-0.1875,0.3125,-0.4375,0.5625,-0.6875,0.8125,-0.9375,1.0625,-1.1875,1.3125,-1.4375],
 6:[0.25,-0.125,0.0625,-0.5,0.2,-0.6,0.375,-0.625,0.875,-1.125,1.375,-1.625,1.875,-2.125,2.375,-2.625,2.875],
}
def changed_fields(before,after,path=""):
 if type(before) is dict and type(after) is dict and set(before)==set(after):
  rows=[]
  for key in sorted(before):rows.extend(changed_fields(before[key],after[key],path+"/"+key))
  return rows
 if type(before) is list and type(after) is list and len(before)==len(after):
  rows=[]
  for i,(old,new) in enumerate(zip(before,after,strict=True)):rows.extend(changed_fields(old,new,path+"/"+str(i)))
  return rows
 return [] if before==after else [dict(path=path,before=before,after=after)]
def build(original):
 plan=copy.deepcopy(original)
 plan.update(schema="heptatorch.adam-wide-f32.public48-plan.v1",parameter_dtype="explicit_per_parameter_f32_or_f64",protocol="HTOPT066",option_word_format="binary64_first_five_then_amsgrad_maximize_reserved",expected_case_count=48,expected_cycle_count=384,expected_snapshot_count=9312)
 plan["cases"]=[];mapping=[]
 for algorithm in (1,2):
  for amsgrad in (False,True):
   for maximize in (False,True):
    for profile in PROFILES:
     source_index=(algorithm-1)*8+int(amsgrad)*4+profile["variant"]
     old=original["cases"][source_index];case=copy.deepcopy(old)
     case["name"]=("adam" if algorithm==1 else "adamw")+("_amsgrad" if amsgrad else "_ordinary")+("_maximize" if maximize else "_minimize")+"_"+profile["name"]
     case["defaults"]=dict(lr=0.013,beta1=(1.0-2.0**-28 if profile["near_one"] else 0.9),beta2=(1.0-2.0**-30 if profile["near_one"] else 0.999),eps=1e-8,weight_decay=0.01,amsgrad=amsgrad,maximize=maximize)
     case["initial_groups"][1]["overrides"]=dict(lr=0.007,beta1=0.87,beta2=0.997,eps=3e-9,weight_decay=0.025,maximize=not maximize)
     case["cycles"][5]["add_groups"][0]["overrides"]=dict(lr=0.021,beta1=0.83,beta2=0.991,eps=2e-8,weight_decay=0.015)
     for parameter in case["parameters"]:parameter["dtype"]=0
     if profile["mixed"]:case["parameters"][1]["dtype"]=4
     n=profile["numel"];case["parameters"][0]["shape"]=[n];case["parameters"][0]["values"]=PARAMETER0[:n]
     for cycle,values in GRADIENT0.items():case["cycles"][cycle]["gradients"][0]=values[:n]
     mapping.append(dict(case_index=len(plan["cases"]),basis_case_index=source_index,profile=copy.deepcopy(profile),changed_fields=changed_fields(old,case)))
     plan["cases"].append(case)
 return plan,mapping
