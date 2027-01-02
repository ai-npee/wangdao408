[CmdletBinding()]
param(
  [ValidateSet('all','data_structures','networking','operating_systems','organization')][string]$Book='all',
  [ValidateSet('all','book','workbook')][string]$Mode='all',
  [string]$FontDirectory='',
  [string]$OutputDirectory='',
  [string]$BaselineDirectory='',
  [string]$ResumeRun='',
  [ValidateRange(1,4)][int]$Jobs=2
)
$ErrorActionPreference='Stop'
$env:PYTHONUTF8='1'
$py=(Get-Command python.exe -CommandType Application -ErrorAction Stop|Select-Object -First 1).Source
$args2=@((Join-Path $PSScriptRoot 'build-semantic.py'),'--book',$Book,'--mode',$Mode,'--jobs',"$Jobs")
if($FontDirectory){$args2+=@('--font-directory',$FontDirectory)}
if($OutputDirectory){$args2+=@('--output-directory',$OutputDirectory)}
if($BaselineDirectory){$args2+=@('--baseline-dir',$BaselineDirectory)}
if($ResumeRun){$args2+=@('--resume-run',$ResumeRun)}
& $py @args2
if($LASTEXITCODE){throw "Semantic build failed (exit $LASTEXITCODE). Check logs printed above."}
