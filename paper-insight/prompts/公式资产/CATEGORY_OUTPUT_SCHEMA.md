### 结果输出 Schema：Core_Equation

本次 Core_Equation 资产必须严格输出以下 XML 结构。

#### found 输出结构

<equation_asset status="found">
  <locator>(5)</locator>
  <context><![CDATA[The objective function of the marginal likelihood is formulated as:]]></context>
  <latex><![CDATA[
\begin{aligned}
\mathcal{L}(\theta)
&= \mathbb{E}_{q_\phi(z|x)}[\log p_\theta(x|z)] \\
&\quad - D_{KL}(q_\phi(z|x) \parallel p(z))
\end{aligned}
  ]]></latex>
</equation_asset>

#### 字段说明

- `status`：固定为 `found`。
- `locator`：页面中可见的公式编号。  
  如果页面中可见官方编号，则原样输出，例如 `(5)`。  
  如果页面中不可见公式编号，则输出空标签：

<locator></locator>

- `context`：紧邻公式上方的引入句。  
  必须来自页面实际可见文本。  
  如果包含特殊字符、多行文本或 XML 敏感字符，必须使用 CDATA。  
  如果页面中没有可见引入句，则输出空标签：

<context></context>

- `latex`：公式本体的 LaTeX 表达式。  
  必须使用 CDATA 包裹。  
  不得包含公式编号。  
  不得包含美元符号。  
  不得包含 Markdown 代码块。

#### not_found 输出结构

如果找不到目标公式，必须输出：

<equation_asset status="not_found">
  <locator>Eq. (5)</locator>
</equation_asset>

如果锚点中没有官方编号，则输出：

<equation_asset status="not_found">
  <locator></locator>
</equation_asset>

#### 输出限制

- 只输出最终 XML 结果；
- 禁止输出任何解释；
- 禁止输出任何前言；
- 禁止输出任何总结；
- 禁止输出 Markdown 代码块；
- 禁止新增字段；
- 禁止缺失字段；
- 禁止照抄 Schema 示例值。