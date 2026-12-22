// PostToolUse 훅: Claude가 Write/Edit로 파일을 고친 직후 Prettier로 코드 모양을 정리한다.
// 입력: 훅이 stdin으로 넘겨주는 JSON ({ tool_input: { file_path } })
const { execFileSync } = require("child_process");
const path = require("path");

const SUPPORTED = [".html", ".css", ".js", ".mjs", ".ts", ".json", ".md", ".yaml", ".yml"];

let raw = "";
process.stdin.on("data", (chunk) => (raw += chunk));
process.stdin.on("end", () => {
  try {
    const input = JSON.parse(raw);
    const file = input.tool_input?.file_path || input.tool_response?.filePath;
    if (!file) return;

    // 이 프로젝트(day6) 안의 파일만 정리한다. 다른 저장소 파일을 통째로 바꾸지 않기 위해서.
    const project = path.resolve(process.env.CLAUDE_PROJECT_DIR || process.cwd());
    const target = path.resolve(file);
    if (!target.toLowerCase().startsWith(project.toLowerCase() + path.sep)) return;

    // Prettier가 다루는 확장자만. 다른 파일은 그대로 둔다.
    if (!SUPPORTED.includes(path.extname(target).toLowerCase())) return;

    // 전역 설치한 Prettier를 node로 직접 실행한다 (셸을 거치지 않아 경로에 공백이 있어도 안전)
    const prettier = path.join(process.env.APPDATA || "", "npm", "node_modules", "prettier", "bin", "prettier.cjs");
    execFileSync(process.execPath, [prettier, "--write", "--log-level", "warn", target], {
      stdio: ["ignore", "ignore", "pipe"],
      timeout: 20000,
    });
  } catch (err) {
    // 정리에 실패해도 Claude 작업은 막지 않는다. 이유만 화면에 알린다.
    const msg = String(err.stderr || err.message).split("\n")[0].slice(0, 200);
    console.log(JSON.stringify({ systemMessage: `자동 정리 실패: ${msg}` }));
  }
});
