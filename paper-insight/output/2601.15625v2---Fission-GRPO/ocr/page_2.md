ror signals across turns. For such agents to be deployed reliably, especially at smaller scales suitable for low-latency and on-device settings (Belcak et al., 2025; Sharma and Mehta, 2025), they must exhibit robustness—the ability to recover from the execution errors that inevitably arise in dynamic, multi-turn environments (Patil et al., 2025).

This robustness requirement exposes a critical gap. In practice, APIs return errors, parameters become invalid, and system states change unexpectedly; a robust agent must interpret such feedback, diagnose the fault, and self-correct (Yao et al., 2022; Shinn et al., 2023). Yet as shown in Figure 1b, smaller models exhibit a pronounced deficiency in error recovery—the probability of eventual success conditioned on at least one prior execution error. On BFCL v4 Multi-Turn (Patil et al., 2025), Claude Sonnet 4 exceeds 50% recovery while Qwen3-8B averages only around 20%. Figure 1a illustrates the typical failure mode—hallucinated retries that loop until the conversation collapses.

Current approaches fall short of addressing this challenge. Methods based on static synthetic datasets (Liu et al., 2024; Zhang et al., 2025a,b) construct error-correction pairs offline, but the error distribution shifts as the policy improves, making offline error corpora quickly stale—a manifestation of the broader limitation that static, pre-collected data cannot keep pace with an evolving agent (Silver and Sutton, 2025). Meanwhile, reinforcement learning (RL) approaches such as GRPO (Shao et al., 2024) treat errors merely as sparse negative rewards. This signals that something went wrong, but offers no guidance on how to recover: the gradient discourages the failed action without teaching a corrective alternative. When all sampled roll-outs fail, the advantage variance collapses, yielding vanishing gradients that stall learning entirely (Yu et al., 2025; Nan et al., 2025). In essence, existing methods treat errors as outcomes to be avoided rather than experiences to be learned from.

To bridge this gap, we propose FISSION-GRPO, a framework that transforms execution errors into dense, on-policy corrective experience (Figure 2). In Stage 1, we perform standard GRPO exploration, sampling multiple rollouts per query and updating the policy with group-relative advantages. In Stage 2, failed rollouts are intercepted and augmented with diagnostic feedback from a learned Error Simulator, constructing corrective contexts of the form [dialogue; failed call; feedback]. In Stage 3, these contexts trigger a fission update: each error is expanded into  $ G' $ parallel recovery attempts by resampling new rollouts from the augmented context—analogous to nuclear fission, where a single event induces a chain of reactions, generating dense training signals from a single failure.



The Error Simulator is trained via supervised fine-tuning to produce realistic, context-aware diagnostics resembling runtime error traces, with outputs restricted to non-revealing descriptions (e.g., "parameter status expects value OPEN") to prevent target leakage. This closed-loop process continuously focuses learning on the model's current error modes, mitigating the distribution mismatch inherent in static error-correction datasets.

We evaluate FISSION-GRPO on BFCL v4 Multi-Turn, TAU-Bench (Yao et al., 2024), and TAU2-Bench (Barres et al., 2025), with consistent improvements across benchmarks and model scales. Our main contributions are:

• Fission-GRPO Framework. We propose an RL framework that dynamically converts execution errors into corrective training instances. By resampling from augmented error contexts on-policy, our approach maintains alignment with the model's evolving error distribution.

• Learned Error Simulator. We develop a fine-tuned error simulator that generates realistic diagnostic feedback without target leakage, enabling effective recovery training without live API interactions. Cross-domain evaluations on unseen tool schemas and human evaluation (96% non-leakage; Cohen's  $ \kappa = 0.71 $) confirm its reliability and generalizability.

• Empirical Validation. FISSION-GRPO achieves state-of-the-art performance on BFCL v4 Multi-Turn across the Qwen3 model family (1.7B, 4B, and 8B). For Qwen3-8B, it improves error recovery by 5.7% absolute and overall accuracy by 4.0% (42.75% → 46.75%). The method further generalizes to TAU-Bench and TAU2-Bench with entirely different tool ecosystems, achieving leading results across most settings with gains up to +17.4% on TAU1 Retail.

## 2 Related Work

### 2.1 RL for Tool Use

RL has become the standard for aligning LLMs (Schulman et al., 2017; Ouyang et al., 2022). Among recent algorithms, GRPO (Shao et al.,