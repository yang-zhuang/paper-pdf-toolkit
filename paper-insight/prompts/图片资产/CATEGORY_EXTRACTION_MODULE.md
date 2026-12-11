### 类别：图片还原 (Figure Reconstruction)

本次目标资产为 Figure。你需要从当前论文页面中定位锚点指定的单个 Figure，并提取其边界框与完整图注。

#### 定位与提取规则
1. 优先使用官方标识（如 `Figure 3`）定位。若无官方标识，结合 `location_context` 和 `page_region` 定位。
2. 提取范围仅包含：图片可视化主体 + 与该 Figure 直接关联的完整 Caption。
3. 严禁提取相邻正文、其他图表或页眉页脚。
4. `caption` 必须完整保留原始拼写、标点和换行，不得删减。

#### 字段提取说明
- `locator`：页面中可见的官方标识（如 `Figure 3`），不可见则留空。
- `bbox`：直接输出 `[ymin, xmin, ymax, xmax]`。若无法可靠定位图片实体，必须输出 not_found，严禁猜测坐标。
- `caption`：完整图注原文。

#### 未找到条件 (not_found)
若页面中不存在该图片实体、仅正文提及但图不在本页、或存在多个 Figure 无法唯一匹配，必须输出 not_found。

#### 禁止行为
禁止描述图片内容、解释流程、OCR额外文字，禁止输出 Markdown 代码块及任何解释性废话。