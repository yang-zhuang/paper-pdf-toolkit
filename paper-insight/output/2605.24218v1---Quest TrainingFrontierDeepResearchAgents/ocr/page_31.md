A "valid rubric tree" must satisfy ALL of the following properties:

### ## 1. No duplicate or redundant nodes

The rubric tree must not repeat the same factual requirement in multiple nodes.

If the user only states a condition once, it should appear only once in the rubric tree.

Do not split a single requirement into multiple unnecessary sub-requirements.

✗ Example of what NOT to do:

User requires: "The director must have directed at least two films from 2017--2019."

Rubric tree incorrectly includes:

“At least one film in 2017”

"At least one film in 2018"

"At least one film in 2019"

• “Minimum two films total”

Correct:

Only one node: "Directed  $ \geq $2 films between 2017--2019."

### ## 2. No hard-coded specific answers

### [2.1] Content allowed in rubric tree:

• Facts explicitly stated in the question

(because the rubric must verify them)

• Facts explicitly listed in the constraints section

(because constraints define what counts as a correct answer)

Facts that are inherently unique by definition, including:

Questions with only one possible correct answer (e.g., “What is the capital of Ohio?”)

Questions involving a specific named item that must be checked (e.g., "CEO of Company A")

• Any factual value that is uniquely determined by the question itself, not invented by the solution.

These are NOT considered hard-coded answers.

[2.2] Content not allowed in rubric tree:

• Any fact that appears **only in the solution**

• Any fact that the question does NOT mention

• Any specific item names, numbers, or outcomes when the question expects

the model to *discover* them via reasoning or external search.

#### [2.3] Property-based vs. answer-based:

• Rubric nodes must check *properties* (e.g., "provide the capacity")

• They must NOT embed *expected answers* (e.g., “capacity must be 30”)

unless the question itself already states the number.

## 3. No "extra nodes" that do not originate from the question or constraints. Only constraints explicitly stated in the question may appear.

### ## 4. Leaf nodes must be atomic

Each leaf node must represent exactly one meaningful requirement from the question or constraints.

A leaf node may include multiple factual checks only when they belong to the same

requirement and are inseparable for evaluation (e.g., all parts of an emergency protocol that must jointly occur).

- A leaf node must not combine unrelated or logically independent conditions.

Each leaf node must be objectively verifiable (true/false).

### ## 5. Item count limitation

The rubric tree must not require evaluation of more than **5 separate items**

• "Find all" tasks-liked must be rejected unless the domain has a guaranteed correct items which are less than 5.