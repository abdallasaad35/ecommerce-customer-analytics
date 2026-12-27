$ErrorActionPreference='Stop'
Set-Location $PSScriptRoot
sqlcmd -S localhost -E -C -b -i models.sql
if($LASTEXITCODE){throw 'SQL setup failed'}
$count=sqlcmd -S localhost -E -C -b -d AbdallaRetail -h -1 -W -Q "SET NOCOUNT ON; SELECT COUNT(*) FROM dbo.RetailLines"
if($LASTEXITCODE -or [int]$count -ne 0){throw 'Use an empty RetailLines table for initial load.'}
bcp AbdallaRetail.dbo.RetailLines in stage.tsv -S localhost -T -u -c -m 1
if($LASTEXITCODE){throw 'Import failed'}

