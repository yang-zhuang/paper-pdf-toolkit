<div style="text-align: center;"><img src="imgs/img_in_image_box_136_171_1055_542.jpg" alt="Image" width="77%" /></div>


<div style="text-align: center;">Figure 2 | SKILLOS training pipeline. Each training step samples a group of related tasks and initializes an empty SKILLREPO.  $ \pi_{S} $ is optimized with composite rewards, enabling self-evolution.</div>


 $ N_t $ reusable skills  $ \mathcal{S}_t = \{s_t^1, s_t^2, \ldots, s_t^{N_t}\} $. Following the widely adopted SKILL.md format (Anthropic, 2025b), each skill is represented as a single Markdown file with two components as shown in Figure 1(b): (i) YAML frontmatter, which specifies the skill name and a natural-language description of when the skill should be used, and (ii) Markdown instructions, which describe the executable knowledge, workflows, constraints, and reusable heuristics captured by the skill.

Agent Executor. Given a task  $ x_t $, a frozen agent executor  $ \pi_\mathcal{L} $ solves the task conditioning on the current environment observation and relevant skills. Specifically, we retrieve a subset of skills  $ \tilde{S}_t \subseteq S_t $ using BM25 (Robertson and Zaragoza, 2009) for each task  $ x_t $, and the executor samples actions following  $ a \sim \pi_\mathcal{L}(\cdot \mid x_t, o_t, \tilde{S}_t) $.

Skill Curator. After the executor completes task  $ x_t $, the skill curator  $ \pi_S $ observes the trajectory  $ \xi_t $, the self-judged correctness of the answers/interactions  $ \mathbb{1}_{\xi_t} $, and a retrieved subset of related skills  $ \tilde{S}_t $. It then generates a sequence of structured curation operations  $ c_t = (u_t^1, \ldots, u_t^{M_t}) \sim \pi_S(\cdot | \xi_t, \mathbb{1}_{\xi_t}, \tilde{S}_t) $, where each operation  $ u_t^m $ is one of  $ \{\text{insert\_skill}, \text{update\_skill}, \text{delete\_skill}\} $. Each operation is implemented as a function call (detailed signature in Figure 8) that manipulates the skill repository  $ S_t $. Applying these operations transforms the repository from  $ S_t $ to  $ S_{t+1} $ as  $ S_{t+1} = \text{APPLYOPS}(S_t, c_t) $. The updated repository is then used by the executor on subsequent tasks, forming a closed loop between task execution and experience-driven skill evolution.

#### 3.2. Learning Skill Curation with RL

We optimize the skill curator  $ \pi_S $ with RL and keep the agent executor  $ \pi_\mathcal{L} $ frozen. The main challenge is indirect and delayed feedback for curation decisions, which is only revealed through  $ \pi_\mathcal{L} $'s performance on future relevant tasks. We address this by constructing grouped training instances ( $ \S $ 3.2.1) and designing a composite reward ( $ \S $ 3.2.2) that combines future task outcomes with intermediate signals on operation validity, skill quality, and the conciseness of skills. An overview of the training process is shown in Figure 2.

##### 3.2.1. Training Instance Construction

To provide downstream learning signals for skill curation, we construct each training instance as a group of related tasks that are solved sequentially. Within each group, SKILLREPO is updated