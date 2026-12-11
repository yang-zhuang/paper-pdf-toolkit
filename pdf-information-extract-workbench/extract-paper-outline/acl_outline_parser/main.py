from reader import MongoOutlineReader

# ========== 可修改参数 ==========
BATCH_INDEX = 0
COMPLETED = True  # 可改为 False
# ==============================

# 初始化读取器
reader = MongoOutlineReader()

# 读取数据（自动保存文件）
print(f"正在从Mongo读取数据：batch={BATCH_INDEX}, completed={COMPLETED}")
data = reader.read(BATCH_INDEX, COMPLETED)

# 输出结果
print(f"\n🎉 读取完成！共获取 {len(data)} 条论文提纲数据")