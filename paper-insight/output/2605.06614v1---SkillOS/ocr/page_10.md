Ablation Studies. We ablate two components of SKILLOS: (i) auxiliary rewards in Eq. 1, and (ii) grouped task streams in § 3.2.1. Experiments are conducted on ALFWorld, with Qwen3-8B used as both the curator and executor. As shown in Table 3, removing either reward component hurts performance. Without the content-quality reward, the success rate drops from 61.2 to 58.6, showing the importance of intermediate supervision for guiding skill updates in a pipelined system. Removing the compression reward causes a smaller

<div style="text-align: center;">Table 3 | Ablation results of reward design on the ALFWorld dataset.</div>



<table border=1 style='margin: auto; word-wrap: break-word;'><tr><td style='text-align: center; word-wrap: break-word;'>Methods</td><td style='text-align: center; word-wrap: break-word;'>Avg. SR</td><td style='text-align: center; word-wrap: break-word;'>Steps</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>SKILLOS-GRPO</td><td style='text-align: center; word-wrap: break-word;'>61.2</td><td style='text-align: center; word-wrap: break-word;'>18.9</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>w/o  $ r^{cnt} $</td><td style='text-align: center; word-wrap: break-word;'>58.6</td><td style='text-align: center; word-wrap: break-word;'>20.1</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>w/o  $ r^{comp} $</td><td style='text-align: center; word-wrap: break-word;'>60.0</td><td style='text-align: center; word-wrap: break-word;'>19.3</td></tr><tr><td style='text-align: center; word-wrap: break-word;'>w/o grouping</td><td style='text-align: center; word-wrap: break-word;'>57.3</td><td style='text-align: center; word-wrap: break-word;'>20.6</td></tr></table>

but consistent drop, suggesting that concise repositories are easier for the executor to use. The most significant degradation comes from using random task sequences (w/o grouping), which lowers the success rate to 57.3. This highlights the importance of training on grouped task streams, in which curation decisions are learned from their downstream impact on related future tasks.

Behaviors of Skill Curator. To better understand how the behavior of the skill curator evolves during training, we analyze the distribution of its three skill operations from rollouts at different training steps: insert_skill, update_skill, and delete_skill. Figure 4 plots the proportion of each operation. At the beginning of training, insert overwhelmingly dominates, indicating that the model is primarily focused on populating the skill repository with new knowledge distilled from experience. As training progresses, however, update becomes increasingly frequent, while insert steadily declines. This suggests that the skill curator gradually moves from plain expansion of skills to refining existing skills. Meanwhile, delete remains a rel



<div style="text-align: center;"><img src="imgs/img_in_chart_box_686_550_1068_811.jpg" alt="Image" width="32%" /></div>


<div style="text-align: center;">Figure 4 | Behaviors of the skill curator w.r.t. skill operations during training.</div>


atively small fraction throughout training with a slightly growing trend, showing the effectiveness of rewarding conciseness of SKILLREPO. Instead, the dominant form of adaptation is to revise and consolidate previously acquired skills.

<div style="text-align: center;"><img src="imgs/img_in_chart_box_122_993_575_1284.jpg" alt="Image" width="38%" /></div>


<div style="text-align: center;">(a) Emergence of new markdown sections</div>


<div style="text-align: center;"><img src="imgs/img_in_chart_box_579_989_1065_1283.jpg" alt="Image" width="40%" /></div>


<div style="text-align: center;">(b) Emergence of meta-strategy skills</div>


<div style="text-align: center;">Figure 5 | Evolution dynamics of the curated skills under RL training.</div>


Skill Evolution Dynamics. Beyond aggregate performance, we examine how the skill repository evolves during RL training. We focus on two emergent phenomena: (i) new Markdown sections within individual skills, and (ii) higher-level meta-skills that capture reusable principles across tasks. Figure 5(a) shows that early in training, the curator tends to introduce generic sections such as additional guidance, tips, or recommendations, which often make skills more verbose without