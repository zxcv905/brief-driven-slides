# 学术汇报内容组织 · 3.0

固定时长和页数下，需要兼顾听众理解、术语、过渡、答辩和证据。均分秒数容易遗漏局部超时。

入口 SKILL.md。依赖为 Python 3.10+、python-pptx（本机 1.0.2）、lxml、Pillow、XlsxWriter，推荐 jsonschema。Linux 使用现有 LibreOffice/soffice 和 Poppler 的 pdftoppm、pdftotext。Windows 仅在本地可信自建文件上可显式设置 P2_POWERPOINT=1 并使用现有 PowerPoint 与 pywin32。按运行环境探测，不安装、不联机。字体以实际渲染为准。

## 最小示例

examples 是纯文本合成例，包含输入、计划和任务说明。仅供开发，不能作为正式结果。进入包根目录，在可写的临时工作区设定互相独立的 W 和 O。下例使用相对路径，仅适用于可写的解压副本。

```sh
python run.py prepare --case examples/case.json --work W --out O
python run.py build --case examples/case.json --work W --out O --ir examples/ir.json
# 阅读成品并按 SKILL.md 的第 5 步填写 W/review.json
python run.py verify --case examples/case.json --work W --out O --review W/review.json
```

示意产物为 O/deck.pptx、deck.pdf、deck-pages/、deck-contact.png、result.json，以及核验记录。运行结果以当次日志为准。生成后先保留 incomplete。verify 通过才可标为 complete，退出 1 为仍未完成，退出 2 见 diagnostics.json。给不同版本指定不同输出目录。无法读取外链、宏、无法确定的引文、导出工具不足或复杂 Office 对象时保留原始文件，说明缺口。校验只证明被检查的项目，最终还需逐页核对。

## 开发验证

中文三页校园管理简报将 90 秒分为正文 70 秒和问答 20 秒，正文 18、32、20 秒。两个问题均带来源。把首页讲稿延长或把术语提前到解释之前，程序均报告异常。

### V2 与 V3 的本地模块对照

一份 90 秒的合成简报预留 20 秒答疑。将首屏权重降到 0.1 后，V2 分配 1、42、27 秒，首屏报超时。V3 分配 13、35、22 秒，均达到本例估算下限。没有真人试讲。

上述记录是自建材料的本地开发验证。未使用官方案例或未加载 Skill 的官方对照。详见 PLAN.md 和 SOURCES.md。
