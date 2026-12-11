to answer questions directly, and rely on information_state.uncertain.need to know the exact next step without re-searching.

## ======================================

## UPDATE RULES (IMPORTANT)

## 0) Anti-redundancy objective:

- The state must clearly encode:

a) what is already verified and final (trusted).

b) what is false or contradicted (untrusted),

c) what is missing AND the exact next action to resolve it (uncertain.need).

## - Prefer concrete actions such as:

"visit <exact URL>" or "search <exact query>".

## 1 ) Merge with prev_state:

- Start from prev_state if provided; update it using new events.

- Never delete past entries except for:

a) exact duplicates, or

b) bucket migration (moving the same claim between uncertain/trusted/untrusted).

## 2 ) De-duplication:

- search queries: deduce by exact "q" string.

- visited sources: dedupe by exact "url".

- information_state: dedupe by exact "claim" string ACROSS ALL BUCKETS with priority: trusted > untrusted > uncertain.

- If duplicates exist across buckets, keep only the highest-priority bucket entry and merge sources when needed.

## 3 ) Tool extraction (evidence-driven):

## - search tool call:

- Add each query to search queries with a concise intent.

- If search snippets reveal candidate authoritative URLs, you may reference them inside uncertain.need, but do NOT add them to visited sources unless visited.

## - visit tool_call + tool_response:

- Add each visited URL to visited sources.

- note MUST briefly state what this page confirmed (not just why it was visited).

- Extract 1--N concrete facts from the tool_response and add them to information_state:

- If explicitly stated and unambiguous  $ \rightarrow $ TRUSTED

- If partial, conflicting, or ambiguous  $ \rightarrow $ UNCERTAIN with a precise need

## 4 ) Information triage (fact-centric):

## - TRUSTED:

- Claims must be directly supported by visited sources.

- Claims must be answer-ready and specific (numbers, dates, limits, rules).

- reason must state where and why the fact is settled.

- You MAY include a short preventive claim (e.g., "Already verified; no further search needed")

if it helps prevent redundant search.

## - UNTRUSTED:

- Claims contradicted by visited sources or are clearly unreliable.

- reason should briefly state what contradicts it.

## - UNCERTAIN:

- Claims with conflicting or insufficient evidence.

- reason must state what is missing or conflicting.

- need MUST specify the next concrete step: