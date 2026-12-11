import os
import json
import csv
from datetime import datetime
from pymongo import MongoClient
from settings import MONGO_URI, DB_NAME, COLLECTION_NAME, SAVE_FOLDER


class MongoOutlineReader:
    """
    从 MongoDB 读取 大模型筛选后的论文提纲结果
    支持：指定batch索引、completed状态、自动保存文件
    """

    def __init__(self):
        os.makedirs(SAVE_FOLDER, exist_ok=True)
        self.client = None

    # 连接MongoDB
    def _connect(self):
        self.client = MongoClient(MONGO_URI)
        return self.client[DB_NAME][COLLECTION_NAME]

    # 保存数据到文件(JSON+CSV)
    def _save(self, data, batch_idx, completed):
        if not data:
            print("⚠️ 无数据，无需保存文件")
            return

        ts = datetime.now().strftime("%Y_%m_%d_%H_%M_%S")
        filename = f"llm_outline_batch{batch_idx}_completed{completed}_{ts}"

        # 保存JSON
        with open(f"{SAVE_FOLDER}/{filename}.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # 保存CSV
        with open(f"{SAVE_FOLDER}/{filename}.csv", "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=data[0].keys())
            writer.writeheader()
            writer.writerows(data)

        print(f"✅ 文件已保存至：{SAVE_FOLDER}/")

    # 🔥 核心方法：读取数据
    def read(self, target_batch_index: int, completed: bool):
        try:
            coll = self._connect()
            # 筛选条件：字段存在 + completed状态
            query = {
                "outline": {"$exists": True, "$ne": None},
                "outline.llm_filtered": {"$exists": True, "$ne": None},
                "outline.llm_filtered.completed": completed
            }

            result = []
            for doc in coll.find(query):
                batches = doc["outline"]["llm_filtered"].get("batches", [])
                if target_batch_index >= len(batches):
                    continue

                batch = batches[target_batch_index]
                # 提取你需要的所有字段
                result.append({
                    "paper_id": str(doc["_id"]),
                    "title": doc.get("title", ""),
                    "pdf_url": doc.get("pdf_url", ""),
                    "batch_index": target_batch_index,
                    "completed": completed,
                    "prompt_filled": batch.get("prompt_filled", ""),
                    "candidate_headings_raw": batch.get("candidate_headings_raw", ""),
                    "model_output": batch.get("model_output", "")
                })

            self._save(result, target_batch_index, completed)
            return result

        except Exception as e:
            print(f"❌ 读取失败：{str(e)}")
            return []
        finally:
            if self.client:
                self.client.close()