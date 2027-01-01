# Same-group repeated-parameter Adam and AdamW: fixed8 cohort

This new cohort exercises one parameter appearing two or three times in the same optimizer group. Four F32 cases and four F64 cases cover Adam,AdamW,AMSGrad,ranks5/64 and strided parameter/gradient storage. The numerical inputs and options are exact selections from the already frozen F32 and F64 plans. The new axis is parameter multiplicity.

Each case records the same nine lifecycle stages:initial,two updates,both zero-grad modes,a no-gradient step,new gradient,checkpoint restoration and the restored update. The comparison includes complete parameter and moment bytes,all storage words,versions,leaf/gradient properties,object and storage aliasing,group options,the repeated parameter identities,checkpoint last-occurrence numbering and both upstream constructor warnings.

## Actual reference

The fixed Torch reference ran once in session10382 and completed8 cases /72 stages. Its original supervisor observed exit0,61.093897 child CPU seconds,91.000497 wall seconds,complete stdout/stderr EOF and cleanup. The original90 CPU /120 alarm /150 outer /2GiB limits remain unchanged. The complete reference REPORT was read and pinned as1,237,672 bytes /SHA256 `5ff5c908f3cf40a5915ea01b8733bf0d7b287fd8c8b009091021ba0b4f51a11e`.

The executor went offline before the full reference REPORT and raw streams were transported to Git. This directory preserves the exact already frozen plan,reference worker,full control relation and request plus the actual executor's returned terminal observation. Full original byte custody remains pending;the terminal observation does not replace the missing original files.

## Prepared native comparison

The native worker derives from the successful fixed F64 native20 worker. Its new plan/reference identities and cohort population are explicit. It creates the repeated public parameters,captures warnings and checks all nine full reference observations. Native trace checks retain every request/response and public53 association;mode5 state binding counts reflect the actual parameter occurrences. The complete original parser,process helpers,resource bounds and numerical comparison functions remain unchanged.

The cloud preparation proves the complete forward and reverse text relation and all eight unchanged complete top-level functions. It does not claim a Python AST execution or native application execution. The failed local preparer write occurred before any native request was issued. No executable request has been published. Original runtime8b83,image66380775 and clientc6e85cb5 are the intended fixed candidate.

The next execution requires the original reference REPORT and its full custody,Python syntax/control validation and a newly frozen request. It must preserve the declared90/120/150/2GiB bounds. A finite cohort result will not close universal Adam or full PyTorch acceptance.
