<div style="text-align: center;"><img src="imgs/img_in_chart_box_146_146_573_407.jpg" alt="Image" width="35%" /></div>


<div style="text-align: center;">Figure 4: Multi-turn performance across different correction trigger intervals (N) on BFCL v4 Multi-Turn.</div>



<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>N</td><td style='text-align: center; word-wrap: break-word;'>Method</td><td style='text-align: center; word-wrap: break-word;'>Avg.</td><td style='text-align: center; word-wrap: break-word;'>Base</td><td style='text-align: center; word-wrap: break-word;'>M.F</td><td style='text-align: center; word-wrap: break-word;'>M.P</td><td style='text-align: center; word-wrap: break-word;'>Long</td></tr><tr><td rowspan="2">3</td><td style='text-align: center; word-wrap: break-word;'>GRPO (432 upd.)</td><td style='text-align: center; word-wrap: break-word;'>41.75</td><td style='text-align: center; word-wrap: break-word;'>56.50</td><td style='text-align: center; word-wrap: break-word;'>40.00</td><td style='text-align: center; word-wrap: break-word;'>29.50</td><td style='text-align: center; word-wrap: break-word;'>41.00</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Fission (432 upd.)</td><td style='text-align: center; word-wrap: break-word;'>46.75</td><td style='text-align: center; word-wrap: break-word;'>57.50</td><td style='text-align: center; word-wrap: break-word;'>43.50</td><td style='text-align: center; word-wrap: break-word;'>38.00</td><td style='text-align: center; word-wrap: break-word;'>48.00</td></tr><tr><td rowspan="2">6</td><td style='text-align: center; word-wrap: break-word;'>GRPO (312 upd.)</td><td style='text-align: center; word-wrap: break-word;'>43.75</td><td style='text-align: center; word-wrap: break-word;'>53.00</td><td style='text-align: center; word-wrap: break-word;'>44.00</td><td style='text-align: center; word-wrap: break-word;'>31.50</td><td style='text-align: center; word-wrap: break-word;'>46.50</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>Fission (312 upd.)</td><td style='text-align: center; word-wrap: break-word;'>46.12</td><td style='text-align: center; word-wrap: break-word;'>53.00</td><td style='text-align: center; word-wrap: break-word;'>48.50</td><td style='text-align: center; word-wrap: break-word;'>36.00</td><td style='text-align: center; word-wrap: break-word;'>47.00</td></tr></table>

<div style="text-align: center;">Table 4: Compute-matched comparison on BFCL v4 Multi-Turn (Qwen3-8B). Both methods use identical total update steps.</div>


reaction updates to occur at most once every N global steps; we fix the training budget to 234 standard updates and vary only N, using a LIFO strategy to prioritize the most recent errors. Figure 4 shows that performance remains stable for small-to-moderate N but degrades noticeably as corrections become sparse. The drop is most pronounced on Miss Param and Long Context, indicating that parameter-level errors and long-context interactions particularly benefit from timely correction. This stability over a range of N values highlights a practical trade-off: correction does not need to be extremely frequent to remain effective, but overly sparse schedules allow error patterns to accumulate unchecked.

Compute-Matched Comparison. To verify that fission gains reflect more effective budget allocation rather than additional compute, we set  $ G' = G $ so that each fission update has the same cost as a standard GRPO update, then compare both methods at the same total number of update steps under two trigger settings.

As shown in Table 4, FISSION-GRPO consistently outperforms GRPO under matched compute, with gains concentrated on Miss Param (+8.50 / +4.50) and Miss Func (+3.50 / +4.50)—precisely the error-recovery-heavy subsets. This confirms that fission reallocates the training budget toward the policy's failure modes rather than simply inflating compute. Representative training curves for GRPO and FISSION-GRPO are provided in Appendix B; both exhibit stable reward dynamics with no evidence of collapse or divergence.



### 4.7 Case Study: Error Recovery Behaviors

To qualitatively illustrate the robustness improvements, we compare three Qwen3-8B variants (Base, GRPO, FISSION-GRPO) on a representative multiturn file manipulation task (from BFCL v4 MultiTurn Base) requiring state tracking across directory changes and file moves (full logs in Appendix D).

We observe three distinct error-recovery patterns. The Base model exhibits collapse: it fails to update internal state after partial command success, entering repetitive invalid returns until conversation breakdown. GRPO shows hallucination: it recognizes errors but lacks grounding—when a file path becomes invalid, it invents non-existent parameters (e.g., a path argument for ls) rather than verifying the actual state. In contrast, FISSION-GRPO demonstrates active diagnosis: it employs a diagnose-then-correct strategy, deploying verification tools (e.g., find) to resolve state uncertainty before reattempting the task. This comparison shows that FISSION-GRPO transforms error signals into active diagnostic capabilities rather than brittle heuristics.

## 5 Conclusion

We presented FISSION-GRPO, a framework that transforms execution errors into on-policy corrective supervision for multi-turn tool use. By intercepting failures, augmenting them with simulated feedback, and resampling recovery attempts, our approach enables smaller models to learn robust self-correction rather than collapsing into repetitive loops. On BFCL v4 Multi-Turn, FISSION-GRPO improves Qwen3-8B by 5.7% in error recovery and 4.0% in overall accuracy, while also showing consistent gains on TAU-Bench and TAU2-Bench. More broadly, the fission paradigm may extend to other iterative refinement domains such as code debugging and mathematical reasoning.

## Limitations

Our work has several limitations that suggest directions for future research.

Evaluation Scope. We evaluate FISSION-GRPO on the BFCL v4 Multi-Turn benchmark and TAU-