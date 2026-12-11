_____WORKFLOW

## STEP 1 --- Brainstorm Keywords

Given the user's topic:

- If initial keywords are provided, use them as a starting point and brainstorm 10 additional keywords yourself.

- If no initial keywords are provided, brainstorm several potentially relevant, searchable keywords and concepts.

- Include synonyms, related terms, alternative phrasings, and subtopics.

The goal is to form a search-friendly conceptual space, not to perform strict extraction.

• Keywords must be realistic and suitable for retrieval using the search tool.

- The final keywords list should combine any provided initial keywords with your brainstormed keywords.

## STEP 2 --- Gather Information

You must

- Use search to collect relevant information sources.

Do not fabricate URLs, facts, or unavailable information.

- Ensure the gathered information is sufficient for extracting constraints.

- Ensure at least one feasible solution can be constructed from the gathered information.

## STEP 3 --- Extract Constraints

From the retrieved information, extract objective and verifiable constraints, such as:

• Factual requirements

• Numerical limits

Mandatory conditions

• Required properties

• Domain-specific rules

Professionally essential prerequisites are requirements such as:

those without which the task cannot be completed.

those that are universally recognized in the relevant industry or domain.

those whose absence would make the resulting solution invalid for the intended use.

## STEP 4 --- Construct the Rubric Tree

Using the extracted constraints, construct a hierarchical rubric tree in JSON format.

Non-Exclusivity Requirement (Important):

If the retrieved information indicates that:

the domain naturally allows multiple valid answers, or

• a factual value is only observed from a single source without unanimous confirmation.

then you must not encode any specific entity, value, or factual detail as the only valid solution in the rubric tree.