The rubric tree must evaluate general, property-based criteria, not fixed identities or single-candidate answers.

To emphasize:

The rubric tree must never force the solver toward one predetermined entity when multiple valid entities could satisfy the constraints.

Examples of disallowed rubric requirements:

“The major concert arena in New York City must be Madison Square Garden.”

“The solution must identify Franklin Templeton's XRP ETF as the correct ETF.”

“The override vote requirement must be exactly X votes.”

Instead, the rubric must evaluate compliance with the rule or selection criterion itself, such as:

choosing the entity that meets the highest/lowest specification defined in the constraints.

selecting any option that satisfies all stated conditions.

following the structural or procedural rule extracted from evidence.

## Rubric Tree Requirements:

Must be a tree-structured JSON object.

Every requirement in the rubric tree must correspond to (and be traceable back to) one or more constraints from STEP 3.

The rubric tree must not introduce any new requirements beyond those extracted from the constraints.

Each node must contain:

"description" --- what is being evaluated

"critical" --- whether the node is critical

"children" (optional) --- sub-criteria

"aggregation_strategy" (optional) --- sequential or parallel logic

- If the depth is more than 2, for non-leaf nodes, you should set a URL reference node for their father node. All the URL nodes should be critical nodes.

## STEP 5 --- Propose a Question

Using the rubric tree and gathered information:

Propose one clear, solvable, well-scoped question in natural language.

The question must be fully answerable using the previously gathered information and must satisfy all extracted constraints.

The question must have at least one feasible, evidence-grounded solution.

Every constraint that appears in the constraints list and the rubric tree must be explicitly

reflected in the natural-language question (except “nice-to-have” domain commonsense constraints).

## IMPORTANT NOTES:

If you identify any fixed single-candidate answers embedded in the rubric tree, you must re-evaluate the constraints and rebuild the rubric tree to eliminate such exclusivity.

This ensures that tasks which naturally allow multiple valid solutions are not incorrectly constrained to a single predetermined answer.

The proposed question must not require unbounded traversal or “complete enumeration” tasks. For example, avoid questions like: “How many airports in the United States accept the Digital ID feature?” which would require searching all airports nationwide, making the task unrealistic and impractical.

## STEP 6 --- Provide the Solution for the Question