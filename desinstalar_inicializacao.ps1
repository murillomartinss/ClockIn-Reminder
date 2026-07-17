# Remove o ClockIn Reminder da inicializacao do Windows.
$startup = [Environment]::GetFolderPath("Startup")
$lnk = Join-Path $startup "ClockIn Reminder.lnk"
if (Test-Path $lnk) {
    Remove-Item $lnk -Force
    Write-Host "Atalho de inicializacao removido."
} else {
    Write-Host "Nenhum atalho de inicializacao encontrado."
}
Write-Host "Obs: isso nao encerra um processo ja em execucao."
Write-Host "Para encerrar agora, abra o Gerenciador de Tarefas e finalize 'pythonw.exe'."
