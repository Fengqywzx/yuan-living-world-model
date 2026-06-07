Set WshShell = CreateObject("WScript.Shell")
WshShell.CurrentDirectory = "C:\Users\18612\Desktop\万子轩的项目2\渊"
WshShell.Run "pythonw.exe core\orchestrator.py daemon --interval 300", 0, False
