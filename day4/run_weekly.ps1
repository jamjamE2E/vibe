# 작업 스케줄러가 매주 실행하는 스크립트
# collect.py(수집 + report.py 리포트 생성)를 실행한 뒤, 빨간 알림 창을 맨 앞에 띄운다.
Set-Location $PSScriptRoot
$env:PYTHONIOENCODING = "utf-8"
[Console]::OutputEncoding = [Text.Encoding]::UTF8  # 파이썬 출력(UTF-8)을 한글 그대로 받기
$py = "C:\Users\COMSW\AppData\Local\Programs\Python\Python312\python.exe"

"===== $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') 실행 =====" | Out-File run.log -Append -Encoding utf8
$output = & $py collect.py 2>&1 | ForEach-Object { "$_" }
$output | Out-File run.log -Append -Encoding utf8

$report = "report_$(Get-Date -Format 'yyyy-MM-dd').html"
$ok = Test-Path $report
if ($ok) {
    $summary = ($output | Where-Object { $_ -match "이번 주" } | Select-Object -First 1) -replace "^.*?생성:\s*", ""
    $message = "새 주간 리포트가 만들어졌습니다.`n`n$summary"
    $target = (Resolve-Path $report).Path
    $button = "리포트 열기"
} else {
    $message = "리포트를 만들지 못했습니다.`n실행 기록(run.log)을 확인하세요."
    $target = (Resolve-Path run.log).Path
    $button = "기록 열기"
}

# ── 빨간 알림 창 ──
Add-Type -AssemblyName System.Windows.Forms, System.Drawing
$red   = [Drawing.Color]::FromArgb(211, 47, 47)
$white = [Drawing.Color]::White

$form = New-Object Windows.Forms.Form
$form.Text = "대학 공지 알림"
$form.Size = New-Object Drawing.Size(520, 300)
$form.StartPosition = "CenterScreen"
$form.FormBorderStyle = "FixedDialog"
$form.MaximizeBox = $false
$form.TopMost = $true
$form.BackColor = $red

$title = New-Object Windows.Forms.Label
$title.Text = "📢 이번 주 대학 공지"
$title.Font = New-Object Drawing.Font("맑은 고딕", 20, [Drawing.FontStyle]::Bold)
$title.ForeColor = $white
$title.AutoSize = $true
$title.Location = New-Object Drawing.Point(24, 20)

$body = New-Object Windows.Forms.Label
$body.Text = $message
$body.Font = New-Object Drawing.Font("맑은 고딕", 12)
$body.ForeColor = $white
$body.Location = New-Object Drawing.Point(26, 80)
$body.Size = New-Object Drawing.Size(460, 110)

$open = New-Object Windows.Forms.Button
$open.Text = $button
$open.Font = New-Object Drawing.Font("맑은 고딕", 12, [Drawing.FontStyle]::Bold)
$open.BackColor = $white
$open.ForeColor = $red
$open.FlatStyle = "Flat"
$open.Size = New-Object Drawing.Size(160, 44)
$open.Location = New-Object Drawing.Point(150, 200)
$open.Add_Click({ Start-Process $target; $form.Close() })

$close = New-Object Windows.Forms.Button
$close.Text = "닫기"
$close.Font = New-Object Drawing.Font("맑은 고딕", 12)
$close.ForeColor = $white
$close.FlatStyle = "Flat"
$close.Size = New-Object Drawing.Size(100, 44)
$close.Location = New-Object Drawing.Point(320, 200)
$close.Add_Click({ $form.Close() })

$form.Controls.AddRange(@($title, $body, $open, $close))
$form.AcceptButton = $open
$form.Add_Shown({ $form.Activate(); [Media.SystemSounds]::Exclamation.Play() })
[void]$form.ShowDialog()
