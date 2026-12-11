这是运行时动态数据，下面是一个 Terminology 类资产的示例：

```xml
<target_asset_anchor>
  <asset_id>page_01_asset_004</asset_id>
  <category>Terminology</category>
  <is_official>true</is_official>
  <locator></locator>
  <title>GRPO</title>
  <generated_title></generated_title>
  <location_context>We propose Group-Relative Policy Optimization (GRPO) to stabilize the reinforcement learning training process.</location_context>
  <content_features>
    <feature>Group-Relative Policy Optimization</feature>
    <feature>GRPO</feature>
  </content_features>
  <page_region>Top</page_region>
</target_asset_anchor>
```

说明：

- `asset_id`：用于工程链路追踪；
- `category`：当前资产类别；
- `is_official`：是否有官方标识；
- `locator`：官方标识；
- `generated_title`：匿名资产才使用，官方资产留空；
- `location_context`：仅用于定位，不能作为输出内容；
- `content_features`：仅用于核验特征；
- `page_region`：仅作为弱空间辅助。