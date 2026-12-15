# 学术汇报内容组织 · 计划格式

使用 generate 或 adapt，提供 audience.role、audience.goal、audience.known_terms、duration_minutes、slide_count。给每页 notes 写实际能说出口的话，transition 写过渡，optional 标出超时时可删内容，defines 和 requires 分别列出本页介绍的概念与前置概念。避免讲稿重复标题和所有正文。

- 每页 duration_seconds 可指定整数秒。省略时按讲稿长度和图表分配余量，可填正数 weight。按最大余数取整。每页默认 pause_seconds 为 2。delivery.han_per_min 默认 230，words_per_min 默认 125，均为可调整假设。演讲估算不代表试讲。
- 问答不计入时长时设置 delivery.qa_outside=true，可将 qa、backup 页单列。问答计入总时长又不占幻灯页时，设置 delivery.reserve_seconds，并提供 questions。已有计时问答页时不要重复扣时。每个问题需有 question、answer、evidence_ids，至少准备一个追问结论边界的问题。任务指定不得另加一页时只使用讲稿备答。
- 示例片段
```json
{"audience":{"role":"学科外教师","goal":"判断适用范围","known_terms":[]},"duration_minutes":3,"delivery":{"reserve_seconds":30},"questions":[{"question":"能否推广到其他地点？","answer":"现有资料只覆盖一处。","evidence_ids":["scope"]}]}
```
- 检查 timing.json 的每页计划、估算、累计结束和预留。speaker.md 给演讲者，questions.json 留作答辩核对。超时先删冗余解释，避免靠提高语速勉强通过。

### 用一次计时检查排除两种问题

先为固定时长页锁定秒数，再保证每一页至少容纳发言和停顿。剩余秒数按权重分配。若总量仍不足，读 timing.json 的缺口并缩短次要说明。不要通过调高语速掩盖超时。逐页写 intent、strength，optional 最好是备注中能直接删去的一句，禁止删去关键条件。rehearsal.json 提供语速降低 15% 的估算和讲解次序。timing.json 列出局部时间差。questions 中可加 pages 指定与证据一致的现场回看页。单独排练提问、作答和换页，答案字数估算不含听众说话时间。若题目明确排除问答，写 delivery.omit_qa_reason 并引用相应要求。

组会可从一个未解决的差异切入，向同行解释对照与方法。评审汇报优先交代问题价值、已有证据及仍缺什么。跨学科报告先解释量纲、读图方式和证据强度。最后用一句话说明能支持的决定和仍不确定的问题。

## 执行约束与取证

将任务条件逐项抄入 brief 便于复核。按实际要求填写 slide_count、audience（与 audience.role 相同）、language、duration_seconds、require_template、required_files（相对输出路径列表）。可附上必须保留的内容和任务原文。要求不明确的项目留空并说明。输入目录中的所有文件会记录摘要，验证前再次检查。requirements.json 中未加入计划的资料需要逐一说明是否影响成品。原始计划存 author_plan.json，补全后的计划存 presentation_ir.json。返修从原始计划开始，避免重复搬运内容或锁死分配时间。

Word 正文和表格单元格文字可按 materials.json 的 paragraph 编号定位。Excel 按 sheet 和 cell，预览每表至多 1500 个单元格，公式仅读缓存。扫描页或图片引文设置 basis=visual，region 写成 [左,上,右,下] 四个 0 至 1 的小数，另写 PDF 物理页。此项需要视觉复核。无视觉工具时不可判定通过。表图中每个数字都要按类别与单位核对。若有可追踪原表，优先使用下方的 point_refs，表值无法确认时不要猜测。

## 通用字段

保留 seed 的 case_id、sources 与真实 sha256，必要时删去无关来源。增加 mode、title、output_stem（不带扩展名，默认 deck）、evidence 和 slides。已有稿只做局部编辑时使用 edits。生成时如有模板用 `"template":{"source_id":"S2"}`。只有题目许可默认设计时才用 allow_default_template=true。不得把实际案例改成 synthetic。

- 每条 evidence 包含 id、source_id、locator、quote、claim。quote 逐字来自材料，claim 是限定范围后的含义。locator 可用 PDF 的 page（物理页，1 起）、文本的 line_start 和 line_end、工作表的 sheet 和 cell、PPT 的 slide 和 shape_id 或 notes=true。截图或扫描页的可见标记可用 basis=visual、locator.region 和 PDF page，只记录实际能读到的标记，不伪造引语，必须人工或原生视觉复查。
- 每页指定唯一 id、role、title、layout、notes、evidence_ids。可加 key_message、bullets（字符串或带 text 和 evidence_ids 的对象）、citation、visuals 和 transition。母版从 0 起，默认 0。使用真实版式名。默认设计可用 Title Slide 和 Title and Content。讲稿需解释数据、条件、限制和过渡。以 slide_count 整数或 min/max 对象声明页数，确保与任务一致。任务规定的时长、语言和听众在最终审核时逐项对照。
- 选择最能改进理解的视觉证据。要对照数据时优先真实图表，展示原文结构时保留可信裁片。图表和表格必须带 evidence_ids，不能从示意图编造数值。缺值保留 null。普通图片用 kind=image、source_id。PDF 用 kind=pdf、source_id、page、crop。表格用 kind=table 和矩形 rows。图表用 kind=chart、type（column、bar、line 或 pie）、unit、categories、series。每个 series 有 name 和 values。例子如下，仅展示结构。

```json
{"kind":"chart","type":"column","categories":["A","B"],"series":[{"name":"Duration","values":[4,7],"point_refs":[{"category":"A","unit":"ms","evidence_id":"E1","anchor":"A 4 ms"},{"category":"B","unit":"ms","evidence_id":"E1","anchor":"B 7 ms"}]}],"unit":"ms","evidence_ids":["E1"],"caption":"Table 1"}
```

- body_idx、visuals[].idx 使用目标占位符编号。可用 body_box、visuals[].box、footer_box 覆盖位置，均为相对画布的 [左,上,宽,高]。必要时用 title_pt、body_pt、key_pt 调整字号，先精简次要文字。已有色彩语义用 point_colors 提供单系列的十六进制颜色（不带 #）。避免同一对象重复放置。缺资料用 uncertainty 数组，每项注明 detail 和 blocking。
- 保留原始 output_contract 的名称、类型和层级。额外字段可用 result_bindings 从生成结果映射，例如 `"result_bindings":{"pptx_path":"/artifact/presentation"}`。其他任务专属字段用 result_fields 给出有依据的实际值，不覆盖程序写入的状态和证据。输出按原契约收窄时，诊断另存 diagnostics.json。注意相对文件名和契约规定的绝对路径区别。需要额外文件时由 Agent 真实生成并在构建前放好。不要编造路径。
