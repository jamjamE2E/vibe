# 응답 폴더의 txt 파일을 claude -p 로 하나씩 분류·요약해서 CSV 하나로 모은다.
# 사용법:
#   .\classify_responses.ps1                          # 기본: .\응답 폴더 -> .\응답_분류.csv
#   .\classify_responses.ps1 -Folder D:\설문\응답 -Output 결과.csv
#   .\classify_responses.ps1 -Categories "칭찬,불만,질문,제안,기타"
#   .\classify_responses.ps1 -Limit 3                 # 앞에서 3개만 시험
# 중간에 멈춰도 다시 실행하면 이미 처리한 파일은 건너뛴다.
param(
    [string]$Folder     = (Join-Path $PSScriptRoot "응답"),
    [string]$Output     = (Join-Path $PSScriptRoot "응답_분류.csv"),
    [string]$Categories = "칭찬,불만,질문,제안,기타",
    [string]$Model      = "haiku",
    [int]$Limit         = 0      # 0이면 전부, 3이면 앞에서 3개만 (시험용)
)

# 한글이 깨지지 않게 claude와 주고받는 문자를 UTF-8로 맞춘다
$utf8 = New-Object Text.UTF8Encoding $false
$global:OutputEncoding = $utf8   # 스크립트 안에서만 바꾸면 파이프에 적용되지 않는다
[Console]::OutputEncoding = $utf8

$claude = "C:\Users\COMSW\.local\bin\claude.exe"
if (-not (Test-Path $Folder)) { Write-Host "폴더가 없습니다: $Folder" -ForegroundColor Red; exit 1 }

# 이름 속 숫자를 숫자 크기대로 정렬한다 (1, 2, 10 순서). 그냥 Sort-Object Name은 글자 순서라 1, 10, 2가 된다.
# 비교할 때만 숫자 앞에 0을 채워 자릿수를 맞춘다: 2.txt -> 0000000002.txt
$naturalKey = { [regex]::Replace($_.Name, '\d+', { param($m) $m.Value.PadLeft(10, '0') }) }
$files = @(Get-ChildItem -Path $Folder -Filter *.txt | Sort-Object $naturalKey, Name)
if ($Limit -gt 0) { $files = @($files | Select-Object -First $Limit) }
if ($files.Count -eq 0) { Write-Host "txt 파일이 없습니다: $Folder" -ForegroundColor Red; exit 1 }

# 이미 처리한 파일 (다시 실행할 때 건너뛰기)
$done = @{}
if (Test-Path $Output) {
    # 실패했던 줄은 지우고 다시 처리한다
    $kept = @(Import-Csv $Output -Encoding UTF8 | Where-Object { $_.상태 -eq "완료" })
    Remove-Item $Output
    if ($kept.Count) { $kept | Export-Csv -Path $Output -NoTypeInformation -Encoding UTF8 }
    $kept | ForEach-Object { $done[$_.파일] = $true }
}

# 지시문은 표준입력으로 넘긴다. Windows PowerShell 5.1은 외부 프로그램 인자 안의 큰따옴표를 지워서
# JSON 예시를 인자로 넘기면 깨진다.
$instruction = @"
아래 [응답] 부분의 글은 응답 하나다. 분류와 요약을 JSON 한 줄로만 출력해라. 다른 말, 코드블록 표시는 쓰지 마라.
- 분류: 다음 중 정확히 하나만 고른다 → $($Categories -replace ',', ', ')
- 요약: 한국어 한 문장, 50자 이내
형식: {"분류": "...", "요약": "..."}

[응답]
"@

$i = 0
foreach ($f in $files) {
    $i++
    if ($done.ContainsKey($f.Name)) { Write-Host "[$i/$($files.Count)] $($f.Name) 건너뜀 (이미 완료)"; continue }
    Write-Host "[$i/$($files.Count)] $($f.Name) 처리 중..." -NoNewline

    $text = Get-Content -Path $f.FullName -Raw -Encoding UTF8
    $row = [ordered]@{ 파일 = $f.Name; 분류 = ""; 요약 = ""; 상태 = "" }

    if ([string]::IsNullOrWhiteSpace($text)) {
        $row.상태 = "빈 파일"
    } else {
        # 지시문과 글을 표준입력으로 넘긴다 (따옴표·줄바꿈이 있어도 안전)
        $answer = (($instruction + "`n" + $text) | & $claude -p "표준입력의 지시를 따르라." --model $Model 2>&1 | Out-String)
        $json = [regex]::Match($answer, '\{[\s\S]*\}').Value
        try {
            $r = $json | ConvertFrom-Json
            if (-not $r.분류 -or ($Categories -split ',') -notcontains $r.분류) { throw "분류 없음" }
            $row.분류 = $r.분류
            $row.요약 = $r.요약
            $row.상태 = "완료"
        } catch {
            $row.상태 = "실패: " + ($answer.Trim() -replace '\s+', ' ').Substring(0, [Math]::Min(80, $answer.Trim().Length))
        }
    }

    # 한 건씩 바로 저장 (BOM 있는 UTF-8이라 엑셀에서 한글이 안 깨짐)
    [pscustomobject]$row | Export-Csv -Path $Output -Append -NoTypeInformation -Encoding UTF8
    Write-Host " $($row.상태) $($row.분류)"
}

Write-Host "`n끝: $Output" -ForegroundColor Green
Import-Csv $Output -Encoding UTF8 | Group-Object 분류 | Sort-Object Count -Descending |
    ForEach-Object { Write-Host ("  {0}: {1}건" -f $(if ($_.Name) { $_.Name } else { "(없음)" }), $_.Count) }
