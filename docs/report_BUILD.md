# Build the report

From the repository root, run:

```bash
./report/build.sh
```

The script runs XeLaTeX twice so the table of contents and cross-references are
updated, then writes the finished PDF to `report/main.pdf`. It uses a local
XeLaTeX installation when available. In WSL, it can use `xelatex.exe` from the
Windows MiKTeX installation; that build is staged under Windows `%TEMP%` so
MiKTeX can read the report and its images from a native Windows path.

The report uses Times New Roman and Vietnamese support. A manual XeLaTeX
installation needs that font and the packages imported by `main.tex`.
