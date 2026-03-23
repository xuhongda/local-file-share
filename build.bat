@echo off

rem 激活虚拟环境
call venv\Scripts\Activate.ps1

rem 执行打包命令
pyinstaller --onefile --noconsole main.py

echo 打包完成！
echo 可执行文件位于 dist 目录中

pause