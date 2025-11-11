Set objShell = CreateObject("WScript.Shell")

' Kill any process on port 5003
objShell.Run "cmd /c for /f ""tokens=5"" %a in ('netstat -ano ^| findstr :5003') do taskkill /F /PID %a", 0, True
WScript.Sleep 500

' Start server
objShell.Run "C:\msworks\tmuter\start_mute_server.bat", 0, False

Set objShell = Nothing