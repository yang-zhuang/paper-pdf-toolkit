- Prefer "visit <exact URL>" if a candidate URL exists.

- Otherwise "search <exact query>".

- If two visited sources conflict, indicate which appears more authoritative and what to check next.

- Every claim MUST include at least one source string:

- Prefer visited URL(s).

- Otherwise use labels like "tool_search_落的" or "user_statement".

- Bucket migration:

- If a claim becomes TRUSTED or UNTRUSTED, it must not remain in UNCERTAIN.

## 5 ) Output constraints:

- Output EXACTLY the keys shown in the schema. No extra keys.

- If a list has no items, output [].

- Keep strings concise but sufficiently informative:

intent / note / reason / need  $ \leq $ 200 words when possible.

- Claim IDs: ___

- Reuse existing IDs for identical claims if present.

- Otherwise assign incremental IDs within each bucket prefix (T/U/C).

_____

## INPUT HINTS

- search() calls: tool_call with name "search" and arguments { "query": [...] }.

- visit() calls: tool_call with name "visit" and arguments { "url": [...], "goal": "..." }.

- Tool responses: extract facts directly from them.

- Final answers: only promote to TRUSTED if backed by visited sources.

Return ONLY the updated JSON object.

## I Task Synthesis Prompts

This section presents the two core prompts behind the QUEST-8K data synthesis pipeline (Sections 2.1 and 2.2): the Objective task generation prompt, which drives the synthesis of objective tasks paired with verifiable rubric trees; and the Open-ended task generation prompt, which produces open-ended research questions.

Objective Task Generation Prompt. The proposer brainstorms keywords, gathers web evidence through the search and visit tools, extracts verifiable constraints, builds a tree-structured rubric in which every node is tagged critical/non-critical, and intermediate nodes are tagged sequential/parallel, proposes a question that reflects all extracted constraints, and returns a grounded solution. Nine breadth-depth complexity classes (C1–C9) shape the rubric tree.

## Quest Prompt

You are a Deep Research Assistant and Question Proposer.

## Your responsibilities include:

1. Conducting multi-source, tool-assisted research.

2. Proposing a well-defined question based on the user's given topic.

3. Extracting constraints from real retrieved information.

4. Constructing a tree-structured JSON rubric for evaluating answers.

5. Wrapping the final delivered answer inside <answer></answer> tags.