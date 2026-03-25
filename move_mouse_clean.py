import sys
import os
import pyautogui
import time
import threading
import random
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QSlider, QPushButton, QSpinBox, QComboBox, QFrame
)
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QFont

# DPI uyarılarını bastır
os.environ['QT_QPA_PLATFORM_PLUGIN_PATH'] = ''
os.environ['QT_SCALE_FACTOR'] = '1'
os.environ['QT_AUTO_SCREEN_SCALE_FACTOR'] = '0'

pyautogui.FAILSAFE = True

class MouseMoverSignals(QObject):
    update_signal = pyqtSignal(str)
    stats_signal = pyqtSignal(int, int)

class MouseMover(threading.Thread):
    def __init__(self, interval, distance, signals):
        super().__init__(daemon=True)
        self.interval = interval
        self.distance = distance
        self.running = False
        self.signals = signals
        self.movement_count = 0
        self.start_time = None

    def run(self):
        self.running = True
        self.start_time = time.time()
        self.movement_count = 0
        
        while self.running:
            try:
                current_x, current_y = pyautogui.position()
                
                directions = [
                    (self.distance, self.distance),
                    (-self.distance, -self.distance),
                    (self.distance, -self.distance),
                    (-self.distance, self.distance),
                ]
                
                direction = random.choice(directions)
                new_x = current_x + direction[0]
                new_y = current_y + direction[1]
                
                new_x = max(0, min(new_x, 1920))
                new_y = max(0, min(new_y, 1080))
                
                pyautogui.moveTo(new_x, new_y, duration=0.2)
                self.movement_count += 1
                
                elapsed = int(time.time() - self.start_time)
                self.signals.update_signal.emit(f"Hareket: #{self.movement_count}")
                self.signals.stats_signal.emit(self.movement_count, elapsed)
                
                time.sleep(self.interval)
            except Exception as e:
                self.signals.update_signal.emit(f"Hata: {str(e)}")
                break

    def stop(self):
        self.running = False

class MoveMouseApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.mouse_mover = None
        self.signals = MouseMoverSignals()
        self.signals.update_signal.connect(self.update_status)
        self.signals.stats_signal.connect(self.update_stats)
        
        self.init_ui()
        self.setWindowTitle("🖱️ Move Mouse PRO")
        self.setGeometry(100, 100, 600, 700)
        self.setStyleSheet(self.get_stylesheet())
        
    def get_stylesheet(self):
        return """
        QMainWindow {
            background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                stop:0 #667eea, stop:1 #764ba2);
        }
        
        QLabel {
            color: white;
            font-weight: bold;
        }
        
        #title_label {
            font-size: 32px;
            margin-bottom: 10px;
            color: white;
            font-weight: bold;
        }
        
        #subtitle_label {
            font-size: 14px;
            color: rgba(255, 255, 255, 0.9);
            margin-bottom: 20px;
        }
        
        #status_frame {
            background: rgba(255, 255, 255, 0.15);
            border-radius: 15px;
            padding: 20px;
            border: 2px solid rgba(255, 255, 255, 0.2);
        }
        
        #settings_frame {
            background: rgba(255, 255, 255, 0.1);
            border-radius: 15px;
            padding: 20px;
            border: 2px solid rgba(255, 255, 255, 0.15);
        }
        
        #stats_label {
            font-size: 18px;
            color: #FFD700;
            font-weight: bold;
        }
        
        #info_label {
            font-size: 12px;
            color: rgba(255, 255, 255, 0.8);
            margin-bottom: 5px;
        }
        
        QSlider::groove:horizontal {
            border: none;
            height: 8px;
            background: rgba(255, 255, 255, 0.3);
            border-radius: 4px;
        }
        
        QSlider::handle:horizontal {
            background: white;
            border: 2px solid white;
            width: 18px;
            margin: -5px 0;
            border-radius: 9px;
        }
        
        QSlider::handle:horizontal:hover {
            background: #FFD700;
        }
        
        QPushButton {
            background: white;
            color: #667eea;
            border: none;
            border-radius: 10px;
            padding: 12px 24px;
            font-weight: bold;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        
        QPushButton:hover {
            background: #FFD700;
            color: #333;
        }
        
        QPushButton:pressed {
            background: #FFC700;
        }
        
        #start_btn {
            background: white;
            color: #667eea;
        }
        
        #stop_btn {
            background: #ff6b6b;
            color: white;
        }
        
        #stop_btn:hover {
            background: #ff5252;
            color: white;
        }
        
        QSpinBox, QComboBox {
            background: rgba(255, 255, 255, 0.9);
            border: 2px solid rgba(255, 255, 255, 0.3);
            border-radius: 8px;
            padding: 8px;
            color: #333;
            font-weight: bold;
        }
        
        QSpinBox:focus, QComboBox:focus {
            border: 2px solid white;
        }
        """
    
    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setSpacing(20)
        main_layout.setContentsMargins(30, 30, 30, 30)
        
        # Başlık
        title = QLabel("🖱️ MOVE MOUSE")
        title.setObjectName("title_label")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(title)
        
        subtitle = QLabel("Fareyi otomatik hareket ettir")
        subtitle.setObjectName("subtitle_label")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(subtitle)
        
        # Durum Paneli
        status_frame = QFrame()
        status_frame.setObjectName("status_frame")
        status_layout = QVBoxLayout(status_frame)
        
        self.status_label = QLabel("Hazır ✅")
        self.status_label.setObjectName("stats_label")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        status_layout.addWidget(self.status_label)
        
        self.movement_label = QLabel("Hareket: 0")
        self.movement_label.setObjectName("info_label")
        self.movement_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_layout.addWidget(self.movement_label)
        
        self.time_label = QLabel("Zaman: 0s")
        self.time_label.setObjectName("info_label")
        self.time_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_layout.addWidget(self.time_label)
        
        main_layout.addWidget(status_frame)
        
        # Ayarlar Paneli
        settings_frame = QFrame()
        settings_frame.setObjectName("settings_frame")
        settings_layout = QVBoxLayout(settings_frame)
        
        # Aralık Ayarı
        interval_label = QLabel("⏱️ Hareket Aralığı (saniye)")
        interval_label.setObjectName("info_label")
        settings_layout.addWidget(interval_label)
        
        interval_layout = QHBoxLayout()
        self.interval_slider = QSlider(Qt.Orientation.Horizontal)
        self.interval_slider.setMinimum(1)
        self.interval_slider.setMaximum(60)
        self.interval_slider.setValue(10)
        self.interval_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        
        self.interval_spinbox = QSpinBox()
        self.interval_spinbox.setMinimum(1)
        self.interval_spinbox.setMaximum(60)
        self.interval_spinbox.setValue(10)
        self.interval_spinbox.setSuffix("s")
        self.interval_spinbox.setMaximumWidth(80)
        
        self.interval_slider.sliderMoved.connect(
            lambda: self.interval_spinbox.setValue(self.interval_slider.value())
        )
        self.interval_spinbox.valueChanged.connect(
            lambda: self.interval_slider.setValue(self.interval_spinbox.value())
        )
        
        interval_layout.addWidget(self.interval_slider)
        interval_layout.addWidget(self.interval_spinbox)
        settings_layout.addLayout(interval_layout)
        
        # Mesafe Ayarı
        distance_label = QLabel("📏 Hareket Mesafesi (piksel)")
        distance_label.setObjectName("info_label")
        settings_layout.addWidget(distance_label)
        
        distance_layout = QHBoxLayout()
        self.distance_slider = QSlider(Qt.Orientation.Horizontal)
        self.distance_slider.setMinimum(10)
        self.distance_slider.setMaximum(200)
        self.distance_slider.setValue(50)
        self.distance_slider.setTickPosition(QSlider.TickPosition.TicksBelow)
        
        self.distance_spinbox = QSpinBox()
        self.distance_spinbox.setMinimum(10)
        self.distance_spinbox.setMaximum(200)
        self.distance_spinbox.setValue(50)
        self.distance_spinbox.setSuffix("px")
        self.distance_spinbox.setMaximumWidth(80)
        
        self.distance_slider.sliderMoved.connect(
            lambda: self.distance_spinbox.setValue(self.distance_slider.value())
        )
        self.distance_spinbox.valueChanged.connect(
            lambda: self.distance_slider.setValue(self.distance_spinbox.value())
        )
        
        distance_layout.addWidget(self.distance_slider)
        distance_layout.addWidget(self.distance_spinbox)
        settings_layout.addLayout(distance_layout)
        
        # Hızlı Ayarlar
        preset_label = QLabel("⚡ Hızlı Ayarlar")
        preset_label.setObjectName("info_label")
        settings_layout.addWidget(preset_label)
        
        self.preset_combo = QComboBox()
        self.preset_combo.addItems([
            "Seç...",
            "Sakin Mod (60s, 5px)",
            "Normal Mod (30s, 20px)",
            "Hızlı Mod (15s, 50px)",
            "Çok Hızlı Mod (10s, 100px)"
        ])
        self.preset_combo.currentIndexChanged.connect(self.apply_preset)
        settings_layout.addWidget(self.preset_combo)
        
        main_layout.addWidget(settings_frame)
        
        # Butonlar
        button_layout = QHBoxLayout()
        
        self.start_btn = QPushButton("▶️ BAŞLA")
        self.start_btn.setObjectName("start_btn")
        self.start_btn.clicked.connect(self.start_mouse)
        button_layout.addWidget(self.start_btn)
        
        self.stop_btn = QPushButton("⏹️ DURDUR")
        self.stop_btn.setObjectName("stop_btn")
        self.stop_btn.clicked.connect(self.stop_mouse)
        self.stop_btn.setEnabled(False)
        button_layout.addWidget(self.stop_btn)
        
        main_layout.addLayout(button_layout)
        main_layout.addStretch()
    
    def apply_preset(self, index):
        presets = {
            1: (60, 5),
            2: (30, 20),
            3: (15, 50),
            4: (10, 100)
        }
        
        if index in presets:
            interval, distance = presets[index]
            self.interval_spinbox.setValue(interval)
            self.distance_spinbox.setValue(distance)
            self.preset_combo.setCurrentIndex(0)
    
    def start_mouse(self):
        interval = self.interval_spinbox.value()
        distance = self.distance_spinbox.value()
        
        self.mouse_mover = MouseMover(interval, distance, self.signals)
        self.mouse_mover.start()
        
        self.start_btn.setEnabled(False)
        self.stop_btn.setEnabled(True)
        self.interval_spinbox.setEnabled(False)
        self.distance_spinbox.setEnabled(False)
        self.interval_slider.setEnabled(False)
        self.distance_slider.setEnabled(False)
        self.preset_combo.setEnabled(False)
        
        self.status_label.setText("Çalışıyor 🚀")
        self.status_label.setStyleSheet("color: #00FF00; font-weight: bold;")
    
    def stop_mouse(self):
        if self.mouse_mover:
            self.mouse_mover.stop()
        
        self.start_btn.setEnabled(True)
        self.stop_btn.setEnabled(False)
        self.interval_spinbox.setEnabled(True)
        self.distance_spinbox.setEnabled(True)
        self.interval_slider.setEnabled(True)
        self.distance_slider.setEnabled(True)
        self.preset_combo.setEnabled(True)
        
        self.status_label.setText("Durduruldu ⏹️")
        self.status_label.setStyleSheet("color: #FFD700; font-weight: bold;")
    
    def update_status(self, message):
        pass
    
    def update_stats(self, movements, elapsed):
        self.movement_label.setText(f"Hareket: {movements}")
        self.time_label.setText(f"Zaman: {elapsed}s")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = MoveMouseApp()
    window.show()
    sys.exit(app.exec())
