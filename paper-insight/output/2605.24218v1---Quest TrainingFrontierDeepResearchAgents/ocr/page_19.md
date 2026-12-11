summarization data from benchmark evaluations. This results in a final set of 300K context summarization instances.

Relevant Information Extraction. The relevant information extraction data is obtained from our Visit Tool cache, which stores the raw HTML content of all visited webpages, along with their corresponding extraction goals and extracted content. Initially, this cache contains 4 million raw triplets of the form (raw HTML content, goal, extracted content). To improve training efficiency and reduce redundancy, we filter repetitive instances, such as cases where multiple similar extraction goals correspond to the same webpage. Specifically, we remove redundant instances by grouping entries from the same webpage and filtering similar extraction goals using Jaccard similarity with a threshold of 0.1.

### A.4 Supervised Fine-tuning

For rejection sampling, we roll out each task five times. For reflection-based retry, we roll out each failed trajectory three additional times. All the maximum tool calls are set to 100 turns. And the context threshold is set to 16K.

### A.5 Reinforcement Learning

Tasks that cannot be successfully completed by  $ G_{traj} $ in any rollout are reserved for reinforcement learning, resulting in 864 objective RL tasks. For open-ended tasks, we manually split the data into SFT and RL sets.

## B Session-level Training

Memory Efficiency. Treating an entire trajectory as a single training sequence requires the full context to reside in GPU memory simultaneously, which is infeasible for long-horizon trajectories. Decomposing trajectories into shorter sessions substantially reduces peak memory usage, allowing training to scale to longer trajectories without being limited by GPU memory. In practice, this allows us to train on trajectories exceeding 200K tokens using only 16 H100 GPUs, which would be infeasible under standard trajectory-level training.

Unbounded Context Extrapolation at Inference Time. Session-level training exposes the model to variable-length inputs under a structured decomposition, effectively decoupling per-session training context length from overall trajectory length. Combined with our context management mechanism, this enables the agent to extrapolate to arbitrarily long research sessions at inference time, far beyond the context lengths seen during training and even beyond the model's native context window. For example, although QUEST is trained on trajectories of at most 100 turns, it is able to generalize to interactions of more than 200 turns at inference time.

## C Context Management

### C.1 Why Context Condenser instead of Discard-All or Keep-Last-N

A natural alternative to a structured context condenser is to simply discard old context once the window fills, either by clearing everything (discard-all) or by retaining only the most recent N turns (keep-last-N) (GLM-5-Team et al., 2026). While simple to implement, both strategies suffer from a fundamental limitation: they treat all historical information as equally disposable, with no mechanism to distinguish verified facts from speculative claims, or completed sub-goals from pending ones.

Discard-all resets the agent's epistemic state entirely, forcing it to rediscover facts it has already verified and revisit sources it has already read. Keep-last-N mitigates this to some extent by preserving recent context, but remains blind to information that falls outside the retention window, even if that information is critical to the task. In both cases, the agent loses not just raw content, but structured knowledge about what it knows, what it doubts, and what it still needs to find.