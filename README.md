# 2027 考研 408 四册矢量重建 · LaTeX 源码（原书原生样式 · 习题语义化与做题本）

> **最新发行 [v1.0.5](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.5)**：新增四册真原生做题本，一键重新编译全部八份 PDF。
>
> **二轮勘误基线 [v1.0.4](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.4)**：以更新后的勘误表逐条核查 33 条，四卷分别修订、独立交叉审校；详见 [二轮逐条勘误记录](勘误复核-2026-12-29.md)。历史 Release 保留。

## 真原生做题本（本轮修订）

保留原书封面、章/节/精选小节/题型宏、原字族字号、原奇偶顶部页码与目录，只在原样式上增加题后动态留白、语义锚、原生全角中文括号（　）、选择排布和必要的填空线。普通书和原已验版本保持不变。原生题本默认输出 dist/；四册普通PDF保留本轮已验普通版原字节，视觉、文字与导航和 v1.0.4 基线逐页一致。

## 习题语义化与做题本

v1.0.5 在已发行 v1.0.4 基线之上统一题目/答案/题图的稳定键接口，新增题目、选项、题图、代码与表格独立动态留白的做题本；不把教材正文或答案带入做题本。详见 [习题语义与做题本接口](docs/习题语义与做题本.md)。历史正式发行与原PDF保留，不改历史标签。


## v1.0.5 原生版产物

| 分册 | 原普通版页数 | 原生做题本页数 | 题数 | 真实选择留空位 |
|---|---:|---:|---:|---:|
| 王道数据结构 | 421 | 404 | 805 | 670 |
| 王道计算机网络 | 314 | 300 | 643 | 582 |
| 王道计算机组成原理 | 351 | 309 | 683 | 613 |
| 王道操作系统 | 381 | 348 | 760 | 672 |

普通版1467页；原生做题本1361页、2891道实际题、2537个真实全角中文括号（　）留空。全部保留封面后开源信息与交流群页。独立清洁副本一键重编八份共2828页，逐页像素、文字、几何、书签与链接全部相同；原生题本不含答案。具体 SHA 见 [PDF-SHA256.txt](PDF-SHA256.txt) 和 [发行构建产物](docs/发行构建产物.json)。历史 v1.0.4 保留。

## 卷前信息页与下载

[v1.0.5 Release](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.5) 提供四册普通版与四册做题本，每册保留封面后的“开源信息与交流”（PDF 物理第 2 页）。仓内 dist/ 中文文件名与 Release 英文附件对应字节完全相同。

| 分册 | 普通版附件 | 做题本附件 |
|---|---|---|
| 数据结构 | data-structures.pdf | data-structures-workbook.pdf |
| 计算机网络 | computer-networking.pdf | computer-networking-workbook.pdf |
| 计算机组成原理 | computer-organization.pdf | computer-organization-workbook.pdf |
| 操作系统 | operating-systems.pdf | operating-systems-workbook.pdf |

Release 的 SHA256SUMS.txt 校验八份附件；仓库根目录同名文件校验完整源码和仓内 PDF。v1.0.4 普通册的视觉、文字和旧导航已逐页回归，重编二进制 SHA 不要求与历史发行相同。历史发行 [v1.0.4](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.4)、[v1.0.3](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.3)、[v1.0.2](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.2)、[v1.0.1](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.1)、[v1.0.0](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.0) 全部保留。

- 构建需要原有 XeLaTeX、CTeX/Fandol/TikZ 和正文推荐字体，以及 Python 3.11+ 与 `project-info/requirements.txt` 的两个拼页依赖。
- 仓库根目录先运行 `python -m pip install -r project-info/requirements.txt`，再运行 `.\build.ps1`。可用 `-Book data_structures` 等命令只编一册，也可用 `-OutputDirectory` 指定目录。默认 `-Mode all` 编译普通与做题本共八份，写入 `dist/`；可选 `-Mode book` 或 `-Mode workbook`；单册仍可用 `-Book`，若重编已有文件，保留上轮输出于本次独立构建档案；全部请求产物通过后才更新输出。
- 正文使用原书源码已指定的 Liberation Serif 和 Liberation Mono。可在系统安装，或把 [Liberation Fonts 2.1.5 官方 TTF 发布](https://github.com/liberationfonts/liberation-fonts/releases/tag/2.1.5) 解压后用 `-FontDirectory 路径`；若同级有 `build-fonts/`，构建会优先使用其中的这两组字体。显式字体目录只用于本次编译，不更改系统字体。字体不随 Git 源码分发，独立字体许可仍为 SIL OFL 1.1。
- 源码构建从 LaTeX 编译勘误后的正文和独立的矢量信息页，不读取历史 PDF。v1.0.5 八份附件由同一套语义源码与原生排版一键全量编译并插入正确二维码信息页；发行附件校验以 Release 的 SHA256SUMS.txt 为准，过程见 [发行复现](project-info/release-recipe.md)。

只读书时直接打开 Release 的相应 PDF，不需要安装 LaTeX。本源码包保留可重新编译的排版和原生矢量图，不依赖原扫描 PDF，不需要 OCR，也不需要执行书中示例程序。四册共享 `shared/`，请保持该目录与四个分册目录平级。

| 分册 | LaTeX 入口 | 旧版物理页数 | 新版物理页数 |
|---|---|---:|---:|
| 数据结构 | `data_structures/data-structures.tex` | 420 | 421 |
| 计算机网络 | `networking/book.tex` | 313 | 314 |
| 操作系统 | `operating_systems/main.tex` | 380 | 381 |
| 计算机组成原理 | `organization/organization.tex` | 350 | 351 |

Windows 使用 Liberation Serif / Mono 2.1.5 全量重编四册，逐处视觉及独立交叉验收；各册保持交流页并验证实际导航。二轮验证记录见 [校验记录](errata-recheck-verification.json)。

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

发行文件的 SHA-256 见 [PDF-SHA256.txt](PDF-SHA256.txt)。它验证发行字节，不要求其他系统重编后字节完全一致。

## 许可证

本项目有权授权的原创构建脚本、排版样式和工具代码采用 [MIT 许可证](LICENSE)。原教材的文字、插图、习题等内容，及其在 LaTeX 源文件和 PDF 中的重现，相关权利由原权利人保留。
