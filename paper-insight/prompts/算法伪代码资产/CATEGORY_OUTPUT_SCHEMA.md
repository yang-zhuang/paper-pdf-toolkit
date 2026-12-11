### 结果输出 Schema：Algorithm

本次 Algorithm 资产必须严格输出以下 XML 结构。

#### found 输出结构

<algorithm_asset status="found">
  <locator>Algorithm 1</locator>
  <title><![CDATA[Group-Relative Policy Optimization]]></title>
  <content><![CDATA[
Require: Policy network \pi_\theta, dataset D
1: Initialize parameters \theta
2: for epoch = 1 to N do
3:    Sample batch B from D
4:    Compute relative rewards
5: end for
  ]]></content>
</algorithm_asset>

#### 字段说明

- `status`：固定为 `found`。
- `locator`：页面中可见的官方算法标识。  
  如果页面中可见官方标识，则原样输出，例如 `Algorithm 1`。  
  如果页面中不可见官方标识，则输出空标签：

<locator></locator>

- `title`：页面中可见的算法标题。  
  如果页面中可见算法标题，则原样输出。  
  如果页面中不可见算法标题，则输出空标签：

<title></title>

- `content`：完整伪代码内容。  
  必须使用 CDATA 包裹。  
  必须保留可见行号、缩进、换行、注释和控制流结构。

#### not_found 输出结构

如果找不到目标算法，必须输出：

<algorithm_asset status="not_found">
  <locator>Algorithm 1</locator>
</algorithm_asset>

如果锚点中没有官方标识，则输出：

<algorithm_asset status="not_found">
  <locator></locator>
</algorithm_asset>

#### 输出限制

- 只输出最终 XML 结果；
- 禁止输出任何解释；
- 禁止输出任何前言；
- 禁止输出任何总结；
- 禁止输出 Markdown 代码块；
- 禁止新增字段；
- 禁止缺失字段；
- 禁止照抄 Schema 示例值。