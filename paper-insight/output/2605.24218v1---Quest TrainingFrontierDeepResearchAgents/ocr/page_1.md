# QUEST: Training Frontier Deep Research Agents with Fully Synthetic Tasks

Jian Xie $ ^{*} $ $ ^{1} $, Tianhe Lin $ ^{*1} $, Zilu Wang $ ^{*1} $, Yuting Ning $ ^{1} $, Yuekun Yao $ ^{1} $, Tianci Xue $ ^{1} $, Zhehao Zhang $ ^{1} $, Zhongyang Li $ ^{1} $, Kai Zhang $ ^{1} $, Yufan Wu $ ^{1} $, Shijie Chen $ ^{1} $, Boyu Gou $ ^{1} $, Mingzhe Han $ ^{1} $, Yifei Wang $ ^{2} $, Vint Lee $ ^{2} $, Xinpeng Wei $ ^{2} $, Xiangjun Wang $ ^{2} $, Yu Su $ ^{1} $, Huan Sun $ ^{1} $

 $ ^{1} $The Ohio State University   $ ^{2} $Amazon AGI SF Lab

 $ ^{*} $Core Contributors  $ \dagger $Project Lead

Correspondence: {xie.1741, su.809, sun.397}@osu.edu

Project Page: https://osu-nlp-group.github.io/QUEST

GitHub: https://github.com/OSU-NLP-Group/QUEST

Demo: https://huggingface.co/spaces/osunlp/QUEST

Model: https://huggingface.co/osunlp/QUEST-35B-RL

## Abstract

Deep research agents extend the role of search engines from retrieving keyword-matched pages to synthesizing knowledge, fundamentally changing how humans interact with information. However, frontier systems remain proprietary, while existing open agents often generalize poorly across different task types, leaving unclear how to train a broadly capable deep research agent. We release QUEST, a family of open models (ranging from 2B to 35B) that serve as general-purpose deep research agents designed to handle a wide range of long-horizon search tasks, with strong capabilities in fact seeking, citation grounding, and report synthesis. To build QUEST, we propose an effective training recipe combining mid-training, supervised fine-tuning, and reinforcement learning. Central to this recipe is a curated data synthesis pipeline based on unified rubric trees, which applies to different task types and enables synthesizing training data with verifiable rewards without human annotation. In addition, QUEST incorporates a built-in context management mechanism that enables effective long-horizon reasoning and knowledge synthesis. Using only 8K synthesized tasks, QUEST approaches or even surpasses frontier closed-source agents across eight deep research benchmarks spanning diverse task types, and achieves the best overall performance among recent open-weight agents. We released everything: models, data, and training scripts.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_150_999_1078_1366.jpg" alt="Image" width="75%" /></div>


<div style="text-align: center;">Figure 1 Comprehensive comparison across eight benchmarks that evaluate different capabilities: fact seeking (e.g., BrowseComp), citation grounding (e.g., Mind2Web 2), and report synthesis (e.g., DeepResearch Bench). For BrowseComp and BrowseComp-Plus, following prior work (Anthropic, 2025a; Kimi et al., 2026; Chu et al., 2026), we adopt the discard-all strategy for context management. “-DR” denotes Deep Research systems, such as OpenAI DeepResearch. Please refer to Appendix G for more details.</div>
