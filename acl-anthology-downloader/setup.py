#!/usr/bin/env python3
"""ACL Anthology 论文下载工具"""

from setuptools import setup, find_packages

setup(
    name="acl-anthology-downloader",
    version="2.0.0",
    description="Download papers from ACL Anthology",
    packages=find_packages(),
    python_requires=">=3.8",
    install_requires=[
        "requests>=2.28.0",
        "beautifulsoup4>=4.11.0",
        "tqdm>=4.64.0",
        "pymongo>=4.6.0",
    ],
    entry_points={
        "console_scripts": [
            "acl-downloader=src.cli:main",
        ],
    },
)
