Summary. These three stages form a continuous loop; detailed pseudocode and hyperparameters are provided in Algorithm 1 (Appendix C).

## 4 Experiments

### 4.1 Experimental Setup

Data Construction Diverging from prevalent tool-learning paradigms that emphasize extensive scaling of synthetic corpora (e.g., ToolACE (Liu et al., 2024), XLAM (Zhang et al., 2025a)), we prioritize data quality and trajectory correctness. We implement a three-stage pipeline to construct a compact yet rigorous training set:

(1) Domain Schema Curation: We curated a diverse schema library spanning 11 domains (e.g., Healthcare, Smart Home, Vehicle Control), prompting Claude Sonnet 4 to generate realistic API definitions grounded in BFCL characteristics.

(2) Trajectory Synthesis: Utilizing Claude Sonnet 4, we first synthesized multi-turn user queries based on these schemas, followed by generating full interaction trajectories that fulfill the requests.

(3) Hierarchical Filtering and Factorization: To ensure rigorous quality control, we applied a hierarchical protocol. First, raw trajectories underwent a global coherence check via Claude Sonnet 4. Validated trajectories of length  $ K $ were then factorized into discrete decision instances  $ \{(h_t, a_t)\}_{t=1}^K $, where  $ h_t $ denotes the cumulative context history. Finally, these decomposed instances underwent a dual-model verification via Qwen3-235B-A22B-Instruct-2507 (Team, 2025) and Kimi K2 (Team et al., 2025). Only samples achieving unanimous consensus were retained, distilling an initial pool of  $ \sim2{,}000 $ trajectories down to 630 high-quality training instances.

Training Details. All models are trained using the Verl framework (Sheng et al., 2024) on a single node with  $ 8 \times $H800 80GB GPUs. For GRPO training, we use a learning rate of  $ 1e^{-6} $ with cosine warmup, a batch size of 8, and sample 8 rollouts per query (G = 8). The maximum prompt length is set to 12,800 tokens and the maximum response length to 4,096 tokens. We use temperature 0.95 and top- $ k $ 50 for sampling. For FISSION-GRPO, we set the correctness threshold  $ \delta_{\text{corr}} = 1 $ for error identification (Eq. 4), determined empirically as a stable threshold across multiple runs.

Benchmarks. We evaluate on three complementary multi-turn tool-use benchmarks, both of which feature interactive error feedback mechanisms that permit the agent to retry after execution errors—directly aligning with our focus on error recovery. BFCL v4 Multi-Turn (Patil et al., 2025) stress tests state tracking and robustness across up to 20 retry attempts per error, enabling fine-grained measurement of how error recovery dynamics translate to overall success. TAU-Bench (Yao et al., 2024) and TAU2-Bench (Barres et al., 2025) feature genuine multi-turn interactions with LLM-simulated users, employing tool APIs, conversation dynamics, and error distributions substantially different from BFCL. We use GLM-5 as the user simulator and report the pass@1 metric across five settings (Retail, Airline for TAU1; Retail, Airline, Telecom for TAU2).



Baselines. We compare FISSION-GRPO against RL baselines implemented on the Qwen3 series (1.7B/4B/8B), including: (1) GRPO (Shao et al., 2024), utilizing group-normalized advantages; (2) DAPO (Yu et al., 2025), incorporating dynamic sampling constraints; (3) Dr.GRPO (Liu et al., 2025), employing mean-centered estimators to mitigate length bias; and (4) AWPO (Lin et al., 2025), which introduces adaptive reward weighting to improve GRPO for tool-use tasks. For broader context, we also report performance of specialized 8B-scale tool agents such as ToolACE (Liu et al., 2024) and BitAgent.

### 4.2 Main Results

Table 1 presents results on BFCL v4 Multi-Turn, TAU-Bench, and TAU2-Bench. FISSION-GRPO delivers strong and consistent gains across all Qwen3 scales (1.7B, 4B, and 8B) relative to standard GRPO and other post-training baselines. On Qwen3-1.7B, FISSION-GRPO lifts BFCL accuracy from 7.80% to 20.38% (an absolute gain of 12.58 points). The advantage persists at larger scales: Qwen3-4B and Qwen3-8B reach 40.87% and 46.75% BFCL accuracy, while the 8B model further achieves the top TAU-Bench scores of 51.3% (Retail) and 40.0% (Airline). FISSION-GRPO also performs particularly well in the Base and Miss Param categories (e.g., 57.50% on 8B Base and 30.50% on 4B Miss Param), indicating more accurate function and parameter handling. Compared with specialized 8B agents, FISSION-GRPO (Qwen3-8B) surpasses ToolACE-2-8B and BitAgent-8B on BFCL by 9.75 and 9.00 points, respectively, and by a much larger margin on TAU.