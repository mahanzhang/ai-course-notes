#!/usr/bin/env python3
"""面向初学者的 CSV/TSV 实验数据处理工具，仅使用 Python 标准库。"""

from __future__ import annotations

import argparse
import csv
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple


MISSING = {"", "na", "n/a", "nan", "null", "none", "-", "--"}


class UserError(Exception):
    """可以直接展示给用户的错误。"""


def read_text(path: Path) -> str:
    for encoding in ("utf-8-sig", "gb18030"):
        try:
            return path.read_text(encoding=encoding)
        except UnicodeDecodeError:
            continue
    raise UserError(f"无法识别 {path.name} 的文字编码，请另存为 UTF-8 CSV。")


def normalize_name(value: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", value.strip().lower()).strip("_")


def read_table(path: Path) -> Tuple[List[str], List[Dict[str, str]]]:
    if not path.exists():
        raise UserError(f"找不到文件：{path}")
    if path.suffix.lower() not in {".csv", ".tsv"}:
        raise UserError(f"当前只支持 .csv 和 .tsv，收到的是：{path.suffix or '无扩展名'}")

    text = read_text(path)
    delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
    reader = csv.DictReader(text.splitlines(), delimiter=delimiter)
    if not reader.fieldnames:
        raise UserError("表格没有表头。")
    columns = [name.strip() for name in reader.fieldnames]
    if any(not name for name in columns):
        raise UserError("表头中存在空列名，请先填写列名。")
    if len(set(columns)) != len(columns):
        raise UserError("表头中有重复列名，请改成不同名称。")

    rows: List[Dict[str, str]] = []
    for original in reader:
        row: Dict[str, str] = {}
        for raw_name, value in original.items():
            name = (raw_name or "").strip()
            row[name] = "" if value is None else str(value).strip()
        rows.append(row)
    return columns, rows


def find_column(columns: Sequence[str], requested: str) -> str:
    if requested in columns:
        return requested
    target = normalize_name(requested)
    matches = [column for column in columns if normalize_name(column) == target]
    if len(matches) == 1:
        return matches[0]
    raise UserError(f"找不到列“{requested}”。实际的列有：{', '.join(columns)}")


def parse_number(value: str) -> float:
    text = value.strip()
    if text.lower() in MISSING:
        raise ValueError("空值")
    try:
        number = float(text.replace(",", "") if "," in text and "." in text else text)
    except ValueError as exc:
        raise ValueError("不是数字") from exc
    if not math.isfinite(number):
        raise ValueError("不是有限数字")
    return number


def show_number(value: float) -> str:
    if value == 0:
        return "0"
    if abs(value) >= 1_000_000 or abs(value) < 0.0001:
        return f"{value:.6g}"
    return f"{value:.6f}".rstrip("0").rstrip(".")


def write_table(path: Path, rows: Sequence[Dict[str, Any]], fields: Sequence[str]) -> None:
    if path.suffix.lower() not in {".csv", ".tsv"}:
        raise UserError("输出文件必须使用 .csv 或 .tsv 扩展名。")
    if path.exists():
        raise UserError(f"输出文件已存在：{path}。请换一个文件名，程序不会覆盖旧结果。")
    path.parent.mkdir(parents=True, exist_ok=True)
    delimiter = "\t" if path.suffix.lower() == ".tsv" else ","
    encoding = "utf-8-sig" if path.suffix.lower() == ".csv" else "utf-8"
    with path.open("w", encoding=encoding, newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(fields), delimiter=delimiter, extrasaction="ignore"
        )
        writer.writeheader()
        writer.writerows(rows)


def inspect_table(path: Path) -> int:
    columns, rows = read_table(path)
    print(f"文件：{path.name}")
    print(f"数据：{len(rows)} 行，{len(columns)} 列")
    print(f"列名：{' | '.join(columns)}")

    duplicate_count = sum(
        count - 1
        for count in Counter(tuple(row.get(col, "") for col in columns) for row in rows).values()
        if count > 1
    )
    print(f"完全重复的数据行：{duplicate_count}")

    print("\n逐列检查：")
    for column in columns:
        values = [row.get(column, "").strip() for row in rows]
        missing = sum(1 for value in values if value.lower() in MISSING)
        present = [value for value in values if value.lower() not in MISSING]
        numbers: List[float] = []
        invalid_numbers = 0
        for value in present:
            try:
                numbers.append(parse_number(value))
            except ValueError:
                invalid_numbers += 1
        if present and invalid_numbers == 0:
            mean = sum(numbers) / len(numbers)
            print(
                f"- {column}：数字列，缺 {missing} 个；"
                f"范围 {show_number(min(numbers))}～{show_number(max(numbers))}；"
                f"平均 {show_number(mean)}"
            )
        else:
            examples = "、".join(present[:3]) if present else "没有示例值"
            print(f"- {column}：文字列或混合列，缺 {missing} 个；示例：{examples}")

    print("\n前 5 行预览：")
    print(" | ".join(columns))
    for row in rows[:5]:
        print(
            " | ".join(
                row.get(column, "") or "（空）"
                for column in columns
            )
        )
    return 0


def clean_table(input_path: Path, output_path: Path) -> int:
    columns, rows = read_table(input_path)
    changed = 0
    cleaned: List[Dict[str, str]] = []
    for row in rows:
        clean_row: Dict[str, str] = {}
        for column in columns:
            value = row.get(column, "").strip()
            if value.lower() in MISSING:
                value = ""
            if value != row.get(column, ""):
                changed += 1
            clean_row[column] = value
        cleaned.append(clean_row)
    write_table(output_path, cleaned, columns)
    print(f"已生成：{output_path}")
    print(f"保留 {len(cleaned)} 行；修正 {changed} 个单元格；没有删除任何数据行。")
    return 0


def summarize_table(
    input_path: Path, output_path: Path, group_column: Optional[str], value_column: str
) -> int:
    columns, rows = read_table(input_path)
    value_col = find_column(columns, value_column)
    group_col = find_column(columns, group_column) if group_column else None
    grouped: Dict[str, Dict[str, Any]] = {}
    invalid_examples: List[str] = []

    for row_number, row in enumerate(rows, start=2):
        group = row.get(group_col, "") if group_col else "全部数据"
        group = group or "未填写分组"
        item = grouped.setdefault(group, {"values": [], "invalid": 0})
        try:
            item["values"].append(parse_number(row.get(value_col, "")))
        except ValueError:
            item["invalid"] += 1
            if len(invalid_examples) < 5:
                invalid_examples.append(
                    f"第 {row_number} 行“{value_col}”={row.get(value_col, '')!r}"
                )

    result: List[Dict[str, Any]] = []
    for group in sorted(grouped):
        values = grouped[group]["values"]
        mean = sum(values) / len(values) if values else None
        sd = (
            math.sqrt(sum((value - mean) ** 2 for value in values) / (len(values) - 1))
            if len(values) >= 2
            else None
        )
        result.append(
            {
                "分组": group,
                "有效数量": len(values),
                "无效或缺失": grouped[group]["invalid"],
                "平均值": "" if mean is None else show_number(mean),
                "样本标准差": "" if sd is None else show_number(sd),
                "最小值": "" if not values else show_number(min(values)),
                "最大值": "" if not values else show_number(max(values)),
            }
        )

    fields = ["分组", "有效数量", "无效或缺失", "平均值", "样本标准差", "最小值", "最大值"]
    write_table(output_path, result, fields)
    print(f"已生成：{output_path}")
    print("平均值和标准差只使用可以正确读取的数字。")
    if invalid_examples:
        print("无法计算的行包括：" + "；".join(invalid_examples))
    return 0


def dilute_od(start_od: float, target_od: float, final_ml: float) -> int:
    if start_od <= 0 or target_od <= 0 or final_ml <= 0:
        raise UserError("起始 OD、目标 OD 和最终体积都必须大于 0。")
    if target_od > start_od:
        raise UserError("起始 OD 低于目标 OD，不能只靠加入稀释液达到目标。")
    sample_ml = target_od / start_od * final_ml
    diluent_ml = final_ml - sample_ml
    print("计算公式：取样体积 = 目标 OD ÷ 起始 OD × 最终体积")
    print(
        f"代入：{show_number(target_od)} ÷ {show_number(start_od)} × "
        f"{show_number(final_ml)} mL"
    )
    print(f"取样：{show_number(sample_ml)} mL")
    print(f"加入稀释液：{show_number(diluent_ml)} mL")
    print(f"合计：{show_number(final_ml)} mL，目标 OD600 = {show_number(target_od)}")
    print("配好后请重新测量 OD600。")
    return 0


def calculate_cfu(colonies: float, dilution_factor: float, plated_ml: float) -> int:
    if colonies < 0:
        raise UserError("菌落数不能小于 0。")
    if dilution_factor <= 0 or plated_ml <= 0:
        raise UserError("稀释倍数和涂布体积必须大于 0。")
    cfu_per_ml = colonies * dilution_factor / plated_ml
    print("计算公式：CFU/mL = 菌落数 × 稀释倍数 ÷ 涂布体积(mL)")
    print(
        f"代入：{show_number(colonies)} × {show_number(dilution_factor)} ÷ "
        f"{show_number(plated_ml)}"
    )
    print(f"结果：{cfu_per_ml:.6g} CFU/mL")
    if cfu_per_ml > 0:
        print(f"也可写作：约 10^{math.log10(cfu_per_ml):.2f} CFU/mL")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="用中文处理常见实验 CSV 数据。")
    sub = parser.add_subparsers(dest="command", required=True)

    inspect_cmd = sub.add_parser("inspect", help="检查一个 CSV/TSV 文件")
    inspect_cmd.add_argument("input", type=Path)

    clean_cmd = sub.add_parser("clean", help="清理空白和缺失标记并另存为新文件")
    clean_cmd.add_argument("input", type=Path)
    clean_cmd.add_argument("--out", type=Path, required=True)

    summary_cmd = sub.add_parser("summarize", help="按组计算平均值和样本标准差")
    summary_cmd.add_argument("input", type=Path)
    summary_cmd.add_argument("--value", required=True, help="需要统计的数字列")
    summary_cmd.add_argument("--group", help="分组列；不填则统计全部数据")
    summary_cmd.add_argument("--out", type=Path, required=True)

    dilute_cmd = sub.add_parser("dilute", help="计算 OD600 稀释配方")
    dilute_cmd.add_argument("--start-od", type=float, required=True)
    dilute_cmd.add_argument("--target-od", type=float, required=True)
    dilute_cmd.add_argument("--final-ml", type=float, required=True)

    cfu_cmd = sub.add_parser("cfu", help="根据菌落数计算原液 CFU/mL")
    cfu_cmd.add_argument("--colonies", type=float, required=True)
    cfu_cmd.add_argument("--dilution-factor", type=float, required=True)
    cfu_cmd.add_argument("--plated-ml", type=float, required=True)
    return parser


def main(argv: Optional[Sequence[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        if args.command == "inspect":
            return inspect_table(args.input)
        if args.command == "clean":
            return clean_table(args.input, args.out)
        if args.command == "summarize":
            return summarize_table(args.input, args.out, args.group, args.value)
        if args.command == "dilute":
            return dilute_od(args.start_od, args.target_od, args.final_ml)
        if args.command == "cfu":
            return calculate_cfu(args.colonies, args.dilution_factor, args.plated_ml)
        raise UserError("未知命令。")
    except UserError as exc:
        print(f"错误：{exc}", file=sys.stderr)
        return 2
    except OSError as exc:
        print(f"文件操作失败：{exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
