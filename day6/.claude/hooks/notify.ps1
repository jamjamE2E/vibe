# Stop / Notification 훅: 작업이 끝나거나 확인이 필요할 때 윈도우 알림을 띄운다.
# 훅이 기다리지 않도록, 처음 실행되면 숨은 창으로 자기 자신을 다시 실행하고 바로 끝낸다.
param([string]$Event = "Stop", [switch]$Show)

if (-not $Show) {
    Start-Process powershell -WindowStyle Hidden -ArgumentList @(
        "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$PSCommandPath`"", "-Event", $Event, "-Show")
    exit 0
}

$title, $text = switch ($Event) {
    "Notification" { "Claude Code: 확인 필요", "Claude가 허락이나 답을 기다리고 있습니다." }
    default        { "Claude Code: 작업 끝", "요청한 작업이 끝났습니다. 결과를 확인하세요." }
}

Add-Type -AssemblyName System.Windows.Forms, System.Drawing
[System.Media.SystemSounds]::Asterisk.Play()
$icon = New-Object Windows.Forms.NotifyIcon
$icon.Icon = [Drawing.SystemIcons]::Information
$icon.BalloonTipTitle = $title
$icon.BalloonTipText = $text
$icon.Visible = $true
$icon.ShowBalloonTip(5000)
Start-Sleep -Seconds 6
$icon.Dispose()
