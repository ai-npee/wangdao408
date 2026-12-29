# 2027 考研 408 四册矢量重建 · LaTeX 源码（样式优化版）

> **最新勘误版 [v1.0.3](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.3)**：核对 2027 王道四册 33 条勘误，修订 29 条（其中两条为同一处），4 条原本正确。详见 [勘误记录](勘误记录-2026-12-29.md)。历史 Release 保留。

## 卷前信息页与下载

[v1.0.3 Release](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.3) 提供四册最新勘误 PDF，每册保留封面后的“开源信息与交流”（PDF 物理第 2 页）。下载优先使用最新 Release；仓库 `dist/` 内文件仅为历史 v1.0.0 原始发行备份。保留 [v1.0.2](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.2)、[v1.0.1](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.1) 和 [v1.0.0](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.0)。

- 构建需要原有 XeLaTeX、CTeX/Fandol/TikZ 和正文推荐字体，以及 Python 3.11+ 与 `project-info/requirements.txt` 的两个拼页依赖。
- 仓库根目录先运行 `python -m pip install -r project-info/requirements.txt`，再运行 `.\build.ps1`。可用 `-Book data_structures` 等命令只编一册，也可用 `-OutputDirectory` 指定目录。默认新文件为 `dist-open-info/王道…pdf`，不覆盖早期已跟踪的 `dist/` PDF。
- 正文使用原书源码已指定的 Liberation Serif 和 Liberation Mono。可在系统安装，或把 [Liberation Fonts 2.1.5 官方 TTF 发布](https://github.com/liberationfonts/liberation-fonts/releases/tag/2.1.5) 解压后用 `-FontDirectory 路径`；若同级有 `build-fonts/`，构建会优先使用其中的这两组字体。显式字体目录只用于本次编译，不更改系统字体。字体不随 Git 源码分发，独立字体许可仍为 SIL OFL 1.1。
- 源码构建从 LaTeX 编译勘误后的正文和独立的矢量信息页，不读取历史 PDF。v1.0.3 附件由新源码全量编译后插入正确二维码信息页；校验以 Release 的 SHA256SUMS.txt 为准，过程见 [发行复现](project-info/release-recipe.md)。

只读书时直接打开 Release 的相应 PDF，不需要安装 LaTeX。本源码包保留可重新编译的排版和原生矢量图，不依赖原扫描 PDF，不需要 OCR，也不需要执行书中示例程序。四册共享 `shared/`，请保持该目录与四个分册目录平级。

| 分册 | LaTeX 入口 | 旧版物理页数 | 新版物理页数 |
|---|---|---:|---:|
| 数据结构 | `data_structures/data-structures.tex` | 420 | 421 |
| 计算机网络 | `networking/book.tex` | 313 | 314 |
| 操作系统 | `operating_systems/main.tex` | 380 | 381 |
| 计算机组成原理 | `organization/organization.tex` | 350 | 351 |

Windows 使用官方 Liberation Serif / Mono 2.1.5 对四册净源码各编译三遍；新旧版本页数、书签数量相同，内部跳转有效，且无缺字。除勘误相关页及重新生成的交流页外，其他页面 72 dpi 渲染与 v1.0.2 像素一致。详见 [校验记录](errata-verification.json)。

## 单册正文原生编译（不含新增页）

建议安装完整的 TeX Live（旧版审核使用 XeLaTeX/TeX Live 2025）及中文 CTeX/Fandol、PGF/TikZ、hyperref。为接近审核稿可安装 Liberation Serif 与 Liberation Mono。不同版本、字体或系统可能使分页、字距和 PDF 二进制散列有所变化。

解压后进入所选分册目录（例如 `operating_systems`），下列 `main.tex` 对应上表该册的入口文件名，不能对不同册一律假设为 `main.tex`。

**Windows PowerShell**

```powershell
$env:TEXINPUTS='.;../shared;'
1..3 | ForEach-Object { xelatex -no-shell-escape -halt-on-error -interaction=nonstopmode main.tex }
```

**macOS / Linux**

```sh
export TEXINPUTS='.:../shared:'
for n in 1 2 3; do xelatex -no-shell-escape -halt-on-error -interaction=nonstopmode main.tex || exit; done
```

若末次仍提示交叉引用或书签需更新，在编译无错误的前提下再运行一遍。这里生成的只是正文及原前后置页；要生成带“开源信息与交流”的完整新版，使用上面的仓库根目录一键命令。

新版发行文件的 SHA-256 见 [PDF-SHA256.txt](PDF-SHA256.txt)。它验证发行字节，不要求其他系统重编后字节完全一致。

## 许可证

本项目有权授权的原创构建脚本、排版样式和工具代码采用 [MIT 许可证](LICENSE)。原教材的文字、插图、习题等内容，及其在 LaTeX 源文件和 PDF 中的重现，相关权利由原权利人保留。
