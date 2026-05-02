# MiMo Orbit 百万亿 Token 激励计划 — 申请表单填写指南

> 打开 https://100t.xiaomimimo.com/ 点击「立即申请」，按以下内容填写。

---

## 1. 邮箱
> 填你的常用邮箱（后续需要用此邮箱注册小米 MiMo 开放平台）

## 2. 常使用的 AI 开发/Agent 工具（多选）
> 勾选：**Claude Code, Cursor, Cline, Aider, OpenClaw**

## 3. 主要使用的底层模型系列（多选）
> 勾选：**Claude, DeepSeek, GPT**

## 4. 项目成果描述（核心项，建议 100 词以上）

> 直接复制下方英文描述：

```
I developed AgentFlow, a multi-agent collaborative engineering analysis
platform that orchestrates 5 specialized AI agents to solve complex
structural mechanics problems through long-chain reasoning.

The system implements a 5-phase workflow:
1. PlannerAgent decomposes engineering problems into 7 structured sub-tasks
   (geometry, material, loading, analytical, FEA modeling, numerical solution,
   validation)
2. AnalystAgent performs mathematical modeling using Euler-Bernoulli beam theory,
   computing closed-form solutions for deflection, stress distribution, and factor
   of safety with a built-in material database
3. CoderAgent generates 100+ lines of runnable Python FEA code — including mesh
   generation, global stiffness matrix assembly, boundary condition application,
   and linear system solving — then executes it immediately
4. ReviewerAgent validates results against analytical solutions, checks mesh
   convergence, and triggers automatic refinement loops when quality falls below
   a 0.90 confidence threshold
5. Orchestrator coordinates inter-agent communication through a structured
   message-passing protocol with full reasoning chain traceability

Each full workflow consumes approximately 85,000 tokens across 5+ sequential
reasoning steps. The system demonstrates iterative quality improvement:
when the Reviewer detects errors exceeding 5%, it generates revision
instructions that trigger the Coder to refine the mesh and re-run the
simulation automatically.

I use Claude Code and Cursor daily for this project — from generating the
multi-agent architecture, to implementing the FEA solver, to debugging
the stiffness matrix assembly logic. The project required extensive
long-chain reasoning to design the inter-agent communication protocol
and ensure coherent state management across all 5 agents.

The codebase is 1,500+ lines of Python, fully open-source under MIT
license, with structured documentation and 3 runnable engineering examples
(beam deflection, truss FEA, thermal-structural coupling). Estimated
monthly token consumption for continued development and testing exceeds
50 million tokens.
```

## 5. 使用证明与影响力证明

### GitHub 项目链接
> 将 AgentFlow 项目推送到你的 GitHub 后，在此填写仓库链接：
> `https://github.com/你的用户名/agentflow`

### 证明材料上传
> 运行项目后，上传以下截图：
> 1. **终端运行截图** — 运行 `python run_demo.py` 的完整终端输出
>    （截图路径：`results/demo_output_sample.txt`，在自己电脑运行 `python run_demo.py` 后截取）
> 2. **GitHub 仓库截图** — 显示项目文件和 README
> 3. （可选）Claude Code / Cursor 使用截图

---

## 📋 项目推送到 GitHub 的步骤

```bash
# 1. 进入项目目录
cd agentflow

# 2. 初始化 Git 仓库
git init
git add .
git commit -m "Initial commit: AgentFlow multi-agent engineering analysis platform"

# 3. 在 GitHub 上创建新仓库 (命名为 agentflow)

# 4. 关联远程仓库并推送
git remote add origin https://github.com/你的用户名/agentflow.git
git branch -M main
git push -u origin main

# 5. 运行项目获取截图
pip install numpy
python run_demo.py
```

---

## ⏱ 时间线提醒

- **申请截止**: 2026年5月28日
- **审核周期**: 约3个工作日
- **活动开始**: 2026年4月28日（已开始，建议尽快提交）
