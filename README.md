# 体制技能工具箱 (Tizhi Toolbox)

> 整合多家开源公文处理技能，面向体制内办公场景的统一技能包。
> 基于 GB/T 9704-2012 国家标准，支持公文格式化、撰写、转换、检查、去AI味全流程。

## 功能模块

| 模块 | 能力 | 来源整合 |
|------|------|----------|
| **格式格式化** | 字体/字号/行距/页边距/缩进标准化，编号自动修正，引号转换，空格清理 | gongwen-format-skill + format-xingwen-word + gongwen-skill |
| **公文撰写** | 24种文种决策、结构模板、人民日报风格表达、上行/下行/平行文规范 | official-document-skill + gongwen-skill |
| **格式转换** | Markdown转公文docx、doc转docx、模板生成、样式学习 | gongwen-skill + gongwen-format-skill |
| **合规检查** | GB/T 9704格式检查、内容规范检查、常见错误识别 | gongwen-skill + format-xingwen-word |
| **去AI味** | 24种AI写作模式检测与修复，人性化改写 | Humanizer-zh + official-document-skill |

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 命令行使用

```bash
# 格式检查
python -m tizhi check input.docx

# 格式优化（不改文字）
python -m tizhi optimize input.docx -o output.docx

# 内容优化（润色+修订对比版）
python -m tizhi optimize-content input.docx -o output.docx

# Markdown转公文
python -m tizhi md2docx input.md -o output.docx

# 生成公文模板
python -m tizhi template --type notice -o template.docx

# 去AI味
python -m tizhi humanize input.docx -o output.docx

# 一键格式修复
python -m tizhi fix-common input.docx -o output.docx
```

### 作为 Skill 加载

将本目录放入 Agent 的 skills 目录，系统会自动读取 `SKILL.md` 注册技能。

支持的 Agent 平台：
- Claude Code: `~/.claude/skills/`
- Cursor: `~/.cursor/skills/`
- WorkBuddy: `~/.workbuddy/skills/`
- 豆包: 技能目录

## 目录结构

```
tizhi-toolbox/
├── SKILL.md              # 技能入口（Agent加载时读取）
├── README.md             # 本文件
├── config.yaml           # 统一配置文件
├── requirements.txt      # Python依赖
├── engine/               # 核心引擎
│   ├── cli.py            # 统一CLI入口
│   ├── config.py         # 配置管理
│   ├── document/         # 文档处理（解析/格式化/转换/生成）
│   ├── writing/          # 写作辅助（文种/风格/模板/去AI味）
│   └── checker/          # 合规检查
├── rules/                # 规则配置（YAML）
├── prompts/              # 提示词模板
├── references/           # 参考文档
├── tests/                # 测试用例
└── examples/             # 示例文件
```

## 格式标准

默认遵循 **GB/T 9704-2012《党政机关公文格式》**：

| 要素 | 规范 |
|------|------|
| 标题 | 方正小标宋简体，小二号(18pt)，居中 |
| 正文 | 仿宋_GB2312，三号(16pt)，首行缩进2字符 |
| 一级标题 | 黑体，三号，「一、」格式 |
| 二级标题 | 楷体_GB2312，三号，「（一）」格式 |
| 三级标题 | 仿宋_GB2312，三号，「1.」格式 |
| 行距 | 1.25倍 |
| 页边距 | 上3.7/下3.5/左2.8/右2.6 cm |
| 纸张 | A4 |

可通过 `config.yaml` 或 `--preset` 参数自定义格式规格。

## 开源许可

MIT License。整合自以下开源项目：
- [pamelaaaaa1218/gongwen-format-skill](https://github.com/pamelaaaaa1218/gongwen-format-skill)
- [Liuxiangjian-ai/official-document-skill](https://github.com/Liuxiangjian-ai/official-document-skill)
- [linhut/gongwen-skill](https://github.com/linhut/gongwen-skill)
- [danxiaozhiren/format-xingwen-word-skill](https://github.com/danxiaozhiren/format-xingwen-word-skill)
- [op7418/Humanizer-zh](https://github.com/op7418/Humanizer-zh)
