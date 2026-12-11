### 结果输出 Schema：Prompt_Template

本次 Prompt_Template 资产必须严格输出以下 XML 结构。

#### found 输出结构

<prompt_asset status="found">
  <title><![CDATA[System Prompt Template]]></title>
  <context><![CDATA[We utilize the following prompt format for zero-shot reasoning:]]></context>
  <prompt><![CDATA[
<|im_start|>system
You are a helpful assistant. Always think step by step.
<|im_end|>
<|im_start|>user
Context: {context_document}
Question: {query_text}
<|im_end|>
  ]]></prompt>
</prompt_asset>

#### 字段说明

- `status`：固定为 `found`。
- `title`：页面中可见的模板标题。  
  如果页面中可见标题，则原样输出。  
  如果页面中没有可见标题，则输出空标签：

<title></title>

- `context`：紧邻 Prompt 模板上方的引入句。  
  必须来自页面实际可见文本。  
  如果包含特殊字符、多行文本或 XML 敏感字符，必须使用 CDATA。  
  如果页面中没有可见引入句，则输出空标签：

<context></context>

- `prompt`：完整 Prompt 模板原文。  
  必须使用 CDATA 包裹。  
  必须保留原始换行、缩进、占位符和特殊 Token。

#### not_found 输出结构

如果找不到目标 Prompt 模板，必须输出：

<prompt_asset status="not_found">
  <title></title>
</prompt_asset>

#### 输出限制

- 只输出最终 XML 结果；
- 禁止输出任何解释；
- 禁止输出任何前言；
- 禁止输出任何总结；
- 禁止输出 Markdown 代码块；
- 禁止新增字段；
- 禁止缺失字段；
- 禁止照抄 Schema 示例值。