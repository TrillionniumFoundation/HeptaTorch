#!/usr/bin/env python3
"""Public graph observations only; no numerical tensor computation."""
def snapshot(output,inputs,leaves):
 node=output.grad_fn
 if node is None:
  return dict(root=None,arity=0,edges=[],same_parent=[],root_wrapper_reused=output.grad_fn is None),[]
 input_nodes=[x.grad_fn for x in inputs]
 pairs=node.next_functions
 parents=[x[0]for x in pairs]
 rows=[]
 for parent,input_nr in pairs:
  if parent is None:
   rows.append(dict(parent=None,input_nr=input_nr,variable_leaf_matches=None,input_node_matches=[False]*len(inputs)))
  else:
   variable=parent.variable if type(parent).__name__=='AccumulateGrad'else None
   rows.append(dict(parent=dict(type=type(parent).__name__,name=parent.name()),input_nr=input_nr,variable_leaf_matches=None if variable is None else[variable is x for x in leaves],input_node_matches=[parent is x for x in input_nodes]))
 observation=dict(root=dict(type=type(node).__name__,name=node.name()),arity=len(pairs),edges=rows,same_parent=[[a is not None and a is b for b in parents]for a in parents],root_wrapper_reused=output.grad_fn is node)
 return observation,[node]+[x for x in input_nodes+parents if x is not None]
