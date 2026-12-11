appended to the original context for subsequent corrective updates.

Error Identification. We decompose error detection into format validity and functional correctness. Let  $ R_{fmt} $ denote whether the tool-call format is valid. If  $ R_{fmt}(\tau) = 0 $, the trajectory is immediately treated as an error without consulting correctness. Otherwise, we further evaluate correctness with a scalar score  $ R_{corr} $ and flag the trajectory when it falls below a tunable threshold  $ \delta_{corr} $:

 $$ \mathcal{E}=\{\tau_{i}\mid R_{\mathrm{c o r r}}(\tau_{i})<\delta_{\mathrm{c o r r}}\lor R_{\mathrm{f m t}}(\tau_{i})=0\} $$ 

In Fig. 2, we use a simplified illustration (e.g.,  $ R < \delta $) to emphasize the gating effect; this does not contradict Eq. (4).

Hybrid Feedback Synthesis. For effective correction, a scalar penalty is insufficient; we require an explicit diagnostic message $f$ that resembles the runtime system feedback. We adopt a hybrid strategy: (i) for format errors $(R_{\mathrm{fmt}} = 0)$, we use deterministic error messages (e.g., parser/compiler-style feedback) to explicitly state the violated schema/serialization constraints; (ii) for semantic errors $(R_{\mathrm{corr}} < \delta_{\mathrm{corr}})$, we query a learned Error Simulator $S_{\phi}$ to produce a concise, actionable runtime error string.

The simulator is implemented as a Qwen3-32B model fine-tuned via SFT to emulate runtime environment responses. We construct a training set of approximately 2K instances from error logs, where each instance comprises: (i) the original system prompt and tool specification along with the dialogue state, (ii) the model's failed tool call ( $ \tau_{err} $), (iii) the ground-truth tool call ( $ \tau_{gt} $), and (iv) a teacher-written diagnostic error message (via Claude Sonnet 4), after quality filtering. During both training and inference, the simulator consumes (system+tools, dialogue history,  $ \tau_{gt} $,  $ \tau_{err} $) and produces a concise feedback string  $ f \leftarrow S_{\phi}(x, \tau_{err}, \tau_{gt}) $, where f is constrained to be a realistic runtime response. We provide the exact prompting template used to query  $ S_{\phi} $ in Appendix A.

Corrective Sample Construction and LIFO Buffering. Given a flagged trajectory  $ \tau_{err} $ with feedback  $ f $, we construct a corrective context  $ x_{corr} = [x; \tau_{err}; f] $ by appending the failed attempt and the diagnostic message to the original multi-turn input. We optionally deduplicate corrective instances by hashing the pair  $ (x, \tau_{err}) $, so that distinct diagnostic messages synthesized for the same underlying error are not treated as separate training instances. All corrective samples are stored in a LIFO buffer  $ B_{corr} $, so that the most recent errors are consumed first during corrective updates. This design keeps the corrective batch distribution closer to the current policy  $ \pi_\theta $, improving the on-policy approximation in multi-turn tool-use training.



#### 3.3.3 Stage 3: Corrective Batch Training

Once the LIFO buffer accumulates sufficient recent errors (Batch Trigger), we activate Fission to perform targeted remedial updates for recovery.

Multiplicative Resampling. We pop the freshest corrective contexts  $ x_{corr} $ and, for each of them, sample a “fission group” of  $ G' $ trajectories conditioned on the same context:

 $$ \{\tau_{j}^{\prime}\}_{j=1}^{G^{\prime}}\sim\pi_{\theta}(\cdot\mid x_{\mathrm{c o r r}}). $$ 

This turns a single error case into multiple parallel recovery attempts, densifying training signals around the observed error.

More Informative Advantages. Hard queries can yield near-homogeneous outcomes in standard exploration, weakening within-group relative advantages. Conditioning on explicit feedback $f$ typically increases outcome diversity within the fission group, improving the usefulness of advantage estimates for recovery updates. For each corrective context $x_{\mathrm{corr}}$, we compute rewards over the sampled recovery trajectories and normalize them within the fission group: $\hat{A}(\tau_j^r) = (R(\tau_j^r) - \mu_R^r)/(\sigma_R^r + \epsilon)$, where $\mu_R^r$ and $\sigma_R^r$ denote the mean and standard deviation of rewards within the corrective group.

We then optimize the same GRPO-style clipped surrogate objective as in Eq. 1, but over the corrective distribution:

 $$ \begin{aligned}\mathcal{J}_{\mathrm{corr}}(\theta)=\mathbb{E}_{x_{\mathrm{corr}}}\Big[&\frac{1}{G^{\prime}}\sum_{j=1}^{G^{\prime}}\hat{A}(\tau_{j}^{\prime})\cdot\pi_{\mathrm{ratio}}(\tau_{j}^{\prime}\mid x_{\mathrm{corr}})\\ &-\beta\mathbb{D}_{\mathrm{KL}}\Big].\end{aligned} $$ 

This corrective objective preserves the optimization form of standard GRPO while shifting the training distribution toward the policy's current failure modes. As a result, the model is explicitly optimized not only to avoid errors, but also to recover from them under feedback-augmented contexts.