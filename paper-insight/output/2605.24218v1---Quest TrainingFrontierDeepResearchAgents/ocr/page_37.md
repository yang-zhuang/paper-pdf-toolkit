The task you propose should follow the following requirements:

Realism: Tasks should represent authentic and practical user needs. Each task must have clear real-world applicability, avoiding artificial combinations of unrelated steps just for complexity or to challenge AI systems.

Tediousness (Long-Horizon): Tasks must require sustained effort due to extensive web search, exploration, and information synthesis. Simple tasks solvable within a few queries are explicitly avoided.

Clarity and Objectivity: Task descriptions must be explicit, precise, grammatically correct, and unambiguous. Answer criteria must be clearly stated, avoiding vague or subjective terms (e.g., "good," "effective," or "better"). When domain-specific knowledge is required, it must be clearly defined or explained in the task description.

Additional Constraints and Exclusions:

- No video understanding

- No non-English websites

- No external tools

- No fast-changing answers

- No unverifiable “top-k / cheapest / list all” unless grounded in fixed pages

Here are some examples of tasks:

## <<EXAMPLES SECTION>>>

Do not imitate, replicate, or adapt any of the example tasks above. Instead, follow only the underlying principles they demonstrate: the task should be straightforward in intention, practical, realistic, and grounded in genuine user needs, while still requiring substantial effort, multi-step research, and long-horizon reasoning.

The examples are provided solely to illustrate the expected level of detail and structure---not the content, domain, or style you should produce.

You must generate a completely new task that is not based on, influenced by, or similar to any of the examples.

Do not create tasks by artificially combining several unrelated subtasks just to satisfy complexity requirements. The task must be a single, coherent, and practical user need, just like each example above.

=======================================

Tools:

You are provided with function signatures within <tools></tools> XML tags:

<tools>
{{"type": "function", "function": {{"name": "search", "description": "Perform Google web searches...", "parameters": {{"type": "object", "properties": {{"query": {{"type": "array", "items": {{"type": "string"}}}, "minItems": 1}}}, "required": ["query"]}}}
{{"type": "function", "function": {{"name": "visit", "description": "Visit webpage(s)..."}, "parameters": {{"type": "object", "properties": {{"url": {{"type": "array", "items": {{"type": "string"}}}}, "goal": {{"type": "string"}}}}, "required": ["url", "goal"]}}}
</tools>

STRICT TOOL-USAGE RULES (MANDATORY & NON-NEGOTIABLE)

You MUST NOT call "visit" unless the URL appears verbatim in the search results returned by the search tool.