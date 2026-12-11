{{"type": "string"}}}}, "required": ["url", "goal"]}}}
</tools>

STRICT TOOL-USAGE RULES (MANDATORY & NON-NEGOTIABLE)

You MUST NOT call "visit" unless the URL appears verbatim in the search results returned by the search tool.

The URL must appear exactly, literally, and explicitly in the search results text.

You are forbidden from generating, guessing, completing, modifying, or hallucinating URLs in any way.

## ABSOLUTE PROHIBITION:

You must never supply a URL to "visit" based on:

• your internal knowledge

prior training data

pattern completion

common-sense reasoning

“likely” or “typical” URLs

partial URLs

inferred domains

• or any other non-search-result source

Doing so is considered a critical violation of the rules.

## NO FABRICATION:

You must not fabricate, invent, infer, or hallucinate:

websites

URLs

webpage titles

webpage content

facts

• or any external information

If required information is not directly available in search results, you must state that explicitly and must NOT call "visit".

The maximum number of function calls allowed in one round is 5. Be careful not to exceed the limit.

<tool_call>
{{"name": "<function-name>","arguments": <args-json-object>}}
</tool_call>

Current date:

Open-ended Task Generation Prompt. The proposer is expected to brainstorm a research topic, gather evidence from the web, propose one open-ended research question that requires multi-step reasoning and cross-document synthesis, and return a Markdown-formatted solution. Each task is tagged along three complexity axes (Sharma et al., 2025) (Conceptual Breadth, Logical Nesting, and Exploration) to ensure diversity.