by the curator  $ \pi_f $ after each task, allowing skills derived from earlier experiences to be evaluated by whether they help solve related future tasks. This also differs from prior work that focuses on short-horizon transfer (Wang et al., 2025a; Ye et al., 2026), where our grouped formulation exposes the curator to longer skill-evolution trajectories and provides denser feedback for learning complex curation operations.

Concretely, for each task $x_i$ in $\mathcal{D} = \{x_i\}_{i=1}^N$, we first annotate each instance with a set of skill-relevant attributes. Formally, for each $x_i$, we use Gemini-2.5-Pro (Team, 2025a) to produce a set of tags:

 $$ Z_{i}=\{z_{i}^{1},z_{i}^{2},\ldots,z_{i}^{|Z_{i}|}\}, $$ 

where each attribute  $ z_{i} $ captures a salient aspect of the task  $ x_{i} $, such as topic and common pitfalls. For example, in mathematical reasoning, attributes may include labels such as “algebra” or “Fourier transformation”. These attributes serve as proxies for task-relatedness and potential skill dependency.

Based on the annotated attributes, we then partition  $ \mathcal{D} $ into a collection of M task groups using the similarity of attributes of these data samples:

 $$ \mathcal{D}=\{G_{1},G_{2},\ldots,G_{M}\},\qquad G_{m}=\{x_{m,1},x_{m,2},\ldots,x_{m,|G_{m}|}\}, $$ 

where all instances within the same group $G_{m}$ exhibit non-trivial dependency in terms of required skills. Detailed description of data processing and grouping algorithms can be found in Appendix B.2.

##### 3.2.2. Training Loop and Policy Optimization

We employ Grouped Reward Policy Optimization (GRPO Shao et al. (2024)) for its training stability and sample efficiency. The training loop shown in Algorithm 1 optimizes the skill curator policy  $ \pi_S $ to maximize a composite reward function over the distribution of generated traces. For a task group  $ G = (x_1, \ldots, x_{|G|}) $, the curator produces a sequence of curation decisions  $ c = (c_1, \ldots, c_{|G|}) $ as the executor proceeds through the group. Each training step, the reward combines four signals:

 $$ \begin{array}{r l}{r~=}&{\underbrace{r^{\mathrm{t a s k}}}_{\mathrm{t a s k~o u t c o m e}}+\lambda_{\mathrm{f}}\underbrace{r^{\mathrm{f c}}}_{\mathrm{f u n c t i o n~c a l l}}+\lambda_{\mathrm{u}}\underbrace{r^{\mathrm{c n t}}}_{\mathrm{c o n t e n t~q u a l i t y}}+\lambda_{\mathrm{c}}\underbrace{r^{\mathrm{c o m p}}}_{\mathrm{c o m p r e s s i o n}}}\end{array} $$ 

Task outcome reward. The first task uses an empty SKILLRepo, before any curator update occurs. We thus define the task outcome reward as the average success over the remaining tasks as  $ r^{task} = \frac{1}{|G|-1} \sum_{i=2}^{|G|} \mathbb{1}(\xi_i) $, which provides executor-grounded signal on downstream performance achieved by the evolving SKILLRepo from  $ \pi_S $.

Function call reward. The function call reward measures whether the curator produces valid skill operations. For each curation decision  $ c_i $, let  $ \text{Valid}(c_i) $ be the fraction of generated function calls that are valid and successfully executed. We define the function call reward as  $ r^{\text{fc}} = \frac{1}{|G|} \sum_{i=1}^{|G|} \text{Valid}(c_i) $.

Compression reward. To discourage verbatim trajectory copying, we reward concise repository updates. Let  $ S_i $ denote the skill repository after applying  $ c_i $, and let  $ \chi_i $ denote the curator input context at position  $ i $. We define  $ r^{\text{comp}} = \frac{1}{|G|} \sum_{i=1}^{|G|} \left( 1 - \frac{|S_i|}{|\chi_i|} \right) $, where  $ |S_i| $ and  $ |\chi_i| $ denote token lengths. This encourages the curator to distill reusable skills rather than store raw trajectories.

Content quality reward. The content quality reward evaluates whether the curated skills are semantically meaningful and likely to be useful for future tasks. Let Judge $ (c_i) $ denote the scalar score assigned by an external judge (Qwen3-32B)  $ c_i $, we compute the reward as  $ r^{\text{cnt}} = \frac{1}{|G|} \sum_{i=1}^{|G|} \text{Judge}(c_i) $.

For each task group $G$, we sample $N$ independent rollouts of the entire curation sequence from $\pi_{S}$. Within each rollout, the executor produces trajectory $\xi_{i}$ using the skill repository $S^{i}$ resulting from previous curations $c_{<i}$ till task position $i$ with the same training task group, so different rollouts evolve