To control the complexity of the generated task, the question must follow the Conceptual Breadth, Logical Nesting and Exploration specified by the user:

Task Complexity Axes Table
| Axis Name | Level | Definition | Example |
|------|------|------|------|
| **Conceptual Breadth**| Simple | Involves a single domain or topic; solvable using 1 primary information source or conceptual framework. | A math word problem or a factual lookup from one source. |
| Moderate | Integrates 2--5 distinct subtopics or data sources that are weakly coupled; limited cross-domain reasoning. | A prompt combining two fields (e.g., a physics concept applied in a medical device context). |
| High | Requires synthesis across > 5 information sources or clearly disjoint domains (e.g., science, economics); reasoning depends on multiple perspectives. | "Analyze the environmental, economic, and political factors affecting renewable energy adoption in Asia." |
| **Logical Nesting** | Shallow | Single-step inference or direct retrieval; answer derived from one reasoning operation or query. | "What is the capital of X country?" or a single lookup query. |
| Intermediate | Multi-step reasoning (2 to 3 dependent sub-questions) where later steps depend on earlier intermediate results. | "Find the sales of Company A and Company B last year and determine who grew faster; then identify one reason for that difference." |
| Deep | Requires 4+ dependent reasoning steps or hierarchical planning (e.g., analysis → synthesis → evaluation → revision). | "Develop an evidence-backed investment strategy given current economic indicators, stress-test it against at least two historical scenarios and suggest contingency plans." |
| Low | Fully specified and unambiguous; prompt contains explicit goals, constraints, and evaluation criteria. | "Summarize the methodology of the referenced paper." The task is clear-cut. |
| Medium | Moderately open-ended (1--2 unspecified factors); requires limited prioritization among known aspects. | "Discuss the benefits and risks of AI in healthcare." Covers standard themes (privacy, accuracy, etc.). |
| High | Underspecified or exploratory; 3+ key factors unspecified, requiring clarification of objectives or creative reframing. | "I want to change careers to something with strong future growth---what should I consider?" The agent must clarify the criteria and explore multiple paths. |

FINAL OUTPUT FORMAT
一
Your final answer must be a single JSON object, and the entire JSON object must be wrapped inside <answer></answer> tags.
The JSON object must contain exactly four fields:
<answer>
{
    "proposed_question": "PLACEHOLDER_PROPOSED_QUESTION",
    "conceptual_breadth": "PLACEHOLDER_CONCEPTUAL_BREADTH",
    "logical_nesting": "PLACEHOLDER_LOGICAL_NESTING",
    "exploration": "PLACEHOLDER_EXPLORATION",
    "solution": {
        "PLACEHOLDER_SOLUTION"
    }
</answer>