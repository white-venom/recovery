<#
.SYNOPSIS
    Strictly read-only inspection of desktop disks, partitions, free space, and recovery status.
    Never modifies, repairs, formats, or deletes anything.
#>

Write-Host "=== 1. PHYSICAL DISKS ===" -ForegroundColor Cyan
Get-Disk | Select-Object Number, FriendlyName, BusType, OperationalStatus,
    @{Name='SizeGB'; Expression={[math]::Round($_.Size / 1GB, 2)}},
    PartitionStyle, IsOffline, IsReadOnly |
    Format-Table -AutoSize

Write-Host "=== 2. PARTITIONS & VOLUMES ===" -ForegroundColor Cyan
Get-Partition | Select-Object DiskNumber, PartitionNumber, DriveLetter,
    @{Name='SizeGB'; Expression={[math]::Round($_.Size / 1GB, 2)}},
    Type |
    Format-Table -AutoSize

Get-Volume | Where-Object { $_.DriveType -eq 'Fixed' } |
    Select-Object DriveLetter, FileSystemLabel, FileSystem, HealthStatus,
        @{Name='SizeGB'; Expression={[math]::Round($_.Size / 1GB, 2)}},
        @{Name='FreeGB'; Expression={[math]::Round($_.SizeRemaining / 1GB, 2)}} |
    Format-Table -AutoSize

Write-Host "=== 3. CHKNTFS STATUS ON E: ===" -ForegroundColor Cyan
if (Test-Path "E:\") {
    chkntfs E:
} else {
    Write-Host "E:\ not currently mounted."
}

Write-Host "=== 4. EXISTING RECOVERY OUTPUT CHECK ===" -ForegroundColor Cyan
$targets = @(
    "D:\New folder (3)",
    "C:\Users\Manbhvan Fashion\Downloads\recovery"
)
foreach ($t in $targets) {
    if (Test-Path -LiteralPath $t) {
        $stats = Get-ChildItem -LiteralPath $t -Recurse -File -ErrorAction SilentlyContinue |
            Measure-Object -Property Length -Sum
        $gb = [math]::Round(($stats.Sum / 1GB), 2)
        Write-Host "$t -> $($stats.Count) files, $gb GB"
    } else {
        Write-Host "$t -> NOT FOUND"
    }
}

Write-Host "=== 5. VIDEO-CHUNK-PLAN.txt & RECUVA CHECK ===" -ForegroundColor Cyan
$planMatches = Get-ChildItem -Path "C:\Users", "D:\" -Filter "VIDEO-CHUNK-PLAN.txt" -Recurse -Depth 4 -ErrorAction SilentlyContinue |
    Select-Object -ExpandProperty FullName
if ($planMatches) {
    $planMatches | ForEach-Object { Write-Host "Found plan: $_" }
} else {
    Write-Host "VIDEO-CHUNK-PLAN.txt not found in quick search (C:\Users, D:\ depth 4)."
}

$recuvaPaths = @(
    "C:\Program Files\Recuva\recuva64.exe",
    "C:\Program Files\Recuva\recuva.exe",
    "C:\Program Files (x86)\Recuva\recuva.exe"
)
foreach ($p in $recuvaPaths) {
    if (Test-Path -LiteralPath $p) {
        Write-Host "Recuva found: $p"
    }
}
