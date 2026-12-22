# 작업 스케줄러가 매일 09:30에 실행하는 스크립트
# Claude Code를 화면 없이 실행해 it-news 스킬로 보고서를 만든 뒤, 브라우저로 띄운다.
Set-Location $PSScriptRoot
[Console]::OutputEncoding = [Text.Encoding]::UTF8
New-Item -ItemType Directory -Force reports | Out-Null

# 이미 실행 중이면 끝낸다 (프로그램이 끝나면 잠금은 저절로 풀린다)
$lock = New-Object Threading.Mutex($false, "Local\ITNewsDailyReport")
if (-not $lock.WaitOne(0)) {
    "===== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') 이미 실행 중이라 건너뜀 =====" | Out-File run.log -Append -Encoding utf8
    exit
}

$start  = Get-Date
$today  = $start.ToString('yyyy-MM-dd')
$report = "reports\it_news_$today.html"
$claude = "C:\Users\COMSW\.local\bin\claude.exe"

"===== $($start.ToString('yyyy-MM-dd HH:mm:ss')) 실행 =====" | Out-File run.log -Append -Encoding utf8
$prompt = "it-news 스킬을 써서 오늘($today) IT 뉴스 아침 보고서를 $report 에 만들어줘. 생성 시각은 $($start.ToString('yyyy-MM-dd HH:mm'))로 적어줘."
& $claude -p $prompt --allowedTools "Skill" "WebSearch" "WebFetch" "Read" "Write" "Edit" 2>&1 |
    ForEach-Object { "$_" } | Out-File run.log -Append -Encoding utf8
"----- 종료 $(Get-Date -Format 'HH:mm:ss'), 종료코드 $LASTEXITCODE -----" | Out-File run.log -Append -Encoding utf8

# 이번 실행에서 새로 만든 파일일 때만 띄운다
if ((Test-Path $report) -and (Get-Item $report).LastWriteTime -gt $start) {
    Start-Process (Resolve-Path $report).Path
} else {
    Add-Type -AssemblyName PresentationFramework
    [Windows.MessageBox]::Show("오늘 IT 뉴스 보고서를 만들지 못했습니다.`n$PSScriptRoot\run.log 를 확인하세요.", "IT 뉴스 알림") | Out-Null
}
$lock.ReleaseMutex()
