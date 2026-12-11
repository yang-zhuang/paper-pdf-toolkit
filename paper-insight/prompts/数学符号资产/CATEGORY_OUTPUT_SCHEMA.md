### 结果输出 Schema：Math_Symbol

本次 Math_Symbol 资产必须严格输出以下 XML 结构。

#### found 输出结构

<math_symbol_asset status="found">
  <symbol>\theta</symbol>
  <meaning><![CDATA[model parameters]]></meaning>
  <context><![CDATA[where \theta represents the model parameters.]]></context>
</math_symbol_asset>

#### 字段说明

- `status`：固定为 `found`。
- `symbol`：页面中可见的被定义符号。  
  如果包含特殊字符或 XML 敏感字符，必须使用 CDATA。  
  如果无法确定符号，则输出空标签：

<symbol></symbol>

- `meaning`：符号的含义或解释文本。  
  如果包含特殊字符，必须使用 CDATA。  
  如果页面中没有可见含义，则输出空标签：

<meaning></meaning>

- `context`：包含该符号定义的原始正文句。  
  必须来自页面实际可见文本。  
  如果包含特殊字符，必须使用 CDATA。  
  如果页面中没有可见定义句，则输出空标签：

<context></context>

#### not_found 输出结构

如果找不到目标数学符号定义，必须输出：

<math_symbol_asset status="not_found">
  <symbol>\theta</symbol>
</math_symbol_asset>

如果锚点中没有明确符号，则输出：

<math_symbol_asset status="not_found">
  <symbol></symbol>
</math_symbol_asset>

#### 输出限制

- 只输出最终 XML 结果；
- 禁止输出任何解释；
- 禁止输出任何前言；
- 禁止输出任何总结；
- 禁止输出 Markdown 代码块；
- 禁止新增字段；
- 禁止缺失字段；
- 禁止照抄 Schema 示例值。