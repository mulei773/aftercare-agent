"""只测纯文本，不能用于推算整次对话账单。"""
import os
from pathlib import Path
import sys
import tiktoken

# 首次运行需要获取公开词表。缓存放在当前虚拟环境里。
os.environ["TIKTOKEN_CACHE_DIR"] = str(Path(sys.prefix) / "token_cache")
encoder = tiktoken.get_encoding("cl100k_base")
samples = sys.argv[1:] or ["A001", "帮我查 A001 的物流", "hello world"]
for text in samples:
    ids = encoder.encode_ordinary(text)
    print(f"{text!r}  字符数={len(text)}  Token 数={len(ids)}  IDs={ids}")
    assert encoder.decode(ids) == text
