# GNINA GPU 실행 도우미 (gnina_gpu_run.ps1)
# ==========================================
# Docker/GNINA를 GPU로 실행하고 결과를 새 파일에 저장합니다. (기존 결과 덮어쓰기 방지)
#
# 사용 예:
#   .\gnina_gpu_run.ps1 -Protein "D:\GNINA실습\protein.pdb" -Ligand "D:\GNINA실습\ligand.sdf"
#   .\gnina_gpu_run.ps1 -Protein "..." -Ligand "..." -Dock
#   .\gnina_gpu_run.ps1 -Protein "..." -Ligand "..." -NoGpu

param(
    [string]$Protein = "",
    [string]$Ligand = "",
    [string]$Image = "gnina/gnina:v1.3.3",
    [string]$OutFile = "",
    [switch]$Dock,
    [switch]$NoGpu
)

try { [Console]::OutputEncoding = [System.Text.Encoding]::UTF8 } catch {}

function Fail($msg) { Write-Host "ERROR: $msg" -ForegroundColor Red; exit 1 }

if ([string]::IsNullOrWhiteSpace($Protein)) { Fail "-Protein 값을 주세요." }
if ([string]::IsNullOrWhiteSpace($Ligand)) { Fail "-Ligand 값을 주세요." }

# 1) 파일 확인
if (-not (Test-Path -LiteralPath $Protein)) { Fail "단백질 파일 없음: $Protein" }
if (-not (Test-Path -LiteralPath $Ligand)) { Fail "리간드 파일 없음: $Ligand" }
$Protein = (Resolve-Path -LiteralPath $Protein).Path
$Ligand = (Resolve-Path -LiteralPath $Ligand).Path

$pDir = [System.IO.Path]::GetDirectoryName($Protein)
$lDir = [System.IO.Path]::GetDirectoryName($Ligand)
if ($pDir -ne $lDir) { Fail "단백질과 리간드가 같은 폴더에 있어야 합니다. ($pDir / $lDir)" }
$MountDir = $pDir
$pName = [System.IO.Path]::GetFileName($Protein)
$lName = [System.IO.Path]::GetFileName($Ligand)

# 2) Docker 확인/시작
docker info *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "Docker가 꺼져 있습니다. Docker Desktop을 시작합니다..." -ForegroundColor Yellow
    $dd = "C:\Program Files\Docker\Docker\Docker Desktop.exe"
    if (-not (Test-Path -LiteralPath $dd)) { Fail "Docker Desktop 실행 파일을 찾을 수 없습니다: $dd" }
    Start-Process $dd
    $ready = $false
    for ($i = 0; $i -lt 30; $i++) {
        Start-Sleep -Seconds 4
        docker info *> $null
        if ($LASTEXITCODE -eq 0) { $ready = $true; break }
    }
    if (-not $ready) { Fail "Docker가 120초 안에 준비되지 않았습니다. Docker Desktop 상태를 확인하세요." }
}
Write-Host "Docker 준비 완료." -ForegroundColor Green

# 3) 출력 파일 (덮어쓰기 방지)
if ([string]::IsNullOrWhiteSpace($OutFile)) {
    $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $OutFile = Join-Path $MountDir "gnina_result_$stamp.txt"
} elseif (Test-Path -LiteralPath $OutFile) {
    $stamp = Get-Date -Format "yyyyMMdd_HHmmss"
    $OutFile = [IO.Path]::Combine([IO.Path]::GetDirectoryName($OutFile), ([IO.Path]::GetFileNameWithoutExtension($OutFile) + "_$stamp" + [IO.Path]::GetExtension($OutFile)))
    Write-Host "기존 파일 보호: 새 파일로 저장 -> $OutFile" -ForegroundColor Yellow
}

# 4) 명령 구성
$gpuArgs = @()
if (-not $NoGpu) { $gpuArgs = @("--gpus", "all") }
$scoreArgs = @()
if (-not $Dock) { $scoreArgs = @("--score_only") }

$dockerArgs = @("run", "--pull=never", "--rm") + $gpuArgs + @(
    "-v", "${MountDir}:/data", $Image,
    "gnina", "-r", "/data/$pName", "-l", "/data/$lName"
) + $scoreArgs

Write-Host ("실행: docker " + ($dockerArgs -join " ")) -ForegroundColor Cyan

# 5) 실행 + 로그 저장
$start = Get-Date
$output = & docker @dockerArgs 2>&1
$code = $LASTEXITCODE
$elapsed = [math]::Round(((Get-Date) - $start).TotalSeconds, 2)

$output | Tee-Object -FilePath $OutFile | Out-Host

$mode = if ($Dock) { "dock" } else { "score_only" }
Add-Content -LiteralPath $OutFile -Value ("`n# EXIT_CODE=$code  ELAPSED_SEC=$elapsed  GPU=" + (-not $NoGpu) + "  MODE=$mode") -Encoding UTF8

Write-Host "`n종료 코드: $code | 소요: $elapsed 초 | 저장: $OutFile" -ForegroundColor $(if ($code -eq 0) { "Green" } else { "Red" })
exit $code
