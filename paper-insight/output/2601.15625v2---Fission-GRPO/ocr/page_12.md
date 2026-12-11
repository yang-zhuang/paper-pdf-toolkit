output constraints, followed by a user prompt that injects the original context, ground-truth tool calls, and the model's failed attempt.

## B Representative Training Curves

To complement the main results, we provide representative training reward curves for GRPO and FISSION-GRPO with Qwen3-8B in Figure 5. Although step-level rewards are noisy, the smoothed trajectories exhibit similar macro-level dynamics: both methods improve rapidly during early training and remain stable thereafter, with no evidence of reward collapse or divergence. These curves further suggest that the gains of FISSION-GRPO are achieved without introducing optimization instability.

## C Training Algorithm Details

Algorithm 1 outlines the detailed execution flow of the FISSION-GRPO framework. The process alternates between standard exploration (to maintain general capability and mine errors) and fission-based updates (to learn specific recovery strategies).

## D Extended Case Study Analysis

In this section, we provide a detailed breakdown of the case study referenced in Section 4.7. Figure 7 visualizes the trajectories of Qwen3-8B under three training conditions on a multi-turn file manipulation task (Sample ID: multi_turn_base_1).

Scenario Overview. The user requests to verify the current directory, move a log.txt file into a new archive folder, and then search for a keyword

<div style="text-align: center;"><img src="imgs/img_in_chart_box_143_1149_574_1422.jpg" alt="Image" width="36%" /></div>


<div style="text-align: center;">Figure 5: Representative training reward curves for GRPO and FISSION-GRPO. Although step-level rewards are noisy, the smoothed trajectories remain stable throughout training, with rapid early improvement and no evidence of collapse or divergence.</div>


within that file. The key challenge arises in Turn 2: mkdir archive fails (directory already exists), but cd workspace and mv log.txt succeed. This partial-success state requires careful tracking—in Turn 3, since the file was moved to archive, a direct grep will fail, requiring the agent to locate the file first.

Qwen3-8B (Base) — State Awareness Collapse. The Base model correctly issues the initial batch command [cd, mkdir, mv]. However, it fails to update its internal state to reflect that it is already inside workspace after the successful cd. When attempting to handle the mkdir error, it redundantly retrieves cd workspace, which fails (“No such directory” within the current directory). Confused by this feedback, it spirals into a loop of invalid operations, ultimately failing to realize the file was already moved.

Qwen3-8B + GRPO — Latent State Mismatch & Hallucination. The GRPO model succeeds in Turn 2 (the file is moved), but fails to track the consequence—specifically, that log.txt is no longer in the current directory but in the archive subdirectory. This latent state mismatch surfaces in Turn 3: it first tries grep("log.txt") (fails), then attempts a heuristic guess grep("archive/log.txt") (also fails). Lacking a grounded fallback strategy, it resorts to hallucination, inventing a non-existent path parameter for ls.

Qwen3-8B + FISSION-GRPO — Active Diagnosis. Our model handles the Turn 2 state transition correctly. More importantly, in Turn 3, when faced with the same “No such file” error, it demonstrates a superior recovery mechanism: instead of guessing, it deploys find(name="log.txt", path="workspace") to empirically verify the file's location. Using the confirmed path, it performs a precise state update via cd(folder="archive"), then executes grep successfully. This confirms that FISSION-GRPO learns to bridge state gaps through active diagnosis rather than relying on fragile internal memory or hallucinated corrections.