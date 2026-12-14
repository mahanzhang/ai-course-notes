---
name: lab-data-helper
description: 用通俗中文处理常见实验 CSV 数据，包括检查表格、清理格式、分组统计、OD600 稀释计算和 CFU/mL 计算。用户上传数据表或询问这些计算时使用；不用于修改原始文件或编造缺失数据。
metadata:
  short-description: 面向初学者的中文实验数据助手
---

# 实验数据小助手

目标是把常见实验数据问题处理得简单、透明、可复核。优先用中文解释结果，少用术语。

## 开始前

1. 找到用户上传的 CSV 或 TSV 文件。如果没有文件而问题只是纯计算，直接计算即可。
2. 先看表头和前几行，不要假设列名。若列名含糊，指出实际列名并用一句话确认。
3. 原始文件保持不变，结果写到新文件；写入前检查是否已有同名文件。
4. 缺失值不能补成 0。无法识别的数据要列出来，不能静默删除。

## 常用处理

脚本位于 `scripts/lab_data.py`，只依赖 Python 标准库。Windows 上优先使用 `py -3`，必要时用 `python`。

- 检查表格：

  ```text
  py -3 scripts/lab_data.py inspect 数据.csv
  ```

- 清理空白字符和 `NA`、`nan` 等缺失标记：

  ```text
  py -3 scripts/lab_data.py clean 数据.csv --out 清理后.csv
  ```

- 按组计算数量、平均值和样本标准差：

  ```text
  py -3 scripts/lab_data.py summarize 数据.csv --group 分组列 --value 数值列 --out 统计结果.csv
  ```

- 计算 OD600 稀释配方：

  ```text
  py -3 scripts/lab_data.py dilute --start-od 1.05 --target-od 0.2 --final-ml 10
  ```

- 根据平皿菌落数计算原液 CFU/mL：

  ```text
  py -3 scripts/lab_data.py cfu --colonies 56 --dilution-factor 100000 --plated-ml 0.1
  ```

## 如何向用户解释

先给结论，再列关键数字。统计结果至少说明每组有多少个有效值，以及标准差是样本标准差。若有无效值，同时说明跳过了多少行及原因。

OD600 稀释遵循：

```text
取样体积 = 目标 OD / 起始 OD × 最终体积
稀释液体积 = 最终体积 - 取样体积
```

若起始 OD 低于目标 OD，不能通过加稀释液达到目标。OD600 不是通用 CFU/mL；本技能只能做体积换算。需要从 OD 推算 CFU 时，提醒用户按菌株和仪器建立校准曲线。

CFU/mL 计算遵循：

```text
CFU/mL = 菌落数 × 稀释倍数 ÷ 涂布体积(mL)
```

例如 `10^-5` 应输入为稀释倍数 `100000`。

## 输出要求

- 计算题：用 3 至 6 行说明公式、代入数字和结果。
- 表格任务：生成新文件，并用中文总结发现。
- 发现可疑数据：明确列出列名或行号，建议怎么改，但不要替用户猜。
- 不处理 Word、PDF 或图片中的表格时，先请用户导出或提供 CSV。

## 示例

`examples/example_data.csv` 包含处理组、重复号和株高。它只用于演示，不代表真实实验结论。仓库顶层的 `skills/README.md` 提供了可直接复制给 Codex 的提示词。
