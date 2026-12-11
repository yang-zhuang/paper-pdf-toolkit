### 结果输出 Schema：Terminology

本次 Terminology 资产必须严格输出以下 XML 结构。

#### found 输出结构

<terminology_asset status="found">
  <abbreviation>GRPO</abbreviation>
  <full_name><![CDATA[Group-Relative Policy Optimization]]></full_name>
  <context><![CDATA[We propose Group-Relative Policy Optimization (GRPO) to stabilize the reinforcement learning training process.]]></context>
</terminology_asset>

#### 字段说明

- `status`：固定为 `found`。
- `abbreviation`：页面中可见的缩写词。  
  如果页面中可见缩写词，则原样输出，例如 `GRPO`。  
  如果无法确定缩写词，则输出空标签：

<abbreviation></abbreviation>

- `full_name`：页面中可见的完整英文全称。  
  如果包含特殊字符或 XML 敏感字符，必须使用 CDATA。  
  如果页面中没有可见全称，则输出空标签：

<full_name></full_name>

- `context`：包含该术语首次完整定义的原始正文句。  
  必须来自页面实际可见文本。  
  如果包含特殊字符、多行文本或 XML 敏感字符，必须使用 CDATA。  
  如果页面中没有可见定义句，则输出空标签：

<context></context>

#### not_found 输出结构

如果找不到目标术语，必须输出：

<terminology_asset status="not_found">
  <abbreviation>GRPO</abbreviation>
</terminology_asset>

如果锚点中没有明确缩写词，则输出：

<terminology_asset status="not_found">
  <abbreviation></abbreviation>
</terminology_asset>

#### 输出限制

- 只输出最终 XML 结果；
- 禁止输出任何解释；
- 禁止输出任何前言；
- 禁止输出任何总结；
- 禁止输出 Markdown 代码块；
- 禁止新增字段；
- 禁止缺失字段；
- 禁止照抄 Schema 示例值。