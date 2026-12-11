Figure 2, our approach operates in a three-stage closed loop: standard GRPO exploration maintains general tool-use competence, while a conditional fission stream intercepts errors and triggers active remedial learning.

### 3.1 Preliminaries

We formulate tool use as a language generation task. Given a query x and a tool library, a policy  $ \pi_{\theta} $ generates a trajectory  $ \tau $ consisting of reasoning thoughts and tool calls. We adopt GRPO (Shao et al., 2024) as our optimization backbone. Unlike PPO, GRPO eliminates the need for a value network by estimating the baseline from the group average. For each query x, we sample a group of outputs  $ \{\tau_i\}_{i=1}^G $ and optimize:

 $$ \begin{array}{r l}&{\mathcal{J}(\theta)=\mathbb{E}_{x\sim\mathcal{D}}\left[\frac{1}{G}\displaystyle\sum_{i=1}^{G}\hat{A}(\tau_{i})\cdot\pi_{\mathrm{r a t i o}}(\tau_{i}\mid x)-\beta\mathbb{D}_{\mathrm{K L}}\right]}\end{array} $$ 

where  $ \hat{A}(\tau_{i})=\frac{R(\tau_{i})-\mu_{R}}{\sigma_{R}+\epsilon} $ is the group-normalized advantage, with  $ \mu_{R} $ and  $ \sigma_{R} $ being the mean and standard deviation of rewards within the group, and  $ \pi_{ratio}(\tau_{i}\mid x) $ is the clipped probability ratio.

### 3.2 Reward Design

To guide the policy from syntactic compliance to semantic precision, we design a time-dependent composite reward with normalized aggregation. Each component is scaled by a time-varying weight, and the final reward is the normalized sum:

 $$ \begin{aligned}R(\tau,t)=\frac{1}{3}\Big[&w_{\mathrm{fmt}}(t)R_{\mathrm{fmt}}(\tau)\\&+w_{\mathrm{corr}}(t)R_{\mathrm{corr}}(\tau)+R_{\mathrm{len}}(\tau)\Big]\end{aligned} $$ 

where each weighted term is bounded such that  $ R(\tau, t) \in [0, 2] $ throughout training.

Format Compliance ( $ R_{fmt} $). This binary term  $ R_{fmt}(\tau) \in \{0,1\} $ enforces structural constraints, ensuring outputs adhere to the required XML/JSON schema. We apply a decaying weight  $ w_{fmt}(t) $ that anneals the maximum weighted contribution from 3 to 2, shifting focus from syntax to semantics as training progresses.

Functional Correctness ( $ R_{corr} $). This term evaluates alignment between invoked tools and user intent. To accommodate partial matching in complex parameters, we define  $ R_{corr}(\tau, y^*) \in [0,1] $ as:



 $$ \begin{aligned}R_{corr}(\tau,y^{*})=&\alpha\cdot\mathbb{I}(N=N^{*})\\&+(1-\alpha)\cdot\frac{1}{|\mathcal{M}|}\sum_{(a,a^{*})\in\mathcal{M}}F1(a,a^{*})\end{aligned} $$ 

where  $ \alpha \in [0,1] $ (set to  $ \alpha = 0.5 $ in our experiments) balances function selection against parameter matching,  $ \mathbb{I}(N = N^*) $ indicates correct function selection,  $ \mathcal{M} $ denotes matched argument pairs, and F1 measures token-level overlap. The weight  $ w_{\text{corr}}(t) $ increases monotonically, scaling its maximum weighted contribution from 2 to 3 to prioritize parameter precision in later stages.

Efficiency Regularization  $ (R_{len}) $. To prevent verbose or degenerate reasoning, we add a length-compliance reward  $ R_{len} \in [0,1] $, computed via a piecewise Gaussian function that peaks at the target length and decays on both sides.

### 3.3 The FISSION-GRPO Framework

As illustrated in Figure 2, FISSION-GRPO operates in a three-stage closed loop. Stage 1 focuses on optimizing fundamental tool-use capabilities, while Stages 2 and 3 are dedicated to developing error recovery skills through targeted error correction.

#### 3.3.1 Stage 1: Standard Exploration and Update

This stage aims to establish and maintain the model's base performance on tool-calling tasks.

Sampling and Evaluation. Given a query  $ x $, we sample a group of trajectories  $ \{\tau_i\}_{i=1}^G $ from the current policy  $ \pi_\theta $. We evaluate these rollouts using the composite reward function defined in §3.2, computing format compliance  $ R_{\text{fmt}} $, functional correctness  $ R_{\text{corr}} $, and efficiency regularization  $ R_{\text{len}} $, which are then aggregated into the total reward.

Optimization. We apply the standard GRPO update (Eq. 1) using these trajectories to improve the model's fundamental tool-use capabilities. All sampled trajectories are then forwarded to Stage 2 for diagnostic error analysis and corrective training.

#### 3.3.2 Stage 2: Error Identification and Corrective Sample Construction

Stage 2 converts error traces produced in Stage 1 into actionable corrective instances. Concretely, we apply a two-level filter to isolate erroneous trajectories and then synthesize feedback that can be