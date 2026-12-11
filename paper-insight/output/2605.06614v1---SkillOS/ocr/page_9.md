<div style="text-align: center;"><img src="imgs/img_in_chart_box_144_164_443_368.jpg" alt="Image" width="25%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_459_165_744_368.jpg" alt="Image" width="23%" /></div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_759_167_1044_367.jpg" alt="Image" width="23%" /></div>


<div style="text-align: center;">Figure 3 | Cross-task generalization results of SKILLOS with (a) Qwen3-8B, (b) Qwen3-32B, and (c) Gemini-2.5-Pro as frozen executors. We plot relative improvement with baselines from least to most.</div>


as action ordering, exploration strategies, recovery behaviors, and environment-specific constraints, which can be repeatedly composed and refined across task streams. Reasoning tasks also benefit from skill curation, but their reusable knowledge often appears at a more abstract level, such as decomposition heuristics, constraint formulation, or verification patterns, rather than as directly reusable action procedures. As a result, SKILLOS still improves reasoning performance, while the gains are typically smaller than those observed on agentic benchmarks. We provide a case study demonstrating skills curated for different tasks in Figure 17.

#### 4.3. Generalization of SKILLOS

SKILLOS is transferable and remains effective for different agent executors. During training, we use Qwen3-8B as the executor. To test whether SKILLOS brings improvement for executors that are not seen in training, we pair the trained skill curator with different executors. As shown in Table 1 and 2, SKILLOS consistently improves a wide range of frozen executors across benchmarks, from open-source models (Qwen3-8B, Qwen3-32B) to frontier models (Gemini-2.5-Pro). On ALFWorld, it lifts the average success rate of Qwen3-8B from 47.9 to 61.2 and Gemini-2.5-Pro from 66.4 to 80.2, demonstrating compatibility with executors of varying capacity. Notably, using Gemini-2.5-Pro directly as the curator (SKILLOS-gemini) underperforms our trained curator, especially when paired with the smaller Qwen3-8B executor. This highlights a curator-executor mismatch: stronger reasoning ability alone does not guarantee effective skill curation, as frontier-generated skills may be misaligned with the executor's capacity or usage patterns. By contrast, SKILLOS learns executor-grounded curation behaviors through RL, producing skills that better match the downstream agent.

SKILLOS delivers consistent performance improvement when generalized to different task domains. Figure 3 shows that the skill curator learned by SKILLOS transfers well across different tasks. While training and testing on the same task often gives the strongest gain, most off-diagonal entries still bring performance improvement over baselines, indicating that SKILLOS captures reusable skills beyond task-specific heuristics. Specifically, skill curator  $ \pi_{s} $ learned from reasoning tasks transfer particularly well to the two agentic tasks, likely because they contain more abstract and high-level strategies, such as decomposition, verification, and adaptive planning, which are broadly useful across settings. In contrast, skills learned from WebShop or ALFWorld are more tied to environment-specific knowledge, making them less transferable across tasks.

### 5. Analysis

Beyond performance, we analyze why SKILLOS works, focusing on design choices, evolution of curator's behaviors and contents in SKILLREPO, and the role of curated skills in task success. Additional analyses are included in Appendix C.