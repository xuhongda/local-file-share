# 激活虚拟环境
& venv\Scripts\Activate.ps1

# 执行打包命令
pyinstaller --onefile --noconsole --name onlyShare main.py

Write-Host "打包完成！" -ForegroundColor Green
Write-Host "可执行文件位于 dist 目录中" -ForegroundColor Green

# 暂停
Read-Host "按 Enter 键退出..."