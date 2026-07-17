' Inicia o ClockIn Reminder escondido (sem janela de terminal).
' Detecta o pythonw.exe automaticamente, entao funciona em qualquer PC.
Set shell = CreateObject("WScript.Shell")
Set fso = CreateObject("Scripting.FileSystemObject")

scriptDir = fso.GetParentFolderName(WScript.ScriptFullName)
target = scriptDir & "\clockin_reminder.py"

' 1) Se existir um caminho fixo definido abaixo, usa ele (opcional).
'    Descomente e ajuste a linha se o Python nao estiver no PATH:
' pythonw = "C:\Caminho\Para\pythonw.exe"

pythonw = ""

' 2) Procura o pythonw em locais comuns de instalacao.
If pythonw = "" Then
    userProfile = shell.ExpandEnvironmentStrings("%LOCALAPPDATA%")
    candidatos = Array( _
        userProfile & "\Programs\Python\Python314\pythonw.exe", _
        userProfile & "\Programs\Python\Python313\pythonw.exe", _
        userProfile & "\Programs\Python\Python312\pythonw.exe", _
        "C:\Python314\pythonw.exe", _
        "C:\Python313\pythonw.exe", _
        "C:\Python312\pythonw.exe" _
    )
    For Each c In candidatos
        If fso.FileExists(c) Then
            pythonw = c
            Exit For
        End If
    Next
End If

' 3) Ultimo recurso: confia no PATH do sistema.
If pythonw = "" Then
    pythonw = "pythonw.exe"
End If

' 0 = janela oculta, False = nao esperar terminar
shell.Run """" & pythonw & """ """ & target & """", 0, False
