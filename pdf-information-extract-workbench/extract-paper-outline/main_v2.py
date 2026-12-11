from pymongo import MongoClient
from pymongo.errors import ConnectionFailure, PyMongoError

# ------------------- 配置信息 -------------------
MONGO_URI = "mongodb://localhost:27017"
DB_NAME = "acl_anthology"
COLLECTION_NAME = "papers"

def get_valid_heuristic_data():
    """
    提取有效数据：仅返回包含 heuristic_candidates 的文档
    返回格式：列表 [{"_id": "文档ID字符串", "heuristic_candidates": 字典数据}, ...]
    无数据/字段缺失的文档会自动过滤
    """
    valid_data = []  # 存储最终结果，用于后续更新
    client = None

    try:
        # 连接MongoDB
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command('ping')
        db = client[DB_NAME]
        collection = db[COLLECTION_NAME]

        total_docs = collection.count_documents({})
        print(f"📊 集合总文档数：{total_docs}")

        # 遍历提取有效数据
        for doc in collection.find():
            # 安全获取嵌套字段
            outline = doc.get("outline", {})
            heuristic_candidates = outline.get("heuristic_candidates")

            # 仅保留：有数据 且 非空字典 的条目
            if heuristic_candidates and isinstance(heuristic_candidates, dict):
                valid_data.append({
                    # 转换为字符串，方便后续数据库更新
                    "_id": str(doc["_id"]),
                    "heuristic_candidates": heuristic_candidates
                })

        print(f"✅ 有效数据条数（含_id+heuristic_candidates）：{len(valid_data)}")
        return valid_data

    except ConnectionFailure:
        print("❌ MongoDB 连接失败！")
        return []
    except PyMongoError as e:
        print(f"❌ MongoDB 异常：{str(e)}")
        return []
    finally:
        if client:
            client.close()

# ------------------- 调用示例 -------------------
if __name__ == "__main__":
    from langchain.messages import HumanMessage, SystemMessage
    from langchain_openai import ChatOpenAI

    inference_server_url = "http://localhost:8000/v1"

    llm = ChatOpenAI(
        model="Qwen3-4B-Instruct-2507-outline-sft",
        api_key="your api key goes here",
        base_url=inference_server_url,
        max_tokens=20480,
        temperature=0.1,
    )


    # 获取可用于更新的核心数据
    update_ready_data = get_valid_heuristic_data()

    使用大模型从第几个batch的通过启发规则提取的候选提纲中挑选真正的提纲 = 0

    # 打印查看（验证数据）
    print("\n===== 待更新数据列表 =====")
    for item in update_ready_data:
        _id = item["_id"]
        heuristic_candidates = item["heuristic_candidates"]

        # 得到prompt
        llm_prompt_template = heuristic_candidates['llm_prompt_template']

        batches_for_llm_outline_filter = heuristic_candidates['batches_for_llm_outline_filter']

        # 得到输入数据：历史上下文提纲
        if 使用大模型从第几个batch的通过启发规则提取的候选提纲中挑选真正的提纲 == 0:
            历史上下文提纲 = ''
        else:
            # 还没有处理
            pass

        # 得到输入数据：当前候选提纲
        当前候选提纲markdown格式list = []
        当前候选提纲原始格式list = []
        for xxx in batches_for_llm_outline_filter[使用大模型从第几个batch的通过启发规则提取的候选提纲中挑选真正的提纲]['page_candidate_outline_blocks']:
            markdown_preview_for_llm = xxx['markdown_preview_for_llm']

            当前候选提纲markdown格式list.append(markdown_preview_for_llm)

            heuristic_candidate_headings = xxx['heuristic_candidate_headings']

            for yyy in heuristic_candidate_headings:
                candidate_heading_text = yyy['candidate_heading_text']

                当前候选提纲原始格式list.append(candidate_heading_text)

        当前候选提纲markdown格式 = "\n\n".join(当前候选提纲markdown格式list)

        当前候选提纲原始格式 = '\n\n'.join(当前候选提纲原始格式list)

        # 填充prompt
        prompt = llm_prompt_template.replace('{历史上下文提纲}', 历史上下文提纲).replace('{当前候选提纲}', 当前候选提纲markdown格式)

        # TODO：请求大模型
        messages = [HumanMessage(content=prompt)]
        content = llm.invoke(messages).content

        # TODO:将数据写回数据库，注意当前读取用的数据库字段是： outline.heuristic_candidates
        # 但是我想用在 outline下面再起一个字段，需要与heuristic_candidates区别，表示的是使用大模型挑选的，但是需要与heuristic_candidates里面的batch数据对应起来

        # 保存的时候需要保存一下信息：填充实际数据的prompt、当前候选提纲原始格式、模型输出、所使用的模型名称