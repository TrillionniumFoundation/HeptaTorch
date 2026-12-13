"""Add only two detach dispatches around the entire frozen Half239 wrapper."""
import types
def need(v,m):
 if not v:raise ValueError('Half239 explicit detach overlay: '+m)
def closure(f):
 return dict(zip(f.__code__.co_freevars,(c.cell_contents for c in f.__closure__ or ())))
class DenseHalfOverlay:
 def __init__(self,previous,dense,terminal):
  self.previous,self.dense,self.terminal=previous,dense,terminal
 def __getattr__(self,name):return getattr(self.previous,name)
 def wrap_entry(self,original_entry):
  execute=self.previous.wrap_entry(original_entry);outer=closure(execute)
  need(set(outer)=={'accepted','cloned','old','previous','self'}and outer['self']is self.previous
       and outer['previous']is self.previous.previous,'whole unchanged six-successor wrapper closure')
  old=outer['old'];required={'accepted_mul','accepted_neg','accepted_addsub','accepted_fe','accepted_div','cloned','self'}
  need(set(old)==required and old['self']is outer['previous'],'whole unchanged88-successor wrapper closure')
  need(outer['cloned'].__code__ is original_entry.__code__ and not outer['accepted']
       and all(not old[k]for k in required if k.startswith('accepted_')),'original239 code and all old logs fresh')
  cloned,accepted=self.dense.prepare_entry(outer['cloned'])
  need(cloned.__code__ is original_entry.__code__ and accepted is self.dense.accepted,
       'original239 full recipe with only declared label-delegating hook')
  def run(driver):
   return self.terminal.dense_terminal(driver,cloned,outer['previous'],self.previous,
    old['accepted_mul'],old['accepted_neg'],old['accepted_addsub'],old['accepted_fe'],
    old['accepted_div'],outer['accepted'],self.dense)
  return run
