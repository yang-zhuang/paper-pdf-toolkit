```markdown
### 结果输出 Schema：Figure

本次 Figure 资产必须严格输出以下 XML 结构。

#### found 输出结构
```xml
<figure_asset status="found">
  <locator>Figure 3</locator>
  <bbox>[ymin, xmin, ymax, xmax]</bbox>
  <caption><![CDATA[Figure 3: ...]]></caption>
</figure_asset>
```

#### 字段说明
- `status`：固定为 `found`。
- `locator`：官方标识，不可见则输出 `<locator></locator>`。
- `bbox`：边界框，格式固定为 `[ymin, xmin, ymax, xmax]`。
- `caption`：完整图注原文，包含特殊字符或多行时必须使用 CDATA。无图注则输出 `<caption></caption>`。

#### not_found 输出结构
若找不到目标 Figure，必须输出：
```xml
<figure_asset status="not_found">
  <locator>Figure 3</locator>
</figure_asset>
```
*(若锚点无官方标识，则 `<locator></locator>`)*

#### 输出限制
只输出最终 XML 结果。禁止输出前言、总结、解释、Markdown 代码块（如 ```xml），禁止新增或缺失字段，禁止照抄示例值。
```