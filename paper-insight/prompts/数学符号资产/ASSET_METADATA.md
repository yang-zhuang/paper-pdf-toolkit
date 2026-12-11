这是运行时动态数据，下面是一个 Math_Symbol 类资产的示例：

```xml
<target_asset_anchor>
  <asset_id>page_04_asset_008</asset_id>
  <category>Math_Symbol</category>
  <is_official>false</is_official>
  <locator></locator>
  <title>\theta</title>
  <generated_title></generated_title>
  <location_context>where \theta represents the model parameters.</location_context>
  <content_features>
    <feature>\theta</feature>
    <feature>model parameters</feature>
  </content_features>
  <page_region>Bottom</page_region>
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