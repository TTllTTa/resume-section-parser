# resume-section-parser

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

| 用例 | 覆盖点 |
|---|---|
| `test_stops_at_next_heading_without_colon` | 无冒号标题也能切断 |
| `test_heading_with_inline_content` | 「技能：Java」这种标题带内容 |
| `test_stops_at_colon_line` | 冒号结尾作为边界 |
| `test_missing_section_returns_empty` | 章节不存在返回空列表 |
| `test_extracts_basic_info` | 姓名/手机/邮箱 |
| `test_empty_text` | 空输入不抛异常 |

## 已知限制

- 不做表格解析（PDF 里表格提取出来的文本顺序会乱）
- 一个人有两段以上同类经历时，靠空行和标题切分，不保证完美
- 不识别英文简历
