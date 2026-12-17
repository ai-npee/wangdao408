# 2027 考研 408 四册矢量重建 · LaTeX 源码（样式优化版）

只读书时直接打开独立的 PDF 压缩包，不需要安装 LaTeX。本源码包保留可重新编译的排版和原生矢量图，不依赖原扫描 PDF，不需要 OCR，也不需要执行书中示例程序。四册共享 `shared/`，请保持该目录与四个分册目录平级。

| 分册 | 实际发行入口 | 编号原正文页数 | 成品 PDF 总页数 |
|---|---|---:|---:|
| 数据结构 | `data_structures/data-structures.tex` | 391 | 420 |
| 计算机网络 | `networking/book.tex` | 303 | 313 |
| 操作系统 | `operating_systems/main.tex` | 359 | 380 |
| 计算机组成原理 | `organization/organization.tex` | 327 | 350 |

## 重新编译

建议安装完整的 TeX Live（审核用 XeLaTeX/TeX Live 2025）及中文 CTeX/Fandol、PGF/TikZ、hyperref。为接近审核稿可安装 Liberation Serif 与 Liberation Mono。不同版本、字体或系统可能使分页、字距和 PDF 二进制散列有所变化。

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

若末次仍提示交叉引用或书签需更新，在编译无错误的前提下再运行一遍。生成的同名 PDF 位于所选分册目录。

`编译校验清单.json` 记录实际参与发行编译的项目文件、内部跳转核验和发行 PDF 的 SHA-256。散列只保证本次发行字节，不要求另一环境重编后字节完全一致。原印文字疑点及排除范围见 `校对与保留说明.md`。

本版样式改动、保留差异及页数见《408四册_样式交叉复核.md》。

## 许可证

本项目有权授权的原创构建脚本、排版样式和工具代码采用 [MIT 许可证](LICENSE)。原教材的文字、插图、习题等内容，及其在 LaTeX 源文件和 PDF 中的重现，相关权利由原权利人保留。
