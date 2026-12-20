# Actual main3777 autograd run 50575879141

The official job 156058074818 failed at step 50 while the supervising reader checked the pinned Torch process stderr. Its original complete log is preserved once, together with complete run, job and artifact metadata.

The log records a PyTorch UserWarning at reference.py line 187 when the observer reads the gradient of a non-leaf tensor. The worker subsequently prints PASS_FINITE_PUBLIC_AUTOGRAD_PINNED_REFERENCE. The supervising reader rejects the nonempty stderr with `ValueError: clean actual reference process stderr`. The final join step is skipped, so the whole frontend run remains failed.

Official steps 46 and 47 for the native autograd execution and complete reader succeeded. This observation is not an independent read of their full archived numeric reports and does not turn the failed overall run into a pass. The two artifact inventories are preserved; neither original ZIP was downloaded in this capture.

The repair must address the observer's intentional non-leaf gradient access while retaining the strict stderr check, all fixture observations, and the numerical and lifecycle gates. The original failure and warning remain part of the source history.
