# 发行附件精确插页复现

**v1.0.5 真原生做题本**：在仓库根目录执行 `python -m pip install -r project-info/requirements.txt`，再运行 `.\build.ps1`；默认模式 all 编译四册普通版和四册只含题面的原书原生做题本共八份，输出 dist/。可用 -Book 筛选分册、-Mode workbook 仅编题本；若需要 Liberation 字体可使用 -FontDirectory 明确指定。历史 PDF 不是编译输入。仓内八份 PDF 与 Release 对应 ASCII 附件逐字节相同；Release 的 SHA256SUMS.txt 只校验八份附件，仓库根目录同名文件校验源码加仓内 PDF。[发行构建产物](../docs/发行构建产物.json) 记录实际页数、题数、选择留空位与 SHA-256。独立清洁构建验证八份共 2828 页的逐页像素、文字、几何、书签及链接完全一致。重编元数据不同可能导致二进制 SHA 不同。以下历史版本保留原发行说明。


**v1.0.4 二轮勘误版**：直接运行仓库根目录 `build.ps1`，从新源码完整编译后插入交流页。不要使用旧 PDF 作为 v1.0.4 的正文。SHA-256 见根目录 `PDF-SHA256.txt` 和 Release 同名校验清单。仓库 dist 四份 PDF 与 Release 对应附件的 SHA-256 相同。以下是 v1.0.1 历史增量插页复现方法。

常规构建从 LaTeX 编译，不需要旧发行 PDF。需要保全旧发行页面对象时，采用如下方式：

1. 从同一仓的 [v1.0.0 Release](https://github.com/ai-npee/wangdao408/releases/tag/v1.0.0) 下载对应原文件，校验下表 SHA-256。不要使用已含信息页的 v1.0.1。
2. 安装 Python 3.11+ 和 requirements.txt 中的两个依赖。在 project-info 目录用 XeLaTeX 将 book-info.tex 编两遍。
3. 运行 `python insert-one-page.py --input <原版.pdf> --sheet book-info.pdf --output <不同的新文件名.pdf> --input-sha <原版SHA-256> --info-physical 2`。新页只出现在原封面后。

| 原版附件 | SHA-256 |
|---|---|
| data-structures.pdf | 26f537153ddb78322f214ea3dc6903e0cc13d705b7d8a5a23bbbc3fed768ff39 |
| computer-organization.pdf | f45ca92aa3c66286ad7c966c7f94db961fcfdadb1d45fa389c51df94ac534b04 |
| operating-systems.pdf | 38bf575aeb4b5f09f4ea8a2ed9e370591bec121c37b1fe40884cd43f559a025e |
| computer-networking.pdf | 5c543424232f14264cfd3238ef24b802b029db542cc57f617031bd78337cd426 |

本机重新生成 PDF 的元数据可能有时间差异，正式成品以 Release 的 SHA256SUMS.txt 校验。
