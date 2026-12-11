Algorithm 1 Training Skill Curator with Task Groups using GRPO

1: for each training step do
2:  $ G = (x_1, \ldots, x_{|G|}), \mathcal{S} \leftarrow \emptyset $  $ \triangleright $ Sample a task group and initialize SkillRepo
3: for task index  $ i = 1, \ldots, |G| $ do
4:  $ \tilde{\mathcal{S}} \leftarrow \text{BM25}(x_i, \mathcal{S}) $  $ \triangleright $ Retrieve relevant skills
5:  $ \xi_i \leftarrow \text{RUNTASK}(\tilde{\mathcal{S}}, \pi_{\mathcal{L}}, x_i) $  $ \triangleright $ Run inference on frozen executor
6:  $ c_i \sim \pi_S\left(\cdot \middle| \xi_i, \tilde{\mathcal{S}}\right) $  $ \triangleright $ Sample a rollout from skill curator
7:  $ \mathcal{S} \leftarrow \text{APPLYOPS}(\mathcal{S}, c_i) $  $ \triangleright $ Apply insert/update/delete
8: end for
9:  $ r \leftarrow \text{CALCULATEREWARD}(\xi, c) $
10:  $ \text{UPDATE} \pi_S $  $ \triangleright $ Update skill curator using GRPO
11: end for

different repository histories. The GRPO advantage is computed as:  $ A^n = r^n - \frac{1}{N} \sum_{n' = 1}^{N} r^{n'} $, where  $ r^n $ is the composite reward (Eq. 1) for the  $ n $-th rollout. We optimize  $ \pi_S $ with a clipped surrogate objective over all curation steps  $ i = 1, \ldots, |G| $:

 $$ \mathcal{L}=\mathbb{E}_{n}[\min(\rho^{n}A^{n},clip(\rho^{n},1-\epsilon,1+\epsilon)A^{n})] $$ 

where $\rho^{n}=\pi_{S}(c^{n}\mid\chi)/\pi_{\theta_{old}}(c^{n}\mid\chi)$ is the importance ratio. The advantage $A^{n}$ is assigned uniformly to all tokens in $c^{n}$, and we discard the KL term in GRPO to encourage policy exploration.

### 4. Experiments

We conduct experiments on both multi-turn agentic tasks and single-turn reasoning tasks, in line with prior work (Wei et al., 2025; Xia et al., 2026; Ye et al., 2026). We additionally show that the trained skill curator transfers across agent executors and task domains, highlighting its flexibility and generalizability.

#### 4.1. Setup

We briefly discuss the experiment setup throughout this paper. Full description of datasets, implementations, baselines, and evaluations can be found in Appendix B.

Dataset. For agentic tasks, we conduct experiments on ALFWorld (Shridhar et al., 2021) and WebShop (Yao et al., 2022). ALFWorld is a text-based interactive environment aligned with the ALFRED embodied AI benchmark, where agents must complete household tasks through textual navigation and object manipulation. WebShop simulates an online shopping environment in which agents navigate a realistic web interface to identify and purchase products that satisfy user-specified requirements. For each benchmark, we train SKILLOS on its training split where  $ Z_{i} $ is the default task type annotations, and evaluate on the corresponding test set. In addition to agentic tasks, we also benchmark for single-turn reasoning tasks, including AIME24, AIME25, and GPQA-Diamond (Rein et al., 2024). Training data are constructed from DeepMath-103k (He et al., 2026a), where we randomly sample a subset of 33,000 data points.

Evaluation Configurations. We evaluate all methods across two dimensions, effectiveness and efficiency. For effectiveness, we measure the success rate (SR) and accuracy for agentic tasks and reasoning tasks, respectively. For efficiency, we compute the number of execution steps per agentic task and the number of tokens per reasoning problem, respectively. We compare SKILLOS with three categories of baselines: (i) a memory-free agent (No Memory); (ii) existing memory-based methods, including