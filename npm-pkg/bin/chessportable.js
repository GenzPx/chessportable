#!/usr/bin/env node
"use strict";

const { spawnSync } = require("child_process");
const path = require("path");
const fs = require("fs");

const rootDir = path.resolve(__dirname, "..");
const bundledPy = path.join(rootDir, "python");
const repoPy = path.resolve(rootDir, "..");
const pyPath = fs.existsSync(path.join(bundledPy, "chessportable")) ? bundledPy : repoPy;

const env = Object.assign({}, process.env);
env.PYTHONPATH = env.PYTHONPATH ? `${pyPath}${path.delimiter}${env.PYTHONPATH}` : pyPath;

const candidates = process.platform === "win32" ? ["python", "py", "python3"] : ["python3", "python"];
let ran = false;

for (const cmd of candidates) {
  const args = cmd === "py" ? ["-3", "-m", "chessportable", ...process.argv.slice(2)] : ["-m", "chessportable", ...process.argv.slice(2)];
  const res = spawnSync(cmd, args, { stdio: "inherit", env });
  if (res.error && res.error.code === "ENOENT") {
    continue;
  }
  ran = true;
  process.exit(res.status === null ? 1 : res.status);
}

if (!ran) {
  console.error("ChessPortable membutuhkan Python 3.8+ terpasang di sistem Anda (python3 / python).");
  process.exit(1);
}
