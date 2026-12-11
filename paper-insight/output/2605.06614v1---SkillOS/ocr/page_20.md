new_skill_insert: If there is no existing relevant skill, create new skill with desired skill name and content.
Parameters: {"type": "object", "properties": {"skill_name": {"type": "string", "description": "The name of the new skill to create.】，" "content": {"type": "string" "description": "The new skill.}}}", "description": "The�"
skill_update: If the existing skill can be improved, update the specific skill by its <skill_name>.
Parameters: {"type": "object", "properties": {"skill_name": {"type": "string", "description": "The name of the skill to update. Skill name must exist and exactly match the title of an existing skill.】，" "new_name": {"type": "string" "description": "The new skill name for the skill, which replaces the old name. If not provided, the skill name will remain unchanged.】，" "new_content": {"type": "string" "description": "The new content for the skill, which will replace the entire old content. Please ensure full content if provided. If not provided, the skill content will remain unchanged.}}}, "required": ["skill_name"]
Format the arguments as a JSON object.
skill_delete: Delete an existing skill by its title.
Parameters: {"type": "object", "properties": {"skill_name": {"type": "string" "description": "The name of the skill to delete.}}}, "required": ["skill_name"]
Format the arguments as a JSON object.

<div style="text-align: center;">Figure 8 | Tool call definition/signature of skill curator in Figure 7.</div>


You are an expert agent operating in the ALFRED Embodied Environment. Your task is to: {task_description}

## Past Relevant Skills
{retrieved_skills}

## Current Progress
Prior to this step, you have already taken {step_count} step(s). Below are the most recent {history_length} observations and the corresponding actions you took: {action_history}
You are now at step {current_step} and your current observation is: {current_observation}
Your admissible actions of the current situation are: {admissible_actions}

Now it's your turn to take an action.
You should first reason step-by-step about the current situation with the help of past relevant skills. This reasoning process MUST be enclosed within <think> </think> tags.
Once you've finished your reasoning, you should choose an admissible action for current step and MUST present it within <action> </action> tags.

<div style="text-align: center;">Figure 9 | Prompt for ALFWorld agent execution with relevant retrieved skills.</div>


You are a reasoning expert with access to a list of skills. Use the skills below to provide correct responses to user queries.

## Past Relevant Skills

{retrieved_skills}

## Problem

{question}

Please reason step by step, using the past relevant skills when helpful, and put your final answer within \boxed{}.

<div style="text-align: center;">Figure 11 | Prompt for agent execution in reasoning tasks with relevant retrieved skills.</div>


#### A.3. Prompt Used During Training

During the RL training process, a reward  $ r^{cnt} $ is assigned based on an external judge of Qwen3-32B to judge whether the curated skills are semantically meaningful and are likely to be useful for future tasks. We show the prompt to the external judge here.