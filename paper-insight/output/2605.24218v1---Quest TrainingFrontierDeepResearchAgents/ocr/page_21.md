### E.2 Supervised Fine-Tuning

After mid-training, we further perform supervised fine-tuning with full-parameter optimization. We use BF16 training, a learning rate of  $ 3 \times 10^{-6} $ with a constant scheduler, a maximum sequence length of 32,768 tokens, per-device batch size 1, and gradient accumulation steps 8 for 3 epochs. Supervised fine-tuning is also conducted on 32 H100 GPUs and takes approximately 1 day.

### E.3 Reinforcement Learning

After supervised fine-tuning, we further optimize the model with a fully asynchronous RL pipeline based on VERL. We use GRPO as the advantage estimator, with actor learning rate  $ 1 \times 10^{-6} $, PPO mini-batch size 16, and 8 responses sampled per prompt. The global batch size is 64, which is divided into four PPO mini-batches; the actor is updated on each mini-batch, while the updated policy parameters are synchronized to the rollout workers only after all four mini-batch updates are completed. The maximum prompt length is 24,000 tokens, the maximum response length is 12,288 tokens, and the maximum single-turn response length is 10,240 tokens. During rollout, we use a temperature of 1.0 and allow up to 100 tool-call turns. The context threshold is set to 16K tokens. In the default fully asynchronous setup, training and rollout are decoupled: the trainer uses 16 GPUs, while rollout uses 16 GPUs, for a total of 32 H100 GPUs. We run RL for 80 asynchronous training steps, which corresponds to 320 mini-batch-level optimization steps under our 4-step update schedule.

## F Evaluation Subset

Due to the long-horizon nature of deep research tasks, evaluating on some large-scale benchmarks can be expensive in terms of both time and API cost (e.g., BrowseComp contains 1,266 instances and HLE-Text contains 2,158 instances). To reduce evaluation cost, in the ablation study and analyses, we report results on randomly sampled subsets for these benchmarks. For WideSearch, we use its English subset. All other subsets are sampled uniformly at random without manual filtering. We provide the detailed statistics in Table 2.

## G Evaluation Details of the Vanilla Model

In Qwen3.5's technical blog (Qwen Team, 2026), Qwen Team reported their performance on the HLE (w/ tool) and Browsecomp benchmarks, employing a context management strategy. Based on the limited information disclosed, we attempted to reproduce their results on these benchmarks. Although we strictly followed their context management approach, adopted official tool-calling format, and utilized the same tool-set as QUEST, we consistently obtained lower scores and were unable to replicate their reported performance. We hypothesize that this discrepancy may stem from unrevealed differences in prompts, tool specifications, implementation details (e.g., handling scenarios where websites are blocked or intercepted by anti-bot systems), or nuances in the context management strategy. Given the lack of specific details in their technical blog regarding the evaluation configuration, we opted to use the same prompt, tool-set and context management strategy as QUEST in our evaluation. This approach ensures a fair and consistent baseline to better assess the effectiveness of each stage in our proposed training recipe.

## H Inference Prompts

This section shows the prompts that drive the QUEST inference pipeline at runtime.

Agent System Prompt. The following figure illustrates the system prompt of our agent. It defines the assistant's role, declares the search, visit, google_scholar, and PythonInterpreter tool schemas in function-call format, instructs the model how to consume the prev_state JSON emitted by the condenser, and pins down the required output formats: <tool_call>{...}</tool_call> for tool invocations and <answer>...</answer> for the final reply. The literal current date is appended at runtime.