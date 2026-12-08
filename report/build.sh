#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
mkdir -p "$SCRIPT_DIR/build"

# Manual build: ./report/build.sh (or ./build.sh from this directory).
# Native XeLaTeX is preferred. The Windows fallback supports this WSL setup,
# where MiKTeX and Times New Roman are installed on Windows.
if command -v xelatex >/dev/null 2>&1; then
  echo "Running XeLaTeX pass 1/2..."
  (cd "$SCRIPT_DIR" && xelatex -interaction=nonstopmode -halt-on-error -output-directory=build main.tex)
  echo "Running XeLaTeX pass 2/2..."
  (cd "$SCRIPT_DIR" && xelatex -interaction=nonstopmode -halt-on-error -output-directory=build main.tex)
  cp -f "$SCRIPT_DIR/build/main.pdf" "$SCRIPT_DIR/main.pdf"
  echo "OK: $SCRIPT_DIR/main.pdf"
  exit 0
fi

if ! command -v xelatex.exe >/dev/null 2>&1; then
  cat >&2 <<'EOF'
ERROR: XeLaTeX was not found.
Install XeLaTeX (with the report's LaTeX packages and Times New Roman), or
make xelatex.exe available on PATH when building from WSL with MiKTeX on Windows.
EOF
  exit 1
fi

# Stage into Windows %TEMP% and invoke cmd.exe from /mnt/c with </dev/null
# so MiKTeX runs on a native Windows path and never hangs on WSL UNC paths.
WIN_TEMP_RAW="$(cd /mnt/c && cmd.exe /C "echo %TEMP%" < /dev/null 2>/dev/null | tr -d '\r\n')"
STAGE_NAME="mmapf_report_build_$$"
WIN_STAGE="${WIN_TEMP_RAW}\\${STAGE_NAME}"
WSL_STAGE="$(wslpath -u "$WIN_STAGE")"
trap 'rm -rf "$WSL_STAGE" 2>/dev/null || true' EXIT

mkdir -p "$WSL_STAGE/build"
cp -r "$SCRIPT_DIR/main.tex" "$SCRIPT_DIR/chapters" "$SCRIPT_DIR/images" "$WSL_STAGE/"

echo "Running XeLaTeX pass 1/2..."
(cd /mnt/c && cmd.exe /C "cd /d $WIN_STAGE && xelatex.exe -interaction=nonstopmode -halt-on-error -output-directory=build main.tex" < /dev/null)
echo "Running XeLaTeX pass 2/2..."
(cd /mnt/c && cmd.exe /C "cd /d $WIN_STAGE && xelatex.exe -interaction=nonstopmode -halt-on-error -output-directory=build main.tex" < /dev/null)

cp -f "$WSL_STAGE/build/main.pdf" "$SCRIPT_DIR/main.pdf"
cp -f "$WSL_STAGE/build/main.log" "$SCRIPT_DIR/build/main.log"

echo "OK: $SCRIPT_DIR/main.pdf"
