# Cria um atalho na pasta de Inicializacao do Windows para o ClockIn Reminder.
# Assim ele inicia automaticamente (e escondido) toda vez que voce liga o PC.
# Rode com: clique direito -> "Executar com PowerShell"  (ou no terminal abaixo)

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
$vbs = Join-Path $scriptDir "start_reminder.vbs"
$startup = [Environment]::GetFolderPath("Startup")
$lnk = Join-Path $startup "ClockIn Reminder.lnk"

$shell = New-Object -ComObject WScript.Shell
$shortcut = $shell.CreateShortcut($lnk)
$shortcut.TargetPath = "wscript.exe"
$shortcut.Arguments = '"' + $vbs + '"'
$shortcut.WorkingDirectory = $scriptDir
$shortcut.Description = "Lembrete de bater o ponto"
$shortcut.Save()

Write-Host "Atalho criado em:" $lnk
Write-Host "O ClockIn Reminder vai iniciar automaticamente no proximo login."
Write-Host "Para iniciar agora sem reiniciar, de dois cliques em start_reminder.vbs"
