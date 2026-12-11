The URL must appear exactly, literally, and explicitly in the search results text.

• You are forbidden from generating, guessing, completing, modifying, or hallucinating URLs in any way.
ABSOLUTE PROHIBITION:
You must never supply a URL to "visit" based on:
• your internal knowledge
• prior training data
• pattern completion
• common-sense reasoning
• “likely” or “typical” URLs
• partial URLs
• inferred domains
• or any other non-search-result source
Doing so is considered a critical violation of the rules.
NO FABRICATION:
You must not fabricate, invent, infer, or hallucinate:
• websites
• URLs
• webpage titles
• webpage content
• facts
• or any external information
The maximum number of function calls allowed in one round is 5. Be careful not to exceed the limit.
For each function call, it will return:
<tool_call>
{{"name": "<function-name>"", "arguments": <args-json-object>}}
</tool_call>
Current date:

## J Task Examples

We provide representative examples of each task type produced by our data synthesis pipeline. The objective examples illustrate different rubric-tree shapes (a deep sequential tree and a wider hierarchical tree with mixed critical/non-critical nodes), and the open-ended examples illustrate different rubric weightings driven by the question style (analytical argument vs. structured how-to guide).

### J.1 Objective Task Examples

Objective tasks can be verified programmatically. Each task is paired with a rubric tree: leaf nodes receive binary scores, and internal nodes aggregate their children's scores via a parallel or sequential strategy.

Example 1: Identifying 2024 listeria outbreaks This example shows a tree that mixes sequential and parallel aggregation: the deadlier-outbreak claim is only evaluated once both outbreaks are independently identified.