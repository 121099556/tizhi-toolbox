---
name: tizhi-toolbox
description: >-
  体制技能工具箱——整合公文格式化、官方文档撰写、政府文书写作、格式转换、合规检查、去AI味的全流程统一技能包。
  基于 GB/T 9704-2012 国家标准，支持通知/请示/报告/函/纪要等24种公文类型。
  当用户提到「公文格式」「套格式」「写通知」「起草请示」「公文排版」「格式转换」
  「Markdown转公文」「去AI味」「公文检查」「标准化Word模板」「红头文件」等场景时触发。
version: 1.0.0
author: 体制技能工具箱整合项目
license: MIT
standard: GB/T 9704-2012
python: ">=3.10"
---

# 体制技能工具箱

## 技能概述

本技能整合了多家开源公文处理项目的核心能力，为体制内办公场景提供一站式公文处理解决方案。
支持从文档解析、格式标准化、内容撰写、合规检查到格式转换的完整工作流。

## 核心能力

### 1. 公文格式化 (optimize)
将已有 Word 文档排版为 GB/T 9704 标准格式：
- 标题：方正小标宋简体 小二号 居中
- 正文：仿宋_GB2312 三号 首行缩进2字符 1.25倍行距
- 一级标题「一、」：黑体 三号
- 二级标题「（一）」：楷体_GB2312 三号
- 自动修正编号层级、英文引号转中文、清理多余空格
- A4纸，页边距上3.7/下3.5/左2.8/右2.6 cm

### 2. 公文撰写 (generate)
支持24种公文类型的结构化撰写：
- 法定公文：通知、通报、报告、请示、批复、函、纪要、决定、通告、公告、意见、议案
- 事务文书：工作方案、工作计划、工作总结、简报、讲话稿、汇报材料、调研报告、倡议书、宣传稿、公开信、感谢信、信访回复、理论评论、政策解读
- 自动判断上行/下行/平行文关系，匹配对应语气和格式

### 3. 格式转换 (convert)
- Markdown 转公文 docx (md2docx)
- doc 转 docx
- 生成空白公文模板 (template)
- 样式学习：从标准文档提取排版样式生成自定义模板 (style-learn)

### 4. 合规检查 (check)
- GB/T 9704 格式合规性检查
- 文种使用规范性检查
- 常见格式错误识别（标题文种冲突、主送机关缺失、请示一文多事等）
- 输出问题清单和修复建议

### 5. 去AI味 (humanize)
检测并修复24种AI写作痕迹：
- 夸大象征意义、宣传性语言、肤浅的-ing分析
- 模糊归因、三段式法则、AI词汇、否定式排比
- 破折号过度使用、粗体过度使用、协作交流痕迹
- 注入真实个性和具体细节

## 使用方式

### 命令行调用

```bash
# 格式检查
python -m tizhi check <input.docx>

# 格式优化
python -m tizhi optimize <input.docx> -o <output.docx>

# 内容优化（润色+修订对比）
python -m tizhi optimize-content <input.docx> -o <output.docx>

# Markdown转公文
python -m tizhi md2docx <input.md> -o <output.docx>

# 生成模板
python -m tizhi template --type notice -o <template.docx>

# 去AI味
python -m tizhi humanize <input.docx> -o <output.docx>

# 一键格式修复
python -m tizhi fix-common <input.docx> -o <output.docx>

# 样式学习
python -m tizhi style-learn <standard.docx> --name my-template
```

### 路径选择决策

| 用户需求 | 关键词 | 命令 |
|----------|--------|------|
| 只改排版格式 | 排版/格式/标准化/套红头 | optimize |
| 润色文字内容 | 润色/改写/修改/措辞 | optimize-content |
| 从零生成公文 | 写/起草/生成 + 文种 | generate |
| 快速修复常见问题 | 规范一下/整理格式/一键修复 | fix-common |
| 检查是否合规 | 检查/审查/有没有问题 | check |
| 格式转换 | 转Word/Markdown转/模板 | md2docx/template |
| 去除AI痕迹 | 去AI味/人味/自然表达 | humanize |
| 学习自定义样式 | 学习排版/做成模板/按这个格式 | style-learn |

## 配置

通过 `config.yaml` 自定义格式规格、文种规则、输出偏好。
也可通过命令行参数 `--preset` 选择预设格式（国标/国企/省委/市委等）。

## 注意事项

1. 彩色文字会被统一为黑色，多余加粗会被清除（公文规范要求）
2. 编号与空格可能改写正文内容，建议先用 `check` 预览
3. 不编造法律法规、领导姓名、机构名称、数据等事实信息
4. 字体文件需自行安装（仿宋_GB2312、方正小标宋简体、楷体_GB2312）
5. WPS自带全部公文字体，用WPS打开免安装

## 依赖

- Python >= 3.10
- python-docx >= 1.0.0
- pyyaml >= 6.0
- lxml >= 4.9.0
