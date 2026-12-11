### 结果输出 Schema：Table

本次 Table 资产必须严格输出以下 XML 结构。

#### found 输出结构

<table_asset status="found">
  <locator>Table 2</locator>
  <caption><![CDATA[Table 2: ...]]></caption>
  <table_html><![CDATA[
<table>
  <thead>
    <tr>
      <th>Method</th>
      <th>Accuracy</th>
    </tr>
  </thead>
  <tbody>
    <tr>
      <td>Baseline</td>
      <td>76.4</td>
    </tr>
  </tbody>
</table>
  ]]></table_html>
</table_asset>

#### 字段说明

- `status`：固定为 `found`。
- `locator`：Table 的官方标识。  
  如果页面中可见官方标识，则原样输出，例如 `Table 2`。  
  如果页面中不可见官方标识，则输出空标签：

<locator></locator>

- `caption`：完整表注原文。  
  如果表注中包含特殊字符、多行文本或 XML 敏感字符，必须使用 CDATA。  
  如果页面中没有可见表注，则输出空标签：

<caption></caption>

- `table_html`：目标 Table 的完整 HTML 结构。  
  必须使用 CDATA 包裹。  
  必须保留表格的行列结构、表头、合并单元格和空单元格。

#### not_found 输出结构

如果找不到目标 Table，必须输出：

<table_asset status="not_found">
  <locator>Table 2</locator>
</table_asset>

如果锚点中没有官方标识，则输出：

<table_asset status="not_found">
  <locator></locator>
</table_asset>

#### 输出限制

- 只输出最终 XML 结果；
- 禁止输出任何解释；
- 禁止输出任何前言；
- 禁止输出任何总结；
- 禁止输出 Markdown 代码块；
- 禁止新增字段；
- 禁止缺失字段；
- 禁止照抄 Schema 示例值。