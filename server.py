from flask import Flask, send_file, request
import os
import socket

app = Flask(__name__)

# 全局变量存储当前分享的文件信息
current_file = None
file_path = ""

@app.route('/<path:filename>')
def download_file(filename):
    """处理文件下载请求"""
    if not file_path or not os.path.exists(file_path):
        return "文件不存在", 404
    
    # 发送文件，设置为附件形式下载
    return send_file(file_path, as_attachment=True, download_name=filename)

def get_local_ip():
    """获取本机局域网 IP 地址"""
    try:
        # 创建一个 UDP 套接字并连接到外部地址
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(('8.8.8.8', 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return '127.0.0.1'

def get_wifi_ssid():
    """获取当前连接的 WiFi 名称"""
    try:
        import subprocess
        # 执行 netsh 命令获取 WiFi 信息
        output = subprocess.check_output(['netsh', 'wlan', 'show', 'interfaces'], 
                                       shell=True, stderr=subprocess.STDOUT)
        # 解码输出，使用 GBK 编码（Windows 命令行默认编码）
        output = output.decode('gbk', errors='ignore')
        # 解析输出获取 SSID
        for line in output.split('\n'):
            line = line.strip()
            if line.startswith('SSID'):
                ssid = line.split(':', 1)[1].strip()
                if ssid:
                    return ssid
        return "未连接到 WiFi"
    except Exception as e:
        # 详细错误信息，仅在调试时使用
        # print(f"获取 WiFi 信息失败: {str(e)}")
        return "无法获取 WiFi 信息"

def start_server(file_path_, port=5000):
    """启动 HTTP 服务"""
    global file_path
    file_path = file_path_
    
    # 获取局域网 IP
    local_ip = get_local_ip()
    
    # 启动服务（非阻塞方式）
    import threading
    thread = threading.Thread(target=lambda: app.run(host='0.0.0.0', port=port, debug=False))
    thread.daemon = True
    thread.start()
    
    # 生成分享链接
    filename = os.path.basename(file_path_)
    share_url = f"http://{local_ip}:{port}/{filename}"
    
    return share_url

def stop_server():
    """停止 HTTP 服务"""
    # Flask 开发服务器无法优雅停止，这里通过设置文件路径为空来模拟
    global file_path
    file_path = ""

if __name__ == '__main__':
    # 测试服务
    test_file = "test.txt"
    with open(test_file, 'w') as f:
        f.write("Hello, World!")
    
    url = start_server(test_file)
    print(f"分享链接: {url}")
    
    # 等待用户输入
    input("按 Enter 键停止服务...")
    stop_server()
    
    # 清理测试文件
    if os.path.exists(test_file):
        os.remove(test_file)