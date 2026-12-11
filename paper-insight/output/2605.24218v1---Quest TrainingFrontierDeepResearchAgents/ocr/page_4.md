<div style="text-align: center;"><img src="imgs/img_in_image_box_138_157_1083_854.jpg" alt="Image" width="77%" /></div>


<div style="text-align: center;">(a) Rubric tree of an objective task</div>


<div style="text-align: center;">(b) Rubric tree of an open-ended task</div>


<div style="text-align: center;">Figure 3 Data synthesis pipeline of QUEST. The top part illustrates the data generation pipeline. The bottom shows rubric-tree examples for an objective task and an open-ended task, together with corresponding queries. Gray nodes mark the root, blue nodes are intermediate branches that group sub-criteria, and red nodes are leaf-level constraints that can be directly verified against the response.</div>


### 2.2 Data Generation Pipeline

Our rubric-tree-centric pipeline generates both objective and open-ended training data. Each instance consists of a complex query (i.e., a task description), a query-specific rubric tree, and an evaluation protocol. Given an agent's response to the query, the evaluation protocol maps the response to a score in [0,1] according to the rubric tree. Figure 3 presents an overview of our pipeline. We denote by  $ G_{syn} $ the capable LLM used for both task generation and rubric-tree generation throughout the pipeline (i.e., Claude Sonnet 4.5 unless otherwise specified).

Objective Tasks. We first sample trending keywords from a pool crawled from Google Trends as topical seeds for downstream synthesis, ensuring that the resulting tasks remain both topically relevant and temporally diverse, while also better reflecting real-world user needs. For each set of trending keywords, we prompt  $ G_{syn} $ to autonomously browse the web, collect relevant information, derive a set of verifiable constraints from the retrieved content, and organize them into a rubric tree. All rubric trees undergo iterative refinement and verification to ensure a correct tree structure and valid node definitions. Judged by Claude Sonnet 4.5, tasks whose rubric trees still cannot be resolved into a consistent, reliably evaluable structure are discarded.

Given a rubric tree, we first prompt  $ G_{syn} $ to translate it into a natural-language question, and then use GPT-5 to generate an executable Python evaluation script as the corresponding evaluation protocol. The