Both tasks require no additional data collection. The relevant information extraction targets are derived directly from the output of the visit tool from trajectories in Section 4.1, and the context summarization targets are produced by  $ G_{cond} $ throughout the pipeline, making MT a natural byproduct of the overall framework rather than an annotation effort. For more details, please refer to Appendix A.3.

### 4.3 Supervised Fine-Tuning

Following MT, the SFT stage trains the model on trajectories from Section 4.1 using the next-token prediction objective. Given a full training trajectory, we first transform it into multiple session-level training instances for efficient optimization. We define a session as a contiguous segment of interaction between two consecutive context condensation events. Concretely, each session contains all tokens from the current working context after the previous context condenser is applied, up to (but not including) the next condensation step. Thus, each completed trajectory is divided into multiple sessions, depending on how many times the context condenser is triggered. This design aligns the training unit with the agent's effective working context during inference. We provide more discussion about the advantages of session-level training in Appendix B.

### 4.4 Reinforcement Learning

In the RL stage, we use GRPO-style outcome-based reinforcement tuning (Guo et al., 2025). The reward function combines the rubric-tree reward with the fact-checking reward defined below. We follow the same session-level training strategy as in the SFT stage.

Rubric-tree Rewards. The rubric-tree reward  $ s_{rubric} $ of an agent's response is derived from the evaluation score calculated by the query-specific evaluation protocol. For objective tasks, we directly use this score as  $ s_{rubric} $. For open-ended tasks, the protocol produces a raw pairwise score comparing the agent response with a reference response, which we calibrate into ordered discrete reward levels by mapping higher pairwise scores to larger rewards. In our implementation, pairwise scores above 0.5 are assigned  $ s_{rubric} = 1.0 $; scores in [0.475, 0.5), [0.45, 0.475), and [0.425, 0.45] are assigned 0.75, 0.5, and 0.25, respectively; and scores below 0.425 are assigned 0. This preserves the relative ordering of responses while making the reward signal more separable and less sensitive to small score fluctuations.

Fact-checking Rewards. For both objective and open-ended tasks, we add a fact-checking reward  $ s_{fact} $ to encourage the agent to ground its responses in verifiable sources through its inline citations. For each response, we first extract cited fact–URL pairs from the answer, de-duplicate them, retrieve the referenced webpages, and use an LLM-based evaluator (i.e. GPT-5-mini) to label each citation as supported, unsupported, or unknown. We then calculate  $ s_{fact} $ as the fraction of supported citations among citations with determinate labels, i.e., those labeled as either supported or unsupported. The final reward R is calculated by:

 $$ R=0.75\cdot s_{\mathrm{r u b r i c}}+0.25\cdot\min(s_{\mathrm{f a c t}},s_{\mathrm{r u b r i c}}), $$ 

where  $ s_{\text{rubric}} $,  $ s_{\text{fact}} \in [0,1] $. The min operator upper-bounds the fact-checking contribution by the rubric-tree reward. This prevents responses with well-supported citations but poor task completion from receiving inflated rewards, and removes the fact-checking contribution when the underlying content is entirely incorrect.

Reward and Advantage Propagation. For each input prompt, we sample a group of rollouts. For each rollout i, we compute a scalar reward  $ R_{i} $ based on its full response and assign this reward to all sessions derived from the same rollout. The advantage for each rollout is computed by normalizing its reward within the group:

 $$ A_{i}=\frac{R_{i}-\mu_{g}}{\sigma_{g}+\epsilon}, $$ 

where  $ \mu_{g} $ and  $ \sigma_{g} $ are the mean and standard deviation computed over unique rollouts in group g. When the context condenser produces multiple sessions per rollout, these are deduplicated during normalization so that all sessions derived from the same rollout share a single advantage value. We then optimize the policy using the standard GRPO objective (Shao et al., 2024), excluding the KL penalty.