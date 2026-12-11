import re


def parse_outline_to_tree(text_output):
    """
    将大模型输出的文本提纲解析为嵌套的 JSON(Dict) 树状结构
    """
    pattern = re.compile(r"^\s*([\d\.]+)\s*\[(一|二|三)级\]\s*(.*?)\s*\((\d+):\d+\)")
    level_map = {"一": 1, "二": 2, "三": 3}

    result = []
    last_nodes = {}

    for line in text_output.strip().split('\n'):
        match = pattern.search(line)
        if not match:
            continue

        raw_index, level_str, title, page_str = match.groups()

        index = raw_index.strip('.')
        level = level_map[level_str]
        page = int(page_str)

        node = {
            "index": index,
            "title": title.strip(),
            "page": page,
            "level": level,
            "children": [],
            "content": ""
        }

        if level == 1:
            result.append(node)
            last_nodes[1] = node
        else:
            parent_level = level - 1
            if parent_level in last_nodes:
                last_nodes[parent_level]["children"].append(node)
            else:
                result.append(node)
            last_nodes[level] = node

    return result


def fill_tree_content(tree, ocr_pages):
    """
    按树层级递归填充 content：每个节点的 content 包含从自身标题
    到下一个同级节点标题之间的全部文本（含所有子节点的内容）。
    """
    total_pages = len(ocr_pages)

    def _find_title_pos(title, p_idx):
        """在指定页查找标题位置，返回 (char_idx, adjusted_p_idx)"""
        if p_idx >= total_pages:
            return -1, min(p_idx, total_pages - 1)
        return ocr_pages[p_idx].find(title), p_idx

    def _extract_text(start_p_idx, start_char, end_p_idx, end_char):
        """从 OCR 页面中截取 [start, end) 范围的文本"""
        if start_p_idx >= total_pages or start_p_idx < 0:
            return ""
        if start_p_idx > end_p_idx:
            return ocr_pages[start_p_idx][start_char:].strip()

        pieces = []
        if start_p_idx == end_p_idx:
            if end_char >= start_char:
                pieces.append(ocr_pages[start_p_idx][start_char:end_char])
            else:
                pieces.append(ocr_pages[start_p_idx][start_char:])
        else:
            pieces.append(ocr_pages[start_p_idx][start_char:])
            for p in range(start_p_idx + 1, end_p_idx):
                pieces.append(ocr_pages[p])
            pieces.append(ocr_pages[end_p_idx][:end_char])
        return "\n".join(pieces).strip()

    def _get_end_boundary(next_sibling):
        """根据下一个同级节点计算内容截止位置"""
        if next_sibling is None:
            return total_pages - 1, len(ocr_pages[total_pages - 1])

        end_p_idx = next_sibling["page"] - 1
        if end_p_idx >= total_pages:
            end_p_idx = total_pages - 1
            return end_p_idx, len(ocr_pages[end_p_idx])

        pos, end_p_idx = _find_title_pos(next_sibling["title"], end_p_idx)
        if pos == -1:
            return end_p_idx, len(ocr_pages[end_p_idx])

        # 向前跳过 markdown 标记（如 ### ）
        while pos > 0 and ocr_pages[end_p_idx][pos - 1] in '# \t':
            pos -= 1
        return end_p_idx, pos

    def fill_node(node, next_sibling=None):
        # 起始位置：当前标题之后
        start_p_idx = node["page"] - 1
        if start_p_idx < 0 or start_p_idx >= total_pages:
            return

        start_char = ocr_pages[start_p_idx].find(node["title"])
        if start_char != -1:
            start_char += len(node["title"])

        # 截止位置：下一个同级节点标题前
        end_p_idx, end_char = _get_end_boundary(next_sibling)

        node["content"] = _extract_text(start_p_idx, start_char, end_p_idx, end_char)

        # 递归处理子节点
        children = node.get("children", [])
        for i, child in enumerate(children):
            next_child = children[i + 1] if i + 1 < len(children) else None
            fill_node(child, next_child)

    for i, node in enumerate(tree):
        next_sibling = tree[i + 1] if i + 1 < len(tree) else None
        fill_node(node, next_sibling)

    return tree


def find_node_by_title(tree, keyword):
    """
    遍历树中所有节点，返回 title 包含给定关键词（忽略大小写）的节点。
    """
    keyword = keyword.lower()

    def _search(nodes):
        for node in nodes:
            if keyword in node["title"].lower():
                return node
            result = _search(node.get("children", []))
            if result:
                return result
        return None

    return _search(tree)


def preprocess_raw_ocr_data(raw_data):
    """
    将包含版面元素字典的原始嵌套列表，转换为干净的每页纯文本字符串列表。
    """
    clean_pages = []

    for page_elements in raw_data:
        page_texts = []
        for element in page_elements:
            if 'page_content' in element and element['page_content']:
                page_texts.append(element['page_content'])
        clean_pages.append("\n".join(page_texts))

    return clean_pages


def process_document_outline(llm_output, raw_ocr_data):
    """
    完整流水线：适配数据 -> 解析提纲 -> 内容注入
    """
    clean_ocr_pages = preprocess_raw_ocr_data(raw_ocr_data)
    tree_structure = parse_outline_to_tree(llm_output)
    final_tree = fill_tree_content(tree_structure, clean_ocr_pages)
    return final_tree
