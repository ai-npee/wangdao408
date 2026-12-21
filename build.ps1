[CmdletBinding()]
param(
  [ValidateSet('all','data_structures','networking','operating_systems','organization')]
  [string]$Book='all',
  [string]$OutputDirectory='',
  [string]$FontDirectory=''
)
$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$false
[Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
$root=$PSScriptRoot
$all=@(
  @{Directory='data_structures';Entry='data-structures.tex';Title='王道数据结构'},
  @{Directory='networking';Entry='book.tex';Title='王道计算机网络'},
  @{Directory='operating_systems';Entry='main.tex';Title='王道操作系统'},
  @{Directory='organization';Entry='organization.tex';Title='王道计算机组成原理'}
)
$books=@($all|Where-Object {$Book -eq 'all' -or $_.Directory -eq $Book})
$exe=(Get-Command xelatex.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
$py=(Get-Command python.exe -CommandType Application -ErrorAction Stop | Select-Object -First 1).Source
if(!$OutputDirectory){$output=Join-Path $root 'dist-open-info'}else{$output=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($OutputDirectory)}
$run=Join-Path (Join-Path $root 'build') ('front-'+[guid]::NewGuid().ToString('N'))
$infoSrc=Join-Path $root 'project-info'
$infoDir=Join-Path $run 'info'
$results=Join-Path $run 'generated'
$oldTexInputs=$env:TEXINPUTS
$oldPyEncoding=$env:PYTHONUTF8
$oldFontConfig=$env:FONTCONFIG_FILE
try {
  $env:PYTHONUTF8='1'
  & $py -c "import sys; assert sys.version_info >= (3, 11); import fitz, pypdf"
  if($LASTEXITCODE){throw '请先用 Python 3.11+ 安装 project-info/requirements.txt。'}
  [void][IO.Directory]::CreateDirectory($infoDir)
  [void][IO.Directory]::CreateDirectory($results)
  Push-Location -LiteralPath $infoSrc
  try {
    $env:TEXINPUTS='.;'
    for($i=1;$i -le 2;$i++){
      $log=Join-Path $infoDir "pass-$i.txt"
      & $exe -no-shell-escape -halt-on-error -file-line-error -interaction=nonstopmode -recorder "-output-directory=$infoDir" book-info.tex *> $log
      if($LASTEXITCODE){Get-Content -LiteralPath $log -Tail 24;throw "开源信息页 XeLaTeX 第 $i 遍失败。"}
    }
  }finally{Pop-Location}
  $sheet=Join-Path $infoDir 'book-info.pdf'
  if(!(Test-Path -LiteralPath $sheet -PathType Leaf)){throw '未能生成卷前信息页。'}
  # Keep the approved sheet's font context above. Apply original body families only before body jobs.
  if(!$FontDirectory){
    $nearby=Join-Path $root 'build-fonts'
    if(Test-Path -LiteralPath (Join-Path $nearby 'LiberationMono-Regular.ttf') -PathType Leaf){$FontDirectory=$nearby}
  }
  $fontMatcher=(Get-Command fc-match.exe -CommandType Application -ErrorAction Stop|Select-Object -First 1).Source
  $explicit=''
  if($FontDirectory){
    $explicit=(Get-Item -LiteralPath $FontDirectory -ErrorAction Stop).FullName
    foreach($family in @('Serif','Mono')){
      foreach($variant in @('Regular','Bold','Italic','BoldItalic')){
        if(!(Test-Path -LiteralPath (Join-Path $explicit "Liberation$family-$variant.ttf") -PathType Leaf)){
          throw "字体目录中缺少 Liberation$family-$variant.ttf。请使用官方 Liberation Fonts。"
        }
      }
    }
    $cache=Join-Path $run 'font-cache'
    [void][IO.Directory]::CreateDirectory($cache)
    $e=[Security.SecurityElement]::Escape($explicit.Replace('\','/'))
    $c=[Security.SecurityElement]::Escape($cache.Replace('\','/'))
    $s=[Security.SecurityElement]::Escape((Join-Path $env:SystemRoot 'Fonts').Replace('\','/'))
    $config=Join-Path $run 'fonts.conf'
    $xml="<?xml version='1.0'?>" + [char]10 + "<!DOCTYPE fontconfig SYSTEM 'fonts.dtd'>" + [char]10 + "<fontconfig><dir>$e</dir><dir>$s</dir><cachedir>$c</cachedir></fontconfig>"
    [IO.File]::WriteAllText($config,$xml,[Text.UTF8Encoding]::new($false))
    $env:FONTCONFIG_FILE=$config
  }
  $fontProof=@(foreach($family in @('Liberation Serif','Liberation Mono')){
    $selected=& $fontMatcher -f '%{family}|%{file}' $family
    if($LASTEXITCODE -or [string]::IsNullOrWhiteSpace($selected)){
      throw "未能分辨 $family。可用 -FontDirectory 指向官网的 TTF 目录。"
    }
    $pair=$selected -split '\|',2
    if($pair.Count -ne 2 -or $pair[0] -ne $family){
      throw "未找到原书使用的 $family。请按 README 使用 -FontDirectory，避免静默字体替换。"
    }
    if($explicit){
      $picked=(Get-Item -LiteralPath $pair[1]).DirectoryName
      if($picked -ne $explicit){throw "Fontconfig 未选用显式指定目录中的 $family。"}
    }
    [pscustomobject]@{family=$pair[0];file=$pair[1];sha256=(Get-FileHash -LiteralPath $pair[1]).Hash.ToLowerInvariant()}
  })
  [IO.File]::WriteAllText((Join-Path $run 'font-receipt.json'),($fontProof|ConvertTo-Json),[Text.UTF8Encoding]::new($false))
  $jobs=@(foreach($spec in $books){
    Start-Job -Name $spec.Directory -ArgumentList $spec,$root,$run,$results,$exe,$py,$sheet -ScriptBlock {
      param($s,$root,$run,$results,$exe,$py,$sheet)
      $ErrorActionPreference='Stop'
      $PSNativeCommandUseErrorActionPreference=$false
      [Console]::OutputEncoding=[Text.UTF8Encoding]::new($false)
      $env:PYTHONUTF8='1'
      $env:TEXINPUTS='.;../shared;'
      $span=Join-Path $run $s.Directory
      [void][IO.Directory]::CreateDirectory($span)
      $job=[IO.Path]::GetFileNameWithoutExtension($s.Entry)
      $body=Join-Path $span ($job+'.pdf')
      $texlog=Join-Path $span ($job+'.log')
      Push-Location -LiteralPath (Join-Path $root $s.Directory)
      try{
        for($pass=1;$pass -le 4;$pass++){
          $log=Join-Path $span "pass-$pass.txt"
          & $exe -no-shell-escape -recorder -halt-on-error -interaction=nonstopmode -file-line-error "-output-directory=$span" $s.Entry *> $log
          if($LASTEXITCODE){Get-Content -LiteralPath $log -Encoding UTF8 -Tail 32;throw "$($s.Title) XeLaTeX 第 $pass 遍失败。"}
          if($pass -ge 3 -and !(Select-String -LiteralPath $texlog -Pattern 'Rerun to get|Please rerun LaTeX' -Quiet)){break}
        }
      }finally{Pop-Location}
      if(!(Test-Path -LiteralPath $body -PathType Leaf)){throw "未生成 $($s.Title) 的正文 PDF。"}
      $glyph=Select-String -LiteralPath $texlog -Pattern '^Missing character:' -Encoding UTF8
      if($glyph){$glyph.Line | Write-Warning;throw "$($s.Title) 的 XeLaTeX 正文字体存在缺字，未写入成品。"}
      $hash=(Get-FileHash -LiteralPath $body -Algorithm SHA256).Hash.ToLowerInvariant()
      $merged=Join-Path $results ($s.Title+'.pdf')
      & $py (Join-Path $root 'project-info\insert-one-page.py') --input $body --sheet $sheet --output $merged --input-sha $hash --info-physical 2 *> (Join-Path $span 'insertion.json')
      if($LASTEXITCODE -or !(Test-Path -LiteralPath $merged -PathType Leaf)){throw "未能将 $($s.Title) 的信息页放到原封面后。"}
      [pscustomobject]@{book=$s.Directory;pdf=$merged;body=$body;compile_passes=$pass;body_sha=$hash;missing_glyphs=@($glyph).Count;bookinfo=$sheet}
    }
  })
  $jobs|Wait-Job|Out-Null
  $receipts=@($jobs|Receive-Job -ErrorAction Continue)
  if(@($jobs|Where-Object State -ne 'Completed').Count -or @($receipts|Where-Object {$_.book}).Count -ne $books.Count){
    throw "编译未全部通过，未写入成品目录；请查阅 $run。"
  }
  if(!(Test-Path -LiteralPath $output)){[void][IO.Directory]::CreateDirectory($output)}
  $backup=Join-Path $run 'previous-outputs'
  [void][IO.Directory]::CreateDirectory($backup)
  foreach($rec in $receipts|Where-Object {$_.book}){
    $name=[IO.Path]::GetFileName($rec.pdf)
    $dest=Join-Path $output $name
    if(Test-Path -LiteralPath $dest -PathType Leaf){Copy-Item -LiteralPath $dest -Destination (Join-Path $backup $name)}
    Copy-Item -LiteralPath $rec.pdf -Destination $dest -Force
    $rec|Add-Member -NotePropertyName destination -NotePropertyValue $dest
    Write-Host "已生成 $dest"
  }
  [IO.File]::WriteAllText((Join-Path $run 'native-receipts.json'),($receipts|Where-Object {$_.book}|ConvertTo-Json -Depth 10),[Text.UTF8Encoding]::new($false))
  Write-Host "编译证明保存在 $run"
}finally{
  $env:TEXINPUTS=$oldTexInputs
  $env:PYTHONUTF8=$oldPyEncoding
  $env:FONTCONFIG_FILE=$oldFontConfig
}
