"""ACL Anthology 论文抓取模块"""

import re
import time

import requests
from bs4 import BeautifulSoup
from tqdm import tqdm

BASE_URL = "https://aclanthology.org/events/"


def clean_filename(name: str) -> str:
    """清理文件名中的非法字符"""
    return re.sub(r'[<>:"/\\|?*]', '_', name)


def fetch_paper_elements(venue: str, year: int, max_retries: int = 3) -> list:
    """获取指定会议年份的论文HTML元素列表（带重试机制）

    只负责从网页抓取HTML元素，不做任何解析。

    Args:
        venue: 会议名称（如 ACL, EMNLP）
        year: 年份
        max_retries: 最大重试次数（默认 3 次）

    Returns:
        BeautifulSoup元素列表
    """
    url = f"{BASE_URL}{venue.lower()}-{year}/"

    for attempt in range(max_retries):
        try:
            resp = requests.get(url, timeout=60)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "html.parser")

            elements = soup.find_all("div", class_="d-sm-flex align-items-stretch mb-3")
            if not elements:
                elements = soup.find_all("div", class_="card-body")

            return elements
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 指数退避：1, 2, 4 秒
                print(f"获取 {venue} {year} 论文元素时出错: {e}")
                print(f"等待 {wait_time} 秒后重试（第 {attempt + 1}/{max_retries} 次）...")
                time.sleep(wait_time)
            else:
                print(f"获取 {venue} {year} 论文元素时出错: {e}")
                print(f"已重试 {max_retries} 次，放弃抓取该年份")
                return []


def parse_paper_element(element, venue: str, year: int) -> dict | None:
    """从HTML元素中解析论文基本信息

    只负责解析HTML元素，提取标题和PDF URL。

    Args:
        element: BeautifulSoup元素对象
        venue: 会议名称
        year: 年份

    Returns:
        包含 title, pdf_url, venue, year 的字典，解析失败返回None
    """
    title_elem = element.find("strong") or element.find("a", class_="align-middle")
    if not title_elem:
        return None

    title = title_elem.get_text().strip()
    pdf_url = None

    for link in element.find_all("a", href=True):
        href = link["href"]
        text = link.get_text().lower()
        if "pdf" in text and href.endswith(".pdf"):
            pdf_url = href if href.startswith("http") else f"https://aclanthology.org{href}"

    if pdf_url:
        return {
            "title": title,
            "pdf_url": pdf_url,
            "venue": venue,
            "year": year,
        }
    return None


def fetch_paper_abstract(paper: dict, max_retries: int = 3) -> str | None:
    """获取论文摘要（带重试机制）

    只负责从论文页面抓取摘要。

    Args:
        paper: 包含pdf_url的论文字典
        max_retries: 最大重试次数（默认 3 次）

    Returns:
        摘要文本，失败返回None
    """
    pdf_url = paper["pdf_url"]
    # 去掉url后面的".pdf"
    base_url = pdf_url.rsplit(".", maxsplit=1)[0]

    for attempt in range(max_retries):
        try:
            resp = requests.get(base_url, timeout=30)
            resp.encoding = "utf-8"
            soup = BeautifulSoup(resp.text, "html.parser")

            abstract_tag = soup.select_one('.acl-abstract span')

            # time.sleep(0.05)

            if abstract_tag:
                return abstract_tag.get_text(strip=True)
            else:
                print(f"{paper['title']}没有摘要")
                return None
        except Exception as e:
            if attempt < max_retries - 1:
                wait_time = 2 ** attempt  # 指数退避：1, 2, 4 秒
                print(f"获取摘要失败 '{paper['title']}': {e}")
                print(f"等待 {wait_time} 秒后重试（第 {attempt + 1}/{max_retries} 次）...")
                time.sleep(wait_time)
            else:
                print(f"获取摘要失败 '{paper['title']}': {e}")
                return None


def collect_paper_info(
    venue: str,
    start_year: int,
    end_year: int,
    max_papers: int | None = None,
    fetch_abstract: bool = True,
    db=None,  # 新增：可选的数据库连接
) -> list[dict]:
    """收集论文信息（主入口函数）

    协调整个论文信息收集流程。

    Args:
        venue: 会议名称
        start_year: 起始年份
        end_year: 结束年份
        max_papers: 最大收集数量（在抓取时就限制，避免浪费）
        fetch_abstract: 是否获取摘要

    Returns:
        论文信息列表，每项包含 title, pdf_url, abstract_text, venue, year
    """
    venue = venue.upper()
    all_papers = []
    total_count = 0

    # 增量抓取：如果提供了db，只跳过已完成的论文
    completed_urls = set()
    if db is not None:
        from db import get_existing_papers
        completed_urls = get_existing_papers(db, venue, start_year, end_year, status="completed")
        print(f"数据库中已有 {len(completed_urls)} 篇完成论文，将只抓取新增和失败重试的部分")

    for year in tqdm(range(start_year, end_year + 1), desc="抓取论文列表"):
        elements = fetch_paper_elements(venue, year)

        for elem in tqdm(elements):
            # 检查是否达到数量限制
            if max_papers is not None and total_count >= max_papers:
                return all_papers

            # 解析基本信息
            paper = parse_paper_element(elem, venue, year)

            if paper is None:
                continue

            # 增量抓取：跳过已完成的论文（pending和failed状态会重新抓取）
            if paper["pdf_url"] in completed_urls:
                continue

            # 获取摘要（可选）
            if fetch_abstract:
                abstract = fetch_paper_abstract(paper)
                if abstract is None:
                    # 如果没有摘要，跳过这篇论文
                    continue
                paper['abstract_text'] = abstract

            all_papers.append(paper)
            total_count += 1

            # time.sleep(0.05)

    return all_papers
