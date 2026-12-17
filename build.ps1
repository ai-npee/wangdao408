$ErrorActionPreference = 'Stop'
$PSNativeCommandUseErrorActionPreference = $false

$books = @(
    @{ Directory = 'data_structures'; Entry = 'data-structures.tex'; Title = '数据结构' }
    @{ Directory = 'networking'; Entry = 'book.tex'; Title = '计算机网络' }
    @{ Directory = 'operating_systems'; Entry = 'main.tex'; Title = '操作系统' }
    @{ Directory = 'organization'; Entry = 'organization.tex'; Title = '计算机组成原理' }
)

$xelatex = Get-Command xelatex -CommandType Application -ErrorAction SilentlyContinue |
    Select-Object -First 1
if (-not $xelatex) {
    throw '找不到 xelatex。请安装包含 CTeX、Fandol 和 TikZ 的 TeX Live，并将 xelatex 加入 PATH。'
}

$distDirectory = [IO.Directory]::CreateDirectory((Join-Path $PSScriptRoot 'dist')).FullName
$buildDirectory = Join-Path $distDirectory ('.build-' + [guid]::NewGuid().ToString('N'))
$originalTexInputs = $env:TEXINPUTS
$rerunPattern = 'Rerun to get|Please rerun LaTeX'
$pdfs = [ordered]@{}

try {
    New-Item -ItemType Directory -Path $buildDirectory | Out-Null
    $env:TEXINPUTS = '.;../shared;'

    foreach ($book in $books) {
        $jobName = [IO.Path]::GetFileNameWithoutExtension($book.Entry)
        $logPath = Join-Path $buildDirectory "$jobName.log"
        $pdfPath = Join-Path $buildDirectory "$jobName.pdf"
        Push-Location -LiteralPath (Join-Path $PSScriptRoot $book.Directory)
        try {
            for ($pass = 1; $pass -le 4; $pass++) {
                Write-Host "正在编译 $($book.Title)（第 $pass 遍）"
                & $xelatex.Source -no-shell-escape -halt-on-error -interaction=nonstopmode `
                    -file-line-error "-output-directory=$buildDirectory" $book.Entry > $null
                if ($LASTEXITCODE -ne 0) {
                    $exitCode = $LASTEXITCODE
                    if (Test-Path -LiteralPath $logPath -PathType Leaf) {
                        Get-Content -LiteralPath $logPath -Tail 35 -Encoding UTF8 | Write-Host
                    }
                    throw "$($book.Title) 编译失败（第 $pass 遍，XeLaTeX 退出码 $exitCode）。"
                }

                if ($pass -ge 3) {
                    if (-not (Select-String -LiteralPath $logPath -Pattern $rerunPattern -Quiet)) {
                        break
                    }
                    if ($pass -eq 4) {
                        Write-Warning "$($book.Title) 编译四遍后，XeLaTeX 仍提示需要重新编译以更新引用或书签。"
                    }
                }
            }
        }
        finally {
            Pop-Location
        }

        if (-not (Test-Path -LiteralPath $pdfPath -PathType Leaf) -or (Get-Item -LiteralPath $pdfPath).Length -eq 0) {
            throw "$($book.Title) 编译结束后没有生成有效的 PDF 文件。"
        }
        $missingCharacters = Select-String -LiteralPath $logPath -Pattern '^Missing character:' -Encoding UTF8
        if ($missingCharacters) {
            Write-Warning "$($book.Title) 存在字体缺字。请检查 README 推荐的 Liberation Serif 和 Liberation Mono。"
            $missingCharacters.Line | Select-Object -Unique | ForEach-Object { Write-Warning $_ }
        }
        $pdfs[(Join-Path $distDirectory "$($book.Title).pdf")] = $pdfPath
    }

    foreach ($pdf in $pdfs.GetEnumerator()) {
        if ([IO.File]::Exists($pdf.Key)) {
            [IO.File]::Replace($pdf.Value, $pdf.Key, [NullString]::Value)
        }
        else {
            [IO.File]::Move($pdf.Value, $pdf.Key)
        }
        Write-Host "已生成 $($pdf.Key)"
    }
}
finally {
    $env:TEXINPUTS = $originalTexInputs
    $buildDirectoryPath = (Resolve-Path -LiteralPath $buildDirectory -ErrorAction SilentlyContinue).ProviderPath
    if ($buildDirectoryPath -and [IO.Path]::GetDirectoryName($buildDirectoryPath) -eq $distDirectory) {
        Remove-Item -LiteralPath $buildDirectoryPath -Recurse -Force
    }
}
