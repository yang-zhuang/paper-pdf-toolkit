<div style="text-align: center;"><img src="imgs/img_in_image_box_126_171_1063_421.jpg" alt="Image" width="78%" /></div>


<div style="text-align: center;">Figure 10 | Prompt for WebShop agent execution with relevant retrieved skills.</div>


<div style="text-align: center;"><img src="imgs/img_in_image_box_172_504_1015_872.jpg" alt="Image" width="70%" /></div>


<div style="text-align: center;">Figure 12 | Prompt for using an external judge to assign a reward score  $ r^{cnt} $ for generated skill contents.</div>


#### A.4. Prompt for LLM-as-a-Judge to Obtain Correctness Signals

We present the prompts used to obtain the self-judged correctness signal  $ \mathbf{1}_{\xi_t} $ for self-evolution via LLM-as-a-judge using the corresponding frozen agent executor as the backbone model in Figures 13, 14 for ALFWorld, reasoning, and WebShop tasks, respectively.

### B. Implementation Details

#### B.1. Hyperparameters

We present the choices for all hyperparameters during both the training and inference processes in Table 4 for different tasks.

#### B.2. Grouping Training Instances

In this section, we detail the two-stage pipeline used to turn the raw training set  $ \mathcal{D} = \{x_i\}_{i=1}^N $ into the grouped training set  $ \mathcal{G} = \{G_j\}_{j=1}^M $ of Section 3.2.1. Stage 1 annotates each instance with a structured set of latent attributes via an LLM annotator (Sec. B.2.1). Stage 2 assembles groups of related tasks by retrieving, filtering, and ranking candidates under a semantic phrase-level similarity (Sec. B.2.2). For