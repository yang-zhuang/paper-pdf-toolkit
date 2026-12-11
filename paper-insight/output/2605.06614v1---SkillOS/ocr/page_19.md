### A. Prompts

In this section, we provide the full prompt templates used throughout different phases and components of our framework.

#### A.1. Prompt for Skill Curator

The following prompt templates demonstrate the input to the skill curator during training processes.

<div style="text-align: center;"><img src="imgs/img_in_image_box_126_412_1062_993.jpg" alt="Image" width="78%" /></div>


<div style="text-align: center;">Figure 7 | System prompt used for skill curator during training process.</div>


#### A.2. Prompt for Agent Executor

The following prompts are used for the frozen agent executor. These templates provide the agent with the current task description, a history of previous interactions, and a set of retrieved skills to guide its decision-making process. All prompts explicitly force chain-of-thought (CoT) (Wei et al., 2022b) reasoning.

For agent tasks including ALFWorld and WebShop, we follow GiGPO (Feng et al., 2025) and leverage its environment and prompt setting for inference.