<div style="text-align: center;"><img src="imgs/img_in_image_box_170_169_1018_677.jpg" alt="Image" width="71%" /></div>


<div style="text-align: center;">Figure 15 | Prompt for LLM-as-a-judge to obtain the correctness signal to the current trajectory for the WebShop benchmark.</div>


Candidate retrieval and scoring. Scoring all $N-1$ alternatives per source is prohibitive, so we precompute an inverted index over the dependency fields $\{C, R, P\}$: for each source $x_s$, the candidate pool consists of tasks that share at least one exact dependency phrase with $x_s$, capped at $K_{\text{inv}}$ entries via uniform subsampling. Routing retrieval through dependency fields rather than topics prevents groups from collapsing onto a single narrow subject. Among the candidates that pass the gate, we select the one that maximizes

 $$ \begin{array}{c} s(x_{s},x_{t})\;=\;\displaystyle\sum_{f\in\{C,S,R,P,T\}}\omega_{f}\;S\mathbf{J}_{\tau}(f_{s},f_{t})\;+\;\lambda\cdot b(d_{s},d_{t}),\end{array} $$ 

where  $ b(\cdot) $ is a bounded difficulty bonus that rewards moderate forward steps. If no inverted-index candidate passes the gate, we fall back to a uniform random pool of size F and re-apply the same gate and scoring; this catches pairs whose phrases agree semantically but not lexically. Extensions sourced from the fallback pool are tagged so downstream training can audit or downweight them. The difficulty gap  $ d_t - d_s $ is additionally modulated by a randomized curriculum mode ( $ p_\uparrow, p_=, p_\downarrow $); for our main experiments, we use an almost exclusively forward curriculum, which produced a more stable training signal than mixed curricula.

Hyperparameters. Table 5 lists all hyperparameters of the Stage 2 pipeline and the values adopted for our main experiments. The weights were tuned on a held-out subset of 200 source tasks by manually inspecting sampled pairs for prerequisite quality; we found the pipeline largely insensitive to small perturbations of the weights but noticeably sensitive to the progression and overall-similarity-band conditions, removing either of which produced markedly more trivial or degenerate pairs.