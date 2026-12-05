# resume-section-parser

[![Python CI](https://github.com/TTllTTa/resume-section-parser/actions/workflows/ci.yml/badge.svg)](https://github.com/TTllTTa/resume-section-parser/actions/workflows/ci.yml)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB)](https://www.python.org/downloads/)

简历 PDF/DOCX 转成纯文本后，按关键词边界切成结构化章节。**零依赖，标准库即可运行。**

## 为什么会有这个

线上简历解析走第三方服务，但它经常超时或返回空结果——用户只能重新上传。于是加了一个本地兜底：远程失败时用这套规则解析，至少能返回结构化结果。

兜底方案的第一原则是**不能比主方案更容易挂**，所以：

- 不引模型、不引外部服务，只用 `re` 和字符串处理
- 不做花哨的字段推断，宁可缺失也不猜
- 一定能返回一个 dict，最差也有 `errorMessage`

## 它解决的坑：无冒号标题

真实简历里章节标题常写成「教育经历」而不是「教育经历：」。如果只认冒号，边界判断会失效，**后面的实习经历会被整段吞进教育经历**。

所以边界有两条规则，命中任意一条就切：

1. 这一行以 `：` 或 `:` 结尾
2. 这一行以另一个已知章节标题开头

## 用法

直接运行示例：

```bash
python parser.py sample-resume.txt
```

也可以从标准输入读取：

```bash
type sample-resume.txt | python parser.py -
```

输出示例（节选）：

```json
{
  "BASIC_INFO": {
    "name": "张三",
    "phone": "13800000000",
    "email": "zhang@example.com"
  },
  "EDUCATION": [
    "南京邮电大学 软件工程（本科） 2024.09 - 2028.06",
    "主修：数据结构、操作系统、计算机网络"
  ]
}
```

作为库调用：

```python
from parser import parse

result = parse(open("resume.txt", encoding="utf-8").read())
print(result["EDUCATION"])
```

输出结构：

```json
{
  "BASIC_INFO": {"name": "...", "phone": "...", "email": "..."},
  "SKILLS": ["..."],
  "EDUCATION": ["..."],
  "WORK_EXPERIENCE": ["..."],
  "INTERNSHIP_EXPERIENCE": ["..."],
  "PROJECT_EXPERIENCE": ["..."],
  "AWARDS": ["..."],
  "SELF_EVALUATION": ["..."]
}
```

## 测试

```bash
python -m unittest -v
```

当前共 7 项测试，覆盖章节边界、基本信息、空输入以及 CLI JSON 输出。GitHub Actions 会在 Python 3.10、3.11、3.12、3.13 上运行测试。

| 用例 | 覆盖点 |
|---|---|
| `test_stops_at_next_heading_without_colon` | 无冒号标题也能切断 |
| `test_heading_with_inline_content` | 「技能：Java」这种标题带内容 |
| `test_stops_at_colon_line` | 冒号结尾作为边界 |
| `test_missing_section_returns_empty` | 章节不存在返回空列表 |
| `test_extracts_basic_info` | 姓名/手机/邮箱 |
| `test_empty_text` | 空输入不抛异常 |
| `test_sample_file_outputs_json` | 命令行可直接运行并输出合法 JSON |

## 面试讲解

[INTERVIEW_GUIDE.md](INTERVIEW_GUIDE.md) 包含 30 秒项目介绍、2 分钟设计说明、常见追问和已知边界。面试时重点说明：

1. 为什么兜底解析不能引入模型或外部服务。
2. 如何用“冒号结尾或下一个章节标题”识别无冒号标题。
3. 为什么宁可返回空章节，也不做不确定的字段推断。

## 已知限制

- 不做表格解析（PDF 里表格提取出来的文本顺序会乱）
- 一个人有两段以上同类经历时，靠空行和标题切分，不保证完美
- 不识别英文简历
