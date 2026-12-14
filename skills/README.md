# AI 技能仓库

这里存放可以直接放进 Codex 使用的中文技能。

## 实验数据小助手

[`lab-data-helper`](./lab-data-helper/SKILL.md) 是为了让第一次使用 Codex 的人也能处理实验表格而准备的。

它会做这几件事：

- 用中文检查 CSV 表格中有没有空值、重复行和格式问题；
- 清理姓名、颜色等文本周围多余的空格；
- 按处理组计算数量、平均值、标准差、最小值和最大值；
- 计算把菌液从当前 OD600 稀释到目标 OD600 时，需要取多少菌液和多少稀释液；
- 根据菌落数、稀释倍数和涂布体积计算 CFU/mL。

它不会自动补写缺失数据，也不会把任意 OD600 直接当成固定的 CFU/mL。

## 最简单的用法

不需要自己运行命令。把下面对应的话复制给 Codex，再上传你的 CSV 文件：

```text
请使用 $lab-data-helper，用通俗中文检查我上传的数据表，并告诉我哪里需要修改。
```

```text
请使用 $lab-data-helper，按 treatment 分组，统计 height 的平均值和标准差。
```

```text
请使用 $lab-data-helper 计算：起始 OD600 是 1.05，目标 OD600 是 0.2，最终需要 10 mL，应如何配制？
```

```text
请使用 $lab-data-helper 计算：在 10^-5 稀释度下涂布 0.1 mL，长出 56 个菌落，原液是多少 CFU/mL？
```

## 如何在 Codex 中安装

把整个 `lab-data-helper` 文件夹复制到：

```text
C:\Users\你的用户名\.codex\skills\
```

重新打开 Codex 后，就可以使用 `$lab-data-helper`。

## 示例文件

[`lab-data-helper/examples/example_data.csv`](./lab-data-helper/examples/example_data.csv) 是一份可以直接试验的示例数据。

一组更完整的可复现测试位于 [`examples/demo/`](./lab-data-helper/examples/demo/)：

- 合成原始数据故意包含缺失值、重复行和多余空格；
- `evidence/` 保存程序实际生成的检查、清理、统计、OD600 稀释和 CFU 输出；
- [`课程笔记/04-实验数据技能测试记录.md`](../课程笔记/04-实验数据技能测试记录.md) 解释了每一步结果。

在仓库根目录运行：

```text
py -3 skills/lab-data-helper/scripts/lab_data.py inspect skills/lab-data-helper/examples/example_data.csv
```

按处理组统计株高：

```text
py -3 skills/lab-data-helper/scripts/lab_data.py summarize skills/lab-data-helper/examples/example_data.csv --group treatment --value plant_height --out height_summary.csv
```

## 使用原则

原始数据不会被覆盖，结果会另存为新文件。程序发现问题时会直接说明原因，不会偷偷删除数据。
