#!/usr/bin/env bash
# 获取 addons 构建所需的 open.mp SDK（include + lib）。
# 只克隆 Android 适配 fork 的 android 分支，并只初始化 SDK 子模块。
set -euo pipefail

ROOT="$(cd "$(dirname "$0")/.." && pwd)"
DEST="${1:-$ROOT/open.mp}"

if [ -d "$DEST/SDK/include" ] && [ -d "$DEST/SDK/lib" ]; then
  echo "open.mp SDK 已存在: $DEST/SDK"
  exit 0
fi

if [ ! -d "$DEST/.git" ]; then
  git clone --depth 1 --branch android https://github.com/U4PLUS/open.mp.git "$DEST"
fi
# 上游 SDK 子模块及其嵌套子模块（include 与 glm/span-lite 等头文件库）
git -C "$DEST" submodule update --init --recursive --depth 1 SDK

test -d "$DEST/SDK/include"
test -d "$DEST/SDK/lib"
echo "open.mp SDK 就绪: $DEST/SDK"
