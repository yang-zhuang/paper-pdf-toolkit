from pymongo import MongoClient
from pymongo.errors import ConnectionFailure

# MongoDB 配置（与你提供的一致）
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "acl_anthology"
COLLECTION_NAME = "papers"


def get_unique_total_batches():
    """
    从MongoDB读取所有文档的 outline.llm_filtered.total_batches，容错处理异常字段，最终返回去重结果
    :return: 去重后的 total_batches 列表（有序）
    """
    # 1. 初始化MongoDB连接
    try:
        client = MongoClient(MONGO_URI)
        # 测试连接是否成功
        client.admin.command('ping')
        print("✅ MongoDB 连接成功")
    except ConnectionFailure:
        print("❌ MongoDB 连接失败，请检查服务是否启动")
        return []

    # 选择数据库和集合
    db = client[DB_NAME]
    collection = db[COLLECTION_NAME]

    # 存储所有有效 total_batches 的集合
    total_batches_list = []

    # 2. 遍历集合中所有文档
    print("🔍 开始遍历数据...")
    for paper in collection.find():
        # 容错1：检查是否存在 outline 字段
        if "outline" not in paper or not isinstance(paper["outline"], dict):
            continue

        outline_data = paper["outline"]
        # 容错2：检查 outline 中是否存在 llm_filtered 字段
        if "llm_filtered" not in outline_data or not isinstance(outline_data["llm_filtered"], dict):
            continue

        llm_filtered_data = outline_data["llm_filtered"]
        # 容错3：检查 llm_filtered 中是否存在 total_batches 字段
        if "total_batches" not in llm_filtered_data:
            continue

        # 容错4：校验数据类型为数字（int/float）
        total_batches = llm_filtered_data["total_batches"]
        if isinstance(total_batches, (int, float)):
            total_batches_list.append(total_batches)

    # 3. 去重（保持顺序）
    unique_batches = list(dict.fromkeys(total_batches_list))

    print(f"\n📊 统计完成：")
    print(f"- 有效 total_batches 总数：{len(total_batches_list)}")
    print(f"- 去重后数量：{len(unique_batches)}")
    print(f"- 去重结果：{unique_batches}")

    # 关闭连接
    client.close()
    return unique_batches


if __name__ == "__main__":
    # 执行主函数
    unique_result = get_unique_total_batches()