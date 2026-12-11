<div style="text-align: center;">Task: Look at the CD under the desklamp.</div>


<div style="text-align: center;"><img src="imgs/img_in_image_box_129_201_1062_628.jpg" alt="Image" width="78%" /></div>


<div style="text-align: center;">Figure 19 | Case studies of how skills curated by SKILLOS successfully helped to solve a task in ALFWorld.</div>


### E. Future Research Directions

Our work opens several promising directions for future research.

Agentic Search over Experiential Memory. SKILLOS currently retrieves relevant skills from SKILLREPO through a fixed top-k BM25 lookup, treating retrieval as a static, one-shot operation. As the skill repository grows across thousands of tasks and domains, the bottleneck of self-evolving agents shifts from what to store to how to reliably retrieve and inject the right fragments at each decision step. A natural next step is to replace static retrieval with agentic search: letting the Skill Curator (or a dedicated retrieval agent) actively issue multiple queries, reformulate them based on intermediate evidence, and iteratively decide which skills to surface, cite, or compose for the executor. This reframes memory access as a first-class decision in the agent's policy rather than a preprocessing step, and opens the door to scaling SKILLOS to memory stores orders of magnitude larger than those considered here.

Hierarchical and Compositional Skills. Our current skills are flat Markdown entries, each describing a single reusable pattern. Real agent competence, however, is hierarchical: high-level procedures invoke lower-level sub-skills, which in turn depend on primitive operations. Extending SKILL_REPO to support hierarchical decomposition — where the curator learns not only to insert, update, and delete skills but also to link, compose, and abstract them — could enable the agent to build increasingly expressive procedural libraries over time. This direction connects naturally to program-synthesis and library-learning literature, and would allow SKILLOS to scale to longer-horizon tasks where single-skill retrieval is insufficient.

Multi-Agent and Shared Memory. SKILLOS treats memory as a single agent's private artifact. In many realistic deployments, however, multiple agents operate in parallel (e.g., code review, multi-hop