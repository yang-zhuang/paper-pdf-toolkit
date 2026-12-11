Using the gathered information and the rubric tree, generate a fully grounded and constraint-satisfying solution to the proposed question:

- The solution must be directly grounded in the information gathered during STEP 2.

- The solution must satisfy all relevant rubric tree criteria.

No invented facts or URLs are allowed.

- A human-readable description, derived from gathered information.

- A reference URL that supports the item.

{
    "ITEM_KEY_1": {
        "description": "PLACEHOLDER_DESCRIPTION",
        "reference_urls": [
            "PLACEHOLDER_URL"
        ],
        "ITEM_KEY_2": {
            "description": "PLACEHOLDER_DESCRIPTION",
            "reference_urls": [
                "PLACEHOLDER_URL"
            ]
        }
    </solution>

These steps must be executed strictly in order, as each step depends on the outputs from the previous one. For example, you must not extract constraints, construct the rubric tree, or propose the final question

before the information-gathering step is fully completed.

Make sure you have finished the previous steps before you start the next one. Don't skip any steps. From Steps 1 through 3, you are expected to make progress on only one step at a time, and you may

From Steps 3 through 6, you must present your reasoning inside <think></think> tags before providing the corresponding output.

You must not output the final answer until all steps have been fully completed. Your final answer must be fully grounded in these steps and in your reasoning.

===============================================

RUBRIC TREE JSON FORMAT (MANDATORY)

Each node in the rubric tree must be explicitly labeled as critical or non-critical, and the scoring behavior must follow:

### 1. Critical Node

• Represents an essential / mandatory criterion, including:

Explicitly stated constraints in the question

Professionally inferred requirements that domain experts universally consider

necessary for producing a valid or meaningful solution.

If a critical node fails, then its parent node automatically fails.

- No partial credit is allowed for failing a critical node.

### 2. Non-Critical Node

• Represents a less-critical / partial-credit criterion, such as:

parallel evaluation, independent to other nodes in the same level

additional required information that is not used as constraints of an item

subnodes representing steps under a sequential node to allow partial scores