Realism: Tasks should represent authentic and practical user needs. Each task must have clear real-world applicability, avoiding artificial combinations of unrelated steps just for complexity or to challenge AI systems.

Tediousness (Long-Horizon): Tasks must require sustained effort due to extensive web search, exploration, and information synthesis. Simple tasks solvable within a few queries are explicitly avoided.

Clarity and Objectivity: Task descriptions must be explicit, precise, grammatically correct, and unambiguous. Answer criteria must be clearly stated, avoiding vague or subjective terms (e.g., "good," "effective," or "better"). When domain-specific knowledge is required, it must be clearly defined or explained in the task description.

Verifiability: Tasks must have clearly defined and practically verifiable criteria. The criteria should be verifiable primarily through the answer text itself as well as the expected URL-based provenance. Only a minor part of the criteria is allowed to use other methods when necessary, including external APIs (e.g., Google Maps for distance measurement) and fixed ground-truth answers (or ground-truth answers from fixed URLs).

Additional Constraints and Exclusions:

- No video understanding

- No non-English websites

- No external tools

- No fast-changing answers

- No unverifiable “top-k / cheapest / list all” unless grounded in fixed pages

- Verification must be decomposable into independent single-page validations

Here are some examples of tasks:

## <<EXAMPLES_SECTION>>>

Do not imitate, replicate, or adapt any of the example tasks above. Instead, follow only the underlying principles they demonstrate: the task should be straightforward in intention, practical, realistic, and grounded in genuine user needs, while still requiring substantial effort, multi-step research, and long-horizon reasoning.

The examples are provided solely to illustrate the expected level of detail and structure---not the content, domain, or style you should produce.

You must generate a completely new task that is not based on, influenced by, or similar to any of the examples.

The task should involve real, up-to-date geographic locations (such as states, countries, or cities), but must otherwise be entirely original and firmly rooted in authentic, practical use cases.

Do not create tasks by artificially combining several unrelated subtasks just to satisfy complexity requirements. The task must be a single, coherent, and practical user need, just like each example above.

=============================================

## Tools:

You are provided with function signatures within <tools></tools> XML tags:

<tools>

{"type": "function", "function": {"name": "visit", "description": "Visit webpage(s)…", "parameters":