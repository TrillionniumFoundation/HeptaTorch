# True F64 parameter and moment candidate

This package is a focused source candidate over the complete actual 7313 runtime
11900931 / 3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc.
It adds eight private HIA functions and changes eight complete integration bodies.
The complete original bodies and every exact inverse are retained.

Adam/AdamW/AMSGrad parameter admission accepts the existing real dtype4 route.
Moment creation and gradient zeroing select the current F64 implementations.
The original F32 element arithmetic survives unchanged behind a whole dispatcher
alias. Step creation still follows the actual default scalar dtype at lazy
initialization; moment dtype follows its parameter independently.

The new element functions use current production binary64 arithmetic and
RMSprop F64 addressing and layout helpers. The initial adapter reads the
unchanged F32 option/config words and widens them; it does not implement or
qualify arbitrary Python binary64 hyperparameter transport or nonexact bias
powers. The first planned numerical matrix uses exactly representable dyadic
hyperparameters, finite dense dtype4 parameters, and the original default-step
transitions. The original16 F32 matrix must also pass unchanged on any new image.

check_source.py restores the complete original root snapshot, checks all 3700
index entries and 76 selected bodies, reproduces every focused output, applies
the unchanged native source/SSA/envelope checkers to the complete focused
module, checks direct callee signatures against actual whole function bodies,
and replays corruption controls. It does not reconstruct the full aggregate,
rerun the seventeen ancestor gates, compile HIA, execute Torch, or grant
numerical qualification. Those are explicit subsequent stages.

Run with Python -I -S -B check_source.py --output /new/report.json.
The output must be outside this closed source package. All source modes are0644.
