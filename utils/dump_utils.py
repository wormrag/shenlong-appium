"""
页面元素抓取与解析工具：
- 保存 driver.page_source 到 XML 文件
- 解析 XML 中的节点，提取常用属性生成 CSV 汇总
"""
from __future__ import annotations

import os
import csv
import time
import pathlib
import xml.etree.ElementTree as ET
from typing import List, Dict


def ensure_dir(path: str) -> None:
	pathlib.Path(path).mkdir(parents=True, exist_ok=True)


def timestamp() -> str:
	return time.strftime("%Y%m%d_%H%M%S")


def write_text(path: str, content: str, encoding: str = "utf-8") -> None:
	with open(path, "w", encoding=encoding) as f:
		f.write(content)


def save_page_source(driver, out_dir: str, name: str) -> str:
	"""保存当前页面源码为 XML 文件，返回文件路径。"""
	ensure_dir(out_dir)
	fn = f"{name}_{timestamp()}.xml"
	path = os.path.join(out_dir, fn)
	write_text(path, driver.page_source)
	return path


XML_ATTR_MAP = {
	"class": ["class", "className"],
	"resource_id": ["resource-id", "resourceId", "resourceid", "res"] ,
	"content_desc": ["content-desc", "contentDescription", "name", "label"],
	"text": ["text", "value"],
	"clickable": ["clickable"],
	"bounds": ["bounds"],
}


def _get_first_attr(attrs: Dict[str, str], keys: List[str]) -> str:
	for k in keys:
		if k in attrs and attrs[k] is not None:
			return attrs[k]
	return ""


def parse_nodes_to_rows(xml_path: str) -> List[Dict[str, str]]:
	"""解析 XML，提取常见属性，返回行列表。"""
	tree = ET.parse(xml_path)
	root = tree.getroot()
	rows: List[Dict[str, str]] = []

	def walk(node):
		attrs = node.attrib or {}
		row = {
			"class": _get_first_attr(attrs, XML_ATTR_MAP["class"]),
			"resource_id": _get_first_attr(attrs, XML_ATTR_MAP["resource_id"]),
			"content_desc": _get_first_attr(attrs, XML_ATTR_MAP["content_desc"]),
			"text": _get_first_attr(attrs, XML_ATTR_MAP["text"]),
			"clickable": _get_first_attr(attrs, XML_ATTR_MAP["clickable"]),
			"bounds": _get_first_attr(attrs, XML_ATTR_MAP["bounds"]),
		}
		# 仅保留有用信息的节点
		if any(row.values()):
			rows.append(row)
		for child in list(node):
			walk(child)

	walk(root)
	return rows


def write_csv(rows: List[Dict[str, str]], out_path: str) -> None:
	"""把 rows 写出为 CSV。"""
	ensure_dir(os.path.dirname(out_path) or ".")
	fields = ["class", "resource_id", "content_desc", "text", "clickable", "bounds"]
	with open(out_path, "w", newline="", encoding="utf-8-sig") as f:
		writer = csv.DictWriter(f, fieldnames=fields)
		writer.writeheader()
		for r in rows:
			writer.writerow({k: r.get(k, "") for k in fields})


