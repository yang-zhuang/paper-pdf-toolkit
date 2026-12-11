<div style="text-align: center;"><img src="imgs/img_in_image_box_170_169_1016_642.jpg" alt="Image" width="71%" /></div>


<div style="text-align: center;">Figure 13 | Prompt for LLM-as-a-judge to obtain the correctness signal to the current trajectory in the ALFWorld benchmark.</div>


training of single-turn reasoning tasks, we instantiate the pipeline on DEEPMATH-103K (He et al., 2026a), which provides both the raw problems  $ x_i $ and a scalar difficulty score  $ d_i \in \mathbb{R} $ that is reused as a curriculum signal by Stage 2. For multi-turn agentic tasks, we leverage the default task type annotation for each benchmark (e.g., 6 task types in ALFWorld) as they naturally expose a discrete partition of tasks into families that share the same underlying skills, and we can use this partition directly in place of the annotated attribute set  $ Z_i $.

##### B.2.1. Stage 1: Latent Attribute Annotation

We implement the attribute set  $ Z_{i} $ of each instance  $ x_{i} $ as a tuple of five phrase-lists,

 $$ Z_{i}\ =\ \big(T_{i},\ S_{i},\ C_{i},\ R_{i},\ P_{i}\big), $$ 

where  $ T_i $ is the list of high-level topics,  $ S_i $ the required skills or capabilities,  $ C_i $ the underlying mathematical concepts or theorems,  $ R_i $ the applicable heuristic strategies, and  $ P_i $ the common pitfalls. Each dimension is populated by a small set of short phrases (at most five words each). The annotator is instructed to: (i) emit standardized terminology rather than free-form rationales, (ii) omit any content specific to the question text or its final answer, and (iii) use as few phrases per dimension as necessary to characterize the task. We enforce the output schema via structured decoding with a fixed JSON response schema, and query Gemini-2.5-Pro with the highest thinking-budget configuration. The exact annotation instruction is reproduced in Figure 16.

##### B.2.2. Stage 2: Group Construction

Given $\{(x_{i}, Z_{i}, d_{i})\}_{i=1}^{N}$, we construct each group $G_{j} = (x_{j,1}, \ldots, x_{j,n})$ by sampling a seed task and then iteratively appending related tasks. The core primitive is a pair sampler that, given a source $x_{s}$, returns an admissible successor $x_{t}$; longer groups are obtained by iterating this primitive with a growing exclusion set so that instances within a group remain distinct.