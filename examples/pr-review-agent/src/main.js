const MAX_STEPS = 8;
const MAX_TOOL_TIMEOUTS = 3;
const TOKEN_BUDGET = 1_000;

function validateCall(call) {
  if (!call || !["read_pr", "read_rules"].includes(call.name)) {
    throw new Error("模型请求了不允许的工具");
  }
  if (call.name === "read_pr" && !Number.isInteger(call.arguments?.prNumber)) {
    throw new Error("prNumber 必须是整数");
  }
  if (call.name === "read_rules" && !["src", "test"].includes(call.arguments?.directory)) {
    throw new Error("directory 不在允许范围内");
  }
}

const tools = {
  async read_pr({ prNumber }) {
    return { status: "ok", headSha: "abc123", files: [{ path: "src/payments.js" }], prNumber };
  },
  async read_rules({ directory }, scenario) {
    if (scenario === "timeout") await new Promise((resolve) => setTimeout(resolve, 50));
    if (scenario === "missing") return { status: "not_found", directory };
    return { status: "ok", directory, rules: ["金额计算使用整数分"] };
  },
};

function decide(state) {
  if (!state.pr) return { kind: "tool", name: "read_pr", arguments: { prNumber: 42 }, estimatedTokens: 100 };
  if (!state.rules || state.rules.status === "timeout") {
    return { kind: "tool", name: "read_rules", arguments: { directory: "src" }, estimatedTokens: 120 };
  }
  if (state.rules.status === "not_found") return { kind: "ask_user", question: "缺少 src 目录规范。请提供规范后继续。", estimatedTokens: 40 };
  return { kind: "final", text: `模拟流程结束：已取得 ${state.pr.headSha} 的目录与 ${state.rules.directory} 规范，尚未执行代码审查。`, estimatedTokens: 80 };
}

async function withTimeout(promise, milliseconds) {
  let timer;
  try {
    return await Promise.race([
      promise,
      new Promise((_, reject) => {
        timer = setTimeout(() => reject(new Error("tool_timeout")), milliseconds);
      }),
    ]);
  } finally {
    clearTimeout(timer);
  }
}

async function run(scenario) {
  const state = { pr: null, rules: null, usedTokens: 0, timeoutCount: {} };

  for (let step = 0; step < MAX_STEPS; step += 1) {
    const reservedTokens = 200;
    if (state.usedTokens + reservedTokens > TOKEN_BUDGET) {
      return { status: "stopped", reason: "预算不足，未发起模型调用", state };
    }
    const decision = decide(state); // 用确定性假模型演示控制流
    // 假模型直接给出示例用量；实际接入时使用 API 返回的 usage 校正预留值。
    state.usedTokens += decision.estimatedTokens;

    if (decision.kind === "final") return { status: "complete", report: decision.text, state };
    if (decision.kind === "ask_user") {
      return { status: "paused", question: decision.question, state };
    }

    const call = { name: decision.name, arguments: decision.arguments };
    validateCall(call);
    try {
      const result = await withTimeout(
        tools[call.name](call.arguments, scenario),
        scenario === "timeout" ? 10 : 100,
      );
      state[call.name === "read_pr" ? "pr" : "rules"] = result;
    } catch (error) {
      if (error.message !== "tool_timeout") throw error;
      state.timeoutCount[call.name] = (state.timeoutCount[call.name] ?? 0) + 1;
      if (state.timeoutCount[call.name] >= MAX_TOOL_TIMEOUTS) {
        return { status: "stopped", reason: "read_rules 累计超时 3 次", state };
      }
      // 记录超时结果；下一轮假模型可据此决定是否重试或暂停。
      state.rules = { status: "timeout" };
    }
  }
  return { status: "stopped", reason: "达到最大步数", state };
}

const scenario = process.argv[2] ?? "complete";
if (!["complete", "missing", "timeout"].includes(scenario)) {
  throw new Error("用法：npm run demo -- complete|missing|timeout");
}
console.log(JSON.stringify(await run(scenario), null, 2));
