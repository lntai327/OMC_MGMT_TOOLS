# --- CF ---
$serverName   = "localhost\SQLEXPRESS"
$databaseName = "omc_mgmt_desktop"
$localBackupDir = "E:\backup\sql_server"
$remoteBackupDir = "\\IP_NAS\SQL_Backups" #
$retentionDays = 7

if (!(Test-Path -Path $localBackupDir)) {
    New-Item -ItemType Directory -Path $localBackupDir | Out-Null
}

$dateTag = Get-Date -Format "yyyyMMdd_HHmmss"
$dayOfYear = (Get-Date).DayOfYear

# Ngày chẵn : Full Backup, ngày lẻ : Differential Backup
if ($dayOfYear % 2 -eq 0) {
    $backupType = "Full"
    $backupFileName = "$databaseName`_FULL_$dateTag.bak"
    $backupQuery = "BACKUP DATABASE [$databaseName] TO DISK = N'$localBackupDir\$backupFileName' WITH NOFORMAT, NOINIT, NAME = N'$databaseName-Full Backup', SKIP, NOREWIND, NOUNLOAD, STATS = 10"
} else {
    $backupType = "Diff"
    $backupFileName = "$databaseName`_DIFF_$dateTag.bak"
    $backupQuery = "BACKUP DATABASE [$databaseName] TO DISK = N'$localBackupDir\$backupFileName' WITH DIFFERENTIAL, NOFORMAT, NOINIT, NAME = N'$databaseName-Differential Backup', SKIP, NOREWIND, NOUNLOAD, STATS = 10"
}

Write-Host "Dang thuc hien $backupType backup cho database $databaseName..."

# Do backup bằng .NET SqlClient
try {
    $connectionString = "Server=$serverName;Database=master;Integrated Security=True;"
    $connection = New-Object System.Data.SqlClient.SqlConnection($connectionString)
    $command = New-Object System.Data.SqlClient.SqlCommand($backupQuery, $connection)
    
    $connection.Open()
    $command.ExecuteNonQuery()
    $connection.Close()
    Write-Host "Backup thanh cong: $backupFileName"
} catch {
    Write-Error "Loi khi backup: $_"
    exit
}

# Copy file sang NAS
# try {
#     Write-Host "Dang copy file sang NAS ($remoteBackupDir)..."
#     Copy-Item -Path "$localBackupDir\$backupFileName" -Destination $remoteBackupDir -Force
#     Write-Host "Copy thanh cong!"
# } catch {
#     Write-Warning "Khong the copy sang NAS: $_"
# }

# Xóa các file backup local cũ hơn số ngày quy định
Get-ChildItem -Path $localBackupDir -Filter "$databaseName`_*.bak" | Where-Object { $_.CreationTime -lt (Get-Date).AddDays(-$retentionDays) } | Remove-Item -Force
Write-Host "Da don dep cac file backup cu hon $retentionDays ngay."