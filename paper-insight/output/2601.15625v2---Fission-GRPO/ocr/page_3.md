<div style="text-align: center;"><img src="imgs/img_in_image_box_150_143_1048_547.jpg" alt="Image" width="75%" /></div>


<div style="text-align: center;">Core Fission Mechanism: 2 Errors (Stage 2) →2 Corrective Samples →2 x 4 = 8 New Rollouts (Stage 3)</div>


<div style="text-align: center;">Figure 2: Overview of the FISSION-GRPO Framework. The framework operates in three stages: (1) Standard Exploration, utilizing GRPO to optimize policy  $ \pi_{\theta} $ on the query distribution  $ \mathcal{D} $; (2) Error Identification & Synthesis, where a simulator  $ S_{\phi} $ generates diagnostic feedback for filtered error trajectories; and (3) Fission-based Update, where corrective samples trigger a multiplicative resampling process (factor  $ G' $) to align the policy with recovery paths.</div>


2024) eliminates the value network by estimating baselines from group averages, making it well-suited to tool-calling tasks with binary or scalar rewards (Guo et al., 2025).

However, GRPO's reliance on intra-group variance creates a failure mode: when a sampled group is homogeneously incorrect, reward variance vanishes and gradients become null—a limitation targeted by DAPO (Yu et al., 2025) and NGRPO (Nan et al., 2025). Even when gradients exist, indiscriminate negative feedback can trigger Lazy Likelihood Displacement (LLD) (Deng et al., 2025), suppressing valid reasoning steps merely because they co-occur with failed trajectories.

Existing mitigations—filtering homogeneous batches (DAPO), calibrating advantages (NGRPO), or down-weighting negative gradients (NTHR (Deng et al., 2025))—reshape the loss landscape of negative signals but leave the scarcity of positive guidance during exploration unaddressed. Our approach instead actively constructs recovery trajectories via fission, turning zero-reward errors into dense learning signals.

### 2.2 Robust Tool Use and Error-Driven Synthesis

Research in tool utilization has evolved from single-turn syntactic correctness (Schick et al., 2023; Patil et al., 2024) to reliability across multi-turn workflows (Qin et al., 2023; Yao et al., 2022) and human-level task solving (Wang et al., 2025; Fang et al., 2025b). As tasks grow more complex, recovery from inevitable environment errors (e.g., timeouts, invalid parameters) becomes a defining metric of robustness, as codified in benchmarks like BFCL (Patil et al., 2025) and StableTool-Bench (Guo et al., 2024).



Recent work addresses this via “diagnosis-and-repair” mechanisms (Su et al., 2025; Huang et al., 2025) or training on diverse error scenarios (Vuddanti et al., 2025). Synthetic correction methods, proven in reasoning domains (Pan et al., 2025; Xu et al., 2025), have been adapted to tool use by frameworks like ToolACE (Liu et al., 2024) and LoopTool (Zhang et al., 2025b) to expand training coverage through model-based synthesis.

Yet these methods rely predominantly on offline data construction, creating a temporal mismatch with the policy's evolving on-policy error distribution (Kumar et al., 2024; Zhang et al., 2025b; Fang et al., 2025a; Li et al., 2026). Unlike prior offline synthesis (Pan et al., 2025; Su et al., 2025), our work integrates error simulation directly into the training loop, keeping supervision aligned with current policy limitations.

## 3 Method

We propose FISSION-GRPO, a framework designed to imbue small language models with robust error recovery capabilities. As illustrated in