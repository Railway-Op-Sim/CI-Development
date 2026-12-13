$url = "https://github.com/AlbertBall/railway-dot-exe/releases/download/v2.23.4/Release.v2.11.1.zip"

$output = "RailwayOperationSimulator.zip"

$wc = New-Object System.Net.WebClient

$wc.DownloadFile($url, $output)


Expand-Archive -LiteralPath $output

Get-ChildItem .\RailwayOperationSimulator

Copy-Item -Path '.\RailwayOperationSimulator\Release-v2.23.4' '.\RailwayOperationSimulator\Release_v_2_23_4' -Recurse
Remove-Item -Recurse -Force '.\RailwayOperationSimulator\Release v2.23.4'
