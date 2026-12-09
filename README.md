# Agent 开发：BloomTutor × Classbook 最小版本

## 当前范围

现有首课五个主题、一个工具反馈轨迹演示、三道开放题、本地草稿、信心和提示标记、GitHub Issue 反馈与只读导入。首课源文件保留在 `01.md`，网站在 `classbook/`。不自动判分，不自动推进第二课。

## 本地预览

```bash
python3 -m http.server 8000 --bind 127.0.0.1 --directory Agent开发/classbook
```

浏览器打开 http://localhost:8000 。也可直接打开 classbook/index.html。
在远程 EC2 使用时需要 SSH 端口转发；不要为预览直接开放公网端口。
草稿仅存在当前浏览器、当前站点和教材版本下，换设备或清除浏览器数据不会保留；建议下载 JSON。

## 配置与构建

已配置公开反馈仓库 `Eanam/agent-development-classbook`，也可在答题区临时填写其他仓库。

```bash
python3 -m venv .venv
.venv/bin/pip install -r Agent开发/tools/requirements.txt
.venv/bin/python Agent开发/tools/build_course.py
.venv/bin/python .agents/skills/classbook/scripts/check.py Agent开发/classbook
```

构建脚本按现有首课结构映射，不会生成新教材。修改首课会改变版本号并启用新的答题草稿。
自定义 build.py 负责加载反馈脚本，刷新上游引擎前应保留这处扩展。

## 学习反馈

1. 在网页作答，点击“生成反馈 Issue”，再打开链接并在 GitHub 确认发布。
2. 长答案会下载 JSON；必须手动把它附加到 Issue 后发布。首次生成并不会自动发送。
3. 回到 Codex 说“同步 Agent 课程反馈”，按 feedback/WORKFLOW.md 导入、核验、评估和调整。
4. 如需本地导入导出的 JSON：`python3 Agent开发/tools/sync_feedback.py --file /path/feedback.json`。

相同提交 ID 与内容重复导入会跳过；相同 ID 内容被修改则拒绝，需保留旧记录并发起新作答。
feedback/ 只留在个人工作区，发布时仅部署 classbook/；反馈隐私取决于 Issue 仓库的可见性。

## 部署准备

已准备 `.github/workflows/pages.yml`，仅支持手动触发，不随推送自动发布。确认发布后，将 Settings → Pages 的 Source 设置为 GitHub Actions，再手动运行工作流。工作流仅上传 classbook/，不会上传教材源目录或反馈记录。

也可以仅上传 classbook/ 目录内容到独立网站仓库根目录，启用 Pages 的 main / root。
`.nojekyll` 已生成；路径均为相对路径。不要上传整个个人助理工作区。
在确定网站仓库、反馈仓库和可见性后再执行远端发布。

## 实施计划与后续

- [x] 首课网站及分步轨迹
- [x] 自动保存、反馈导出、Issue 链接与长内容回退
- [x] 只读导入、作者筛选、校验、去重及导师交接文档
- [x] 创建仓库 Eanam/agent-development-classbook 并配置反馈入口（现按用户要求公开）
- [ ] 用真实答案走通提交→导入→BloomTutor 评估
- [ ] 确认成品后发布 Pages
- [ ] 根据首轮反馈再扩展后续课程，而非先生成全部内容

上游：2248220hub/classbook_v1；本地安装的 classbook skill 含原始引擎、模板与文档。

## 从独立仓库使用

本仓库根目录即原工作区的 `Agent开发/`。独立克隆后，以上命令去掉 `Agent开发/` 前缀；从 2248220hub/classbook_v1 安装 classbook skill、从 Li-Evan/BloomTutor 安装 bloom-tutor 后即可让 Codex 接续。反馈交接规则见 AGENTS.md。

## 已执行验证

- Classbook 全页浏览器检查：0 错误、0 警告。
- 反馈协议单元测试 3 项通过：去重与冲突、数据拒绝、作者和 PR 筛选。
- 浏览器冒烟通过：草稿刷新恢复、JSON 往返、提交 ID 稳定、长答案附件回退、380px 布局、无 JS 异常。
- 仓库只读拉取成功，当前无真实反馈，因此尚未完成真实作答到导师调整的端到端验证。

## 线上站点

https://eanam.github.io/agent-development-classbook/

用户已选择将同一个仓库设为公开并启用 Pages。课程源码和 Issue 答题反馈均公开可见；本地草稿不会自动上传，需在 GitHub 确认发布。
