from pymongo import MongoClient
from pymongo.errors import PyMongoError

# -------------------------- 配置 --------------------------
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "acl_anthology"
COLLECTION_NAME = "papers"
# ----------------------------------------------------------

def get_filtered_batches_by_index(
    target_batch_index: int,
    completed: bool,  # 现在变成必填参数，由外部传入 True / False
    mongo_uri: str = MONGO_URI,
    db_name: str = DB_NAME,
    collection_name: str = COLLECTION_NAME
):
    """
    可被外部模块调用的通用函数
    读取 outline.llm_filtered.batches 数据
    支持指定 completed 状态（True/False）

    Args:
        target_batch_index: 要获取的 batch 索引（必填）
        completed: 筛选 llm_filtered.completed 的值（必填，True/False）
        mongo_uri: MongoDB 连接串
        db_name: 数据库名
        collection_name: 集合名

    Returns:
        list[dict]: 符合条件的数据列表
    """
    client = None
    result_list = []

    try:
        client = MongoClient(mongo_uri)
        collection = client[db_name][collection_name]

        # 动态查询条件：completed 由外部传入
        query = {
            "outline": {"$exists": True, "$ne": None},
            "outline.llm_filtered": {"$exists": True, "$ne": None},
            "outline.llm_filtered.completed": completed  # 这里使用参数
        }

        documents = collection.find(query)

        for doc in documents:
            paper_id = str(doc.get("_id", ""))
            paper_title = doc.get("title", "")

            llm_filtered = doc["outline"]["llm_filtered"]
            batches = llm_filtered.get("batches", [])

            if target_batch_index >= len(batches):
                continue

            target_batch = batches[target_batch_index]

            result_list.append({
                "paper_id": paper_id,
                "title": paper_title,
                "completed": completed,
                "batch_index": target_batch_index,
                "batch_data": target_batch
            })

        return result_list

    except PyMongoError as e:
        print(f"MongoDB 错误：{str(e)}")
        return []
    except Exception as e:
        print(f"异常：{str(e)}")
        return []
    finally:
        if client:
            client.close()


# 本文件直接运行时的演示
if __name__ == "__main__":
    # 示例 1：查找 completed = True
    data = get_filtered_batches_by_index(target_batch_index=0, completed=True)

    # 示例 2：查找 completed = False
    # data = get_filtered_batches_by_index(target_batch_index=0, completed=False)

    print(f"共找到 {len(data)} 条数据")