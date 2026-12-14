# AI 人工智能课程笔记（资源环境主题）

这是一个用于储存 AI 人工智能课程笔记的静态网站，采用清晰的侧边栏 + 内容区布局，方便随时查看和回顾。

> 本仓库是**第三次课程**的成果，作业二已完成上传与部署。

## 在线访问

GitHub Pages 地址（启用 Pages 后）：

`https://mahanzhang.github.io/ai-course-notes/`

## 内容概览

- 第一课：理论指导 —— 认识常见 AI、明确研究方向与课程目标
- 第二课：DeepSeek × Codex —— 工具协作、GitHub 注册与作业一上交
- 第三课：GitHub 使用教学 —— AI 应用笔记整理、上传并部署作业二
- 实用技能：中文实验数据助手 —— 检查表格、基础统计、OD600 稀释与 CFU 计算
- 扩展测试：[实验数据技能测试记录](./课程笔记/04-实验数据技能测试记录.md)

## AI 技能

[`skills/`](./skills/README.md) 文件夹保存可以直接放进 Codex 使用的中文技能。

目前包含：

- [`lab-data-helper`](./skills/lab-data-helper/SKILL.md)：用自然语言检查 CSV 数据、清理格式、按组计算平均值和标准差，以及计算 OD600 稀释配方和 CFU/mL。

使用说明和可直接复制的提示词都在 [`skills/README.md`](./skills/README.md)。

## 目录结构

```
ai-course-notes/
├── index.html          # 网站首页（含三次课程笔记）
├── styles.css          # 页面样式
├── script.js           # 导航与交互
├── skills/             # 可安装到 Codex 的 AI 技能
│   └── lab-data-helper/ # 面向初学者的中文实验数据助手
└── 课程笔记/            # 分课时笔记源文件
    ├── 01-第一课-理论指导与AI认知.md
    ├── 02-第二课-DeepSeek与Codex协作及GitHub入门.md
    ├── 03-第三课-GitHub使用教学与作业二部署.md
    └── 04-实验数据技能测试记录.md
```
