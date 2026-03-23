from PyQt6.QtWidgets import (QApplication, QMainWindow, QPushButton, QLabel, 
                             QFileDialog, QVBoxLayout, QHBoxLayout, QWidget, 
                             QTextEdit, QGroupBox, QFrame)
from PyQt6.QtCore import Qt, QMimeData, QSize
from PyQt6.QtGui import QDragEnterEvent, QDropEvent, QPixmap, QColor, QPalette
import os
import sys
import qrcode
from io import BytesIO
from server import start_server, stop_server, get_wifi_ssid

class FileShareApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.initUI()
        self.file_path = ""
        self.share_url = ""
        self.is_sharing = False
    
    def initUI(self):
        """初始化用户界面"""
        self.setWindowTitle("局域网文件分享工具")
        self.setGeometry(100, 100, 550, 580)
        
        # 设置现代化样式
        self.setStyleSheet(self.get_stylesheet())
        
        # 主布局
        main_layout = QVBoxLayout()
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(20, 20, 20, 20)
        
        # 使用提示
        hint_label = QLabel("使用说明：1. 手机和电脑连接同一个网络/WiFi 2. 拖拽文件或点击选择文件 3. 点击开始分享 4. 扫描二维码或复制链接下载")
        hint_label.setObjectName("hintLabel")
        hint_label.setWordWrap(True)
        hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(hint_label)
        
        # 文件选择区域
        file_group = QGroupBox("文件选择")
        file_group.setObjectName("fileGroup")
        file_layout = QVBoxLayout()
        file_layout.setSpacing(10)
        
        # 拖拽提示
        self.drop_label = QLabel("请拖拽文件到此处，或点击下方按钮选择文件")
        self.drop_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.drop_label.setObjectName("dropLabel")
        self.drop_label.setMinimumHeight(120)
        self.drop_label.setAcceptDrops(True)
        self.drop_label.dragEnterEvent = self.dragEnterEvent
        self.drop_label.dropEvent = self.dropEvent
        file_layout.addWidget(self.drop_label)
        
        # 选择文件按钮
        select_button = QPushButton("选择文件")
        select_button.setObjectName("selectButton")
        select_button.clicked.connect(self.select_file)
        file_layout.addWidget(select_button)
        
        # 文件信息显示
        self.file_info = QTextEdit()
        self.file_info.setObjectName("fileInfo")
        self.file_info.setReadOnly(True)
        self.file_info.setMinimumHeight(60)
        file_layout.addWidget(self.file_info)
        
        file_group.setLayout(file_layout)
        main_layout.addWidget(file_group)
        
        # 分享区域
        share_group = QGroupBox("分享信息")
        share_group.setObjectName("shareGroup")
        share_layout = QVBoxLayout()
        share_layout.setSpacing(10)
        
        # 二维码显示
        self.qr_label = QLabel()
        self.qr_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_label.setObjectName("qrLabel")
        self.qr_label.setMinimumHeight(200)
        share_layout.addWidget(self.qr_label)
        
        # WiFi 名称
        self.wifi_label = QLabel("当前 WiFi：")
        self.wifi_label.setObjectName("wifiLabel")
        share_layout.addWidget(self.wifi_label)
        
        self.wifi_display = QTextEdit()
        self.wifi_display.setObjectName("wifiDisplay")
        self.wifi_display.setReadOnly(True)
        self.wifi_display.setMinimumHeight(40)
        share_layout.addWidget(self.wifi_display)
        
        # 显示 WiFi 名称
        self.update_wifi_info()
        
        # 分享链接
        self.url_label = QLabel("分享链接：")
        self.url_label.setObjectName("urlLabel")
        share_layout.addWidget(self.url_label)
        
        self.url_display = QTextEdit()
        self.url_display.setObjectName("urlDisplay")
        self.url_display.setReadOnly(True)
        self.url_display.setMinimumHeight(60)
        share_layout.addWidget(self.url_display)
        
        share_group.setLayout(share_layout)
        main_layout.addWidget(share_group)
        
        # 控制按钮区域
        control_layout = QHBoxLayout()
        control_layout.setSpacing(10)
        
        self.start_button = QPushButton("开始分享")
        self.start_button.setObjectName("startButton")
        self.start_button.clicked.connect(self.start_share)
        control_layout.addWidget(self.start_button)
        
        self.stop_button = QPushButton("停止分享")
        self.stop_button.setObjectName("stopButton")
        self.stop_button.clicked.connect(self.stop_share)
        self.stop_button.setEnabled(False)
        control_layout.addWidget(self.stop_button)
        
        self.copy_button = QPushButton("复制链接")
        self.copy_button.setObjectName("copyButton")
        self.copy_button.clicked.connect(self.copy_url)
        self.copy_button.setEnabled(False)
        control_layout.addWidget(self.copy_button)
        
        self.clear_button = QPushButton("清空")
        self.clear_button.setObjectName("clearButton")
        self.clear_button.clicked.connect(self.clear_all)
        control_layout.addWidget(self.clear_button)
        
        main_layout.addLayout(control_layout)
        
        # 设置中心部件
        central_widget = QWidget()
        central_widget.setObjectName("centralWidget")
        central_widget.setLayout(main_layout)
        self.setCentralWidget(central_widget)
    
    def get_stylesheet(self):
        """获取现代化样式表"""
        return """
        /* 主窗口样式 */
        QMainWindow {
            background-color: #f0f0f0;
        }
        
        /* 中心部件 */
        #centralWidget {
            background-color: #f0f0f0;
        }
        
        /* 分组框样式 */
        QGroupBox {
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 10px;
            margin-top: 10px;
            padding: 15px;
        }
        
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px;
            font-weight: bold;
            color: #333;
        }
        
        /* 拖拽区域 */
        #dropLabel {
            background-color: #f8f9fa;
            border: 2px dashed #ced4da;
            border-radius: 8px;
            font-size: 14px;
            color: #6c757d;
            padding: 20px;
        }
        
        #dropLabel:hover {
            border-color: #007bff;
            background-color: #e3f2fd;
        }
        
        /* 按钮样式 */
        QPushButton {
            background-color: #6c757d;
            color: white;
            border: none;
            border-radius: 6px;
            padding: 8px 16px;
            font-size: 14px;
            font-weight: 500;
            min-width: 100px;
        }
        
        QPushButton:hover {
            background-color: #5a6268;
        }
        
        QPushButton:pressed {
            background-color: #495057;
        }
        
        QPushButton:disabled {
            background-color: #adb5bd;
            color: #e9ecef;
        }
        
        /* 特殊按钮样式 */
        #startButton {
            background-color: #007bff;
        }
        
        #startButton:hover {
            background-color: #0069d9;
        }
        
        #startButton:pressed {
            background-color: #0056b3;
        }
        
        #stopButton {
            background-color: #6c757d;
        }
        
        #stopButton:hover {
            background-color: #5a6268;
        }
        
        #stopButton:pressed {
            background-color: #495057;
        }
        
        #copyButton {
            background-color: #6c757d;
        }
        
        #copyButton:hover {
            background-color: #5a6268;
        }
        
        #copyButton:pressed {
            background-color: #495057;
        }
        
        #clearButton {
            background-color: #6c757d;
            color: white;
        }
        
        #clearButton:hover {
            background-color: #5a6268;
        }
        
        #clearButton:pressed {
            background-color: #495057;
        }
        
        /* 文本编辑框样式 */
        QTextEdit {
            background-color: #f8f9fa;
            border: 1px solid #ced4da;
            border-radius: 6px;
            padding: 8px;
            font-size: 14px;
        }
        
        QTextEdit:focus {
            border-color: #007bff;
            outline: none;
        }
        
        /* 标签样式 */
        #urlLabel, #wifiLabel {
            font-size: 14px;
            font-weight: 500;
            color: #495057;
        }
        
        /* 二维码标签 */
        #qrLabel {
            background-color: white;
            border: 1px solid #e0e0e0;
            border-radius: 8px;
            padding: 10px;
        }
        
        /* 使用提示标签 */
        #hintLabel {
            background-color: #e3f2fd;
            border: 1px solid #bbdefb;
            border-radius: 6px;
            padding: 10px;
            font-size: 13px;
            color: #1976d2;
        }
        """
    
    def dragEnterEvent(self, event: QDragEnterEvent):
        """处理拖拽进入事件"""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()
    
    def dropEvent(self, event: QDropEvent):
        """处理拖拽放下事件"""
        urls = event.mimeData().urls()
        if urls:
            file_path = urls[0].toLocalFile()
            if os.path.isfile(file_path):
                self.file_path = file_path
                self.update_file_info()
                # 重新选择文件后，启用开始分享按钮
                if self.is_sharing:
                    self.start_button.setEnabled(True)
                    self.stop_button.setEnabled(False)
                    self.copy_button.setEnabled(False)
                    self.is_sharing = False
                    # 清空二维码和链接
                    self.qr_label.clear()
                    self.url_display.clear()
    
    def select_file(self):
        """选择文件"""
        file_dialog = QFileDialog()
        file_path, _ = file_dialog.getOpenFileName(self, "选择文件", "", "所有文件 (*.*)")
        if file_path:
            self.file_path = file_path
            self.update_file_info()
            # 重新选择文件后，启用开始分享按钮
            if self.is_sharing:
                self.start_button.setEnabled(True)
                self.stop_button.setEnabled(False)
                self.copy_button.setEnabled(False)
                self.is_sharing = False
                # 清空二维码和链接
                self.qr_label.clear()
                self.url_display.clear()
    
    def update_file_info(self):
        """更新文件信息"""
        if self.file_path:
            file_name = os.path.basename(self.file_path)
            file_size = os.path.getsize(self.file_path)
            # 格式化文件大小
            if file_size < 1024:
                size_str = f"{file_size} B"
            elif file_size < 1024 * 1024:
                size_str = f"{file_size / 1024:.2f} KB"
            else:
                size_str = f"{file_size / (1024 * 1024):.2f} MB"
            
            info = f"文件名: {file_name}\n文件大小: {size_str}"
            self.file_info.setPlainText(info)
    
    def start_share(self):
        """开始分享"""
        if not self.file_path:
            self.file_info.setPlainText("请先选择文件")
            return
        
        try:
            # 启动 HTTP 服务
            self.share_url = start_server(self.file_path)
            self.url_display.setPlainText(self.share_url)
            
            # 生成二维码
            self.generate_qr_code()
            
            # 更新按钮状态
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.copy_button.setEnabled(True)
            self.is_sharing = True
        except Exception as e:
            self.file_info.setPlainText(f"启动服务失败: {str(e)}")
    
    def stop_share(self):
        """停止分享"""
        try:
            # 停止 HTTP 服务
            stop_server()
            
            # 清空二维码和链接
            self.qr_label.clear()
            self.url_display.clear()
            
            # 更新按钮状态
            self.start_button.setEnabled(True)
            self.stop_button.setEnabled(False)
            self.copy_button.setEnabled(False)
            self.is_sharing = False
        except Exception as e:
            self.file_info.setPlainText(f"停止服务失败: {str(e)}")
    
    def copy_url(self):
        """复制链接到剪贴板"""
        if self.share_url:
            clipboard = QApplication.clipboard()
            clipboard.setText(self.share_url)
            self.file_info.setPlainText("链接已复制到剪贴板")
    
    def update_wifi_info(self):
        """更新 WiFi 信息"""
        wifi_name = get_wifi_ssid()
        self.wifi_display.setPlainText(wifi_name)
    
    def clear_all(self):
        """清空所有信息"""
        # 如果正在分享，先停止服务
        if self.is_sharing:
            self.stop_share()
        
        # 清空文件信息
        self.file_path = ""
        self.share_url = ""
        self.file_info.clear()
        self.url_display.clear()
        self.qr_label.clear()
        
        # 重置按钮状态
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.copy_button.setEnabled(False)
        self.is_sharing = False
    
    def generate_qr_code(self):
        """生成二维码"""
        if self.share_url:
            # 创建二维码
            qr = qrcode.QRCode(
                version=1,
                error_correction=qrcode.constants.ERROR_CORRECT_L,
                box_size=10,
                border=4,
            )
            qr.add_data(self.share_url)
            qr.make(fit=True)
            
            # 生成图像
            img = qr.make_image(fill_color="black", back_color="white")
            
            # 转换为 QPixmap
            buffer = BytesIO()
            img.save(buffer, format="PNG")
            buffer.seek(0)
            pixmap = QPixmap()
            pixmap.loadFromData(buffer.read())
            
            # 调整大小并显示
            scaled_pixmap = pixmap.scaled(200, 200, Qt.AspectRatioMode.KeepAspectRatio)
            self.qr_label.setPixmap(scaled_pixmap)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = FileShareApp()
    window.show()
    sys.exit(app.exec())