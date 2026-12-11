substantially improving their operational value. As training progresses, these additions shift toward more actionable structures, such as failure-handling logic and conditional branches that specify when to deviate from the default workflow. This suggests that RL gradually steers the curator from superficial enrichment toward execution-oriented skill refinement. Figure 5(b) further shows that evolution occurs not only within individual skills, but also in the global organization of the repository. Early repositories are dominated by narrow, task-specific skills, whereas later repositories contain a more diverse set of meta-strategy skills covering verification, fallback planning, system search, and strategy adjustment. This indicates that the learned curator does not merely accumulate skills, but progressively expands the repository's strategic space, shifting it from isolated task-local procedures toward more compositional cross-task control knowledge.

Attribution of Skill Usage. To better understand whether the gains of SKILLOS come from the evolved skills, we analyze how skills are used during evaluation. We consider 4 complementary metrics: (i) skill usage rate, the fraction of examples where the agent invokes at least one skill; (ii) successful skill usage rate, the success rate among examples that use skills; (iii) skill coverage, the fraction of the skill collection that are actually used; and (iv) the average number of skills used per example, which measures the degree of skill reliance. Figure 6 reports results on ALF-World. Compared with the baseline, SKILLOS invokes skills on all evaluation examples and achieves a higher



<div style="text-align: center;"><img src="imgs/img_in_chart_box_686_466_1066_703.jpg" alt="Image" width="31%" /></div>


<div style="text-align: center;">Figure 6 | Comparison of skill utilization statistics on ALFWorld.</div>


success rate, indicating that the evolved skills contribute directly to task solving. Also, a larger fraction of the skill curated by SKILLOS is used, showing that RL training improves the overall utility of the curated SKILLREPO. Meanwhile, SKILLOS uses fewer skills per example, suggesting that gains come from more precise skill selection rather than more skill context.

### 6. Conclusion

We presented SkillOS, an RL training recipe for learning skill curation in self-evolving agents. By decoupling the skill curator from the agent executor, SkillOS enables modular skill curation without retraining the underlying executor. Through grouped task streams and executor-grounded rewards, SkillOS optimizes curation decisions by their downstream impact on future tasks. Across diverse benchmarks and LLM backbones, SkillOS consistently improves both performance and efficiency. Further analyses show that trained skill curation can outperform frontier models' zero-shot curation ability and generalize across settings, highlighting modular, trained skill curation as a practical path toward agents that self-evolve from experience.

### 7. Acknowledgments

We thank Zilin Xiao, I-Hung Hsu, Zexue He, and members from Google Cloud AI Research for their valuable feedback during the preparation of the paper. Siru was supported by the Molecule Maker Lab Institute: An AI Research Institutes program supported by NSF under Award No. 2019897.

## References

S. Alzubi, N. Provenzano, J. Bingham, W. Chen, and T. Vu. Evoskill: Automated skill discovery for multi-agent systems, 2026. URL https://arxiv.org/abs/2603.02766.