<div style="text-align: center;"><img src="imgs/img_in_image_box_133_171_1051_405.jpg" alt="Image" width="77%" /></div>


<div style="text-align: center;">(a) Streaming skill curation with SkillOS</div>


<div style="text-align: center;">(b) Skill format in SkillOS</div>


<div style="text-align: center;">Figure 1 | SKILLOS pairs a frozen Agent Executor with a trainable Skill Curator. The executor retrieves relevant skills from SKILLREPO to act; the curator edits the repo (insert/update/delete) based on the resulting experiences, with Markdown as the skill format.</div>


Recent studies explored reinforcement learning (RL) to optimize skill-based agent systems. However, they either focus on teaching agents to use skills (Tu et al., 2026; Xia et al., 2026) or optimize skill operations within a short task stream (Wang et al., 2025a; Ye et al., 2026). This limits the density of learning signals available for curating highly reusable skills and mastering complex management operations such as skill update and deletion, which are essential for robust and scalable long-term self-evolution.

To tackle this challenge, we propose SkillOS, an experience-driven RL training recipe to learn the capability of skill curation for self-evolving agents. We study skill curation in a modular multi-agent framework in a streaming setting, where a frozen agent executor solves tasks with a skill collection (termed SKILLREPO), while a trainable skill curator updates and manages this collection through function calls (Figure 1(a)). We represent skills as Markdown files (Anthropic, 2025b) (Figure 1(b)) managed via file I/O operations similar to an operating system (OS). Our recipe features two core designs. First, we construct each training instance as a group of related tasks. By mimicking test-time streaming settings, it grounds skill curation in long-term utility: skills induced from earlier experiences are evaluated by their ability to improve later related tasks. Second, we design rewards to better attribute environmental feedback to curation decisions, combining task performance with signals for valid function calls, skill quality, and SKILLREPO's compactness. Together, these designs turn delayed and indirect supervision into learning signals for skill curation.

We evaluate SKILLOS on both multi-turn agentic tasks and single-turn reasoning tasks. Experiments show that SKILLOS consistently outperforms memory-free and strong memory-based methods in both effectiveness and efficiency, with up to +9.8% relative performance improvement and -6.0% fewer interaction steps compared to the strongest baseline (Table 1). Our trained skill curator generalizes well across executors and tasks, improving performance even with the Gemini-2.5-Pro executor. Notably, our 8B curator also outperforms Gemini-2.5-Pro when used directly as the curator. Beyond performance gains, our analyses further show that the learned skill curator leads to more targeted and effective skill utilization, while the skills in SKILLREPO evolve into more richly structured Markdown files that encode higher-level meta-skills over time. Together, we establish SKILLOS as a practical, modular, and experience-driven RL training recipe for building self-evolving agents.

### 2. Related Work

Memory for Self-Evolving Agents. Learning from past experiences as procedural memory (Hu et al., 2025; Huang et al., 2026; Shen et al., 2026; Wei et al., 2025; Wu et al., 2025b; Zhang et al., 2024) is a central mechanism for developing self-evolving agents (Fang et al., 2025a; Gao et al., 2025). The central challenge is to encode interaction histories into reusable and retrievable representations.