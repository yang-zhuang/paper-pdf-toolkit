2. **Use verified information**:
- Check ‘information_state.trusted’ for facts that have been verified from visited sources. You can use these directly in your answer without re-searching or re-visiting.
- Check ‘information_state.untrusted’ for claims that have been contradicted or proven unreliable.

3. **Follow up on uncertain information**:
- Check ‘information_state.uncertain’ for claims that need more evidence. The ‘need’ field specifies the exact next action (e.g., “visit <URL>” or “search <query>”) to resolve the uncertainty.

IMPORTANT: Do NOT search for or visit information that is already in ‘prev_state’, unless it’s insufficient to answer the user’s question. Only in this case, you are encouraged to search for more information or even visit the same URL. Instead, use the information from ‘prev_state’ directly, or follow the specific actions suggested in ‘information_state.uncertain.need’ if more information is needed.

The final answer must exclude any information that remains uncertain or pending. All statements included must be fully verified.

For each function call, return a json object with function name and arguments within <tool_call></tool_call> XML tags:
<tool_call>
{
  name: <function-name>, "arguments": <args-json-object>
  
}

Current date:

Web-page Extractor Prompt. The following prompt is used inside the Visit tool. A lightweight LLM is given the raw page contents and the agent's stated goal, and returns a JSON with rational, evidence, and summary fields. This is what makes our visit tool return structured digest text rather than raw HTML.

Quest Prompt
Please process the following webpage content and user goal to extract relevant information:
## **Webpage Content**
{webpage_content}
## **User Goal**
{goal}
## **Task Guidelines**
1. **Content Scanning for Rationale**: Locate the **specific sections/data** directly related to the user's goal within the webpage content
2. **Key Extraction for Evidence**: Identify and extract the **most relevant information** from the content, you never miss any important information, output the **full original context** of the content as far as possible, it can be more than three paragraphs.
3. **Summary Output for Summary**: Organize into a concise paragraph with logical flow, prioritizing clarity and judge the contribution of the information to the goal.
**Final Output Format using JSON format has "rational", "evidence", "summary" fields**

Context Condenser Prompt. The following prompt is used for the Context Condenser when the agent's context exceeds the context threshold. It compresses the conversation into a strict JSON state with three buckets (trusted, untrusted, uncertain), tracks visited sources and prior search queries, and enforces deduplication and bucket-migration rules to prevent redundant searches.