<div style="text-align: center;"><img src="imgs/img_in_image_box_171_170_1014_658.jpg" alt="Image" width="70%" /></div>


<div style="text-align: center;">Figure 14 | Prompt for LLM-as-a-judge to obtain the correctness signal for single-turn reasoning problems.</div>


Phrase similarity. Because the annotated phrases come from a large open vocabulary (e.g., “pigeonhole principle” vs. “counting argument”), exact set overlap is unreliable. We therefore score the similarity between any two phrase lists A and B using a soft-Jaccard  $ SJ_{\tau}(A, B) $ that combines exact matches with a greedy one-to-one matching between remaining phrases under a sentence-embedding cosine similarity (computed with all-MiniLM-L6-v2 (Reimers and Gurevych, 2019)) above a threshold  $ \tau $. We write  $ m_{\tau}(A, B) $ for the resulting integer matched-pair count, which we use alongside  $ SJ_{\tau} $ in the filters below.

Dependency gate. For a source  $ x_{s} $ and candidate  $ x_{t} $, we accept the pair only when all of the following hold:

1. Shared foundation:  $ m_{\tau}(C_{s}, C_{t}) \geq \kappa_{C} $ and  $ m_{\tau}(S_{s}, S_{t}) \geq \kappa_{S} $;

2. Shared reasoning:  $ m_{\tau}(R_{s}, R_{t}) + m_{\tau}(P_{s}, P_{t}) \geq 1 $;

3. Not a near-duplicate:  $ SJ_{\tau}(T_s, T_t) \leq \theta_T $ and the weighted overall similarity  $ \Omega(x_s, x_t) \leq \sigma_{\max} $;

4. Not too unrelated:  $ \Omega(x_s, x_t) \geq \sigma_{\min} $;

5. Progression: $x_t$ introduces at least one new concept or skill, i.e. $|C_t| > m_\tau(C_s, C_t)$ or $|S_t| > m_\tau(S_s, S_t)$;

6. Curriculum direction: $d_t - d_s \geq \delta_{\min}$.

Here  $ \Omega $ is a convex combination of per-dimension soft-Jaccard scores across  $ \{C, S, R, P, T\} $ with weights listed in Table 5. Conditions (1)–(2) ensure genuine reuse of foundational knowledge and reasoning machinery; (3)–(4) place the pair in a useful “related but not redundant” band; (5) guarantees that  $ x_t $ carries something new for the skill curator to compress into the library; and (6) enforces a forward curriculum.