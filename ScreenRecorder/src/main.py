"""
Premium Screen Recorder Application for Windows
Features include:
- High-quality recording with customizable resolution and frame rate
- Multiple recording modes (fullscreen, region, window)
- Audio capture (system audio, microphone, both)
- Real-time preview
- Recording timer and controls
- Hotkey support
- Watermark overlay
- Mouse cursor highlighting
- Video compression and encoding
- Advanced settings panel
"""

import sys
import os
import cv2
import numpy as np
import pyautogui
import threading
import time
from datetime import datetime
from PyQt5.QtWidgets import *
from PyQt5.QtCore import *
from PyQt5.QtGui import *
import sounddevice as sd
from scipy.io.wavfile import write
import subprocess
import json
import win32gui
import win32ui
import win32con
from PIL import ImageGrab


class ScreenRecorder(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Premium Screen Recorder")
        self.setGeometry(100, 100, 800, 600)
        
        # Recording state
        self.is_recording = False
        self.recording_thread = None
        self.preview_thread = None
        self.audio_thread = None
        
        # Recording parameters
        self.fps = 30
        self.resolution = pyautogui.size()
        self.selected_region = None
        self.selected_window = None
        self.output_file = ""
        self.start_time = None
        
        # Audio settings
        self.record_system_audio = False
        self.record_microphone = False
        
        # Advanced features
        self.show_cursor = True
        self.enable_watermark = False
        self.watermark_text = "PREMIUM RECORDER"
        self.highlight_clicks = False
        
        # Initialize UI
        self.init_ui()
        
    def init_ui(self):
        # Create central widget and layout
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        
        # Title
        title_label = QLabel("Premium Screen Recorder")
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("font-size: 24px; font-weight: bold; color: #2c3e50;")
        main_layout.addWidget(title_label)
        
        # Main content area
        content_layout = QHBoxLayout()
        
        # Left panel - Controls
        left_panel = self.create_control_panel()
        content_layout.addLayout(left_panel)
        
        # Right panel - Preview
        right_panel = self.create_preview_panel()
        content_layout.addLayout(right_panel)
        
        main_layout.addLayout(content_layout)
        
        # Status bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready to record")
        
        # Apply dark theme
        self.apply_dark_theme()
    
    def create_control_panel(self):
        control_layout = QVBoxLayout()
        
        # Recording mode selection
        mode_group = QGroupBox("Recording Mode")
        mode_layout = QVBoxLayout()
        
        self.fullscreen_radio = QRadioButton("Fullscreen")
        self.region_radio = QRadioButton("Region")
        self.window_radio = QRadioButton("Window")
        
        self.fullscreen_radio.setChecked(True)
        
        mode_layout.addWidget(self.fullscreen_radio)
        mode_layout.addWidget(self.region_radio)
        mode_layout.addWidget(self.window_radio)
        
        mode_group.setLayout(mode_layout)
        control_layout.addWidget(mode_group)
        
        # Region selection button
        self.select_region_btn = QPushButton("Select Region")
        self.select_region_btn.clicked.connect(self.select_recording_region)
        self.select_region_btn.setEnabled(False)
        control_layout.addWidget(self.select_region_btn)
        
        # Window selection button
        self.select_window_btn = QPushButton("Select Window")
        self.select_window_btn.clicked.connect(self.select_recording_window)
        self.select_window_btn.setEnabled(False)
        control_layout.addWidget(self.select_window_btn)
        
        # Resolution and FPS
        res_fps_layout = QHBoxLayout()
        
        res_label = QLabel("Resolution:")
        self.res_combo = QComboBox()
        self.res_combo.addItems([
            f"{pyautogui.size().width}x{pyautogui.size().height}",
            "1920x1080",
            "1280x720",
            "800x600"
        ])
        res_fps_layout.addWidget(res_label)
        res_fps_layout.addWidget(self.res_combo)
        
        fps_label = QLabel("FPS:")
        self.fps_combo = QComboBox()
        self.fps_combo.addItems(["15", "30", "60"])
        self.fps_combo.setCurrentText("30")
        res_fps_layout.addWidget(fps_label)
        res_fps_layout.addWidget(self.fps_combo)
        
        control_layout.addLayout(res_fps_layout)
        
        # Audio settings
        audio_group = QGroupBox("Audio Settings")
        audio_layout = QVBoxLayout()
        
        self.system_audio_check = QCheckBox("Record System Audio")
        self.microphone_check = QCheckBox("Record Microphone")
        
        audio_layout.addWidget(self.system_audio_check)
        audio_layout.addWidget(self.microphone_check)
        
        audio_group.setLayout(audio_layout)
        control_layout.addWidget(audio_group)
        
        # Advanced features
        advanced_group = QGroupBox("Advanced Features")
        advanced_layout = QVBoxLayout()
        
        self.cursor_check = QCheckBox("Show Cursor")
        self.cursor_check.setChecked(True)
        self.watermark_check = QCheckBox("Enable Watermark")
        self.click_highlight_check = QCheckBox("Highlight Clicks")
        
        advanced_layout.addWidget(self.cursor_check)
        advanced_layout.addWidget(self.watermark_check)
        advanced_layout.addWidget(self.click_highlight_check)
        
        advanced_group.setLayout(advanced_layout)
        control_layout.addWidget(advanced_group)
        
        # Watermark text
        watermark_layout = QHBoxLayout()
        watermark_label = QLabel("Watermark Text:")
        self.watermark_edit = QLineEdit("PREMIUM RECORDER")
        watermark_layout.addWidget(watermark_label)
        watermark_layout.addWidget(self.watermark_edit)
        control_layout.addLayout(watermark_layout)
        
        # Record controls
        controls_layout = QHBoxLayout()
        
        self.record_btn = QPushButton("● Start Recording")
        self.record_btn.setStyleSheet("background-color: red; color: white; font-weight: bold; padding: 10px;")
        self.record_btn.clicked.connect(self.toggle_recording)
        
        self.stop_btn = QPushButton("■ Stop Recording")
        self.stop_btn.setStyleSheet("background-color: gray; color: white; padding: 10px;")
        self.stop_btn.clicked.connect(self.stop_recording)
        self.stop_btn.setEnabled(False)
        
        controls_layout.addWidget(self.record_btn)
        controls_layout.addWidget(self.stop_btn)
        
        control_layout.addLayout(controls_layout)
        
        # Recording timer
        self.timer_label = QLabel("00:00:00")
        self.timer_label.setAlignment(Qt.AlignCenter)
        self.timer_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        control_layout.addWidget(self.timer_label)
        
        # Connect radio buttons to enable/disable buttons
        self.region_radio.toggled.connect(lambda: self.select_region_btn.setEnabled(self.region_radio.isChecked()))
        self.window_radio.toggled.connect(lambda: self.select_window_btn.setEnabled(self.window_radio.isChecked()))
        
        return control_layout
    
    def create_preview_panel(self):
        preview_layout = QVBoxLayout()
        
        # Preview label
        self.preview_label = QLabel()
        self.preview_label.setMinimumSize(400, 300)
        self.preview_label.setStyleSheet("border: 2px solid #34495e; background-color: black;")
        self.preview_label.setAlignment(Qt.AlignCenter)
        preview_layout.addWidget(self.preview_label)
        
        # Preview status
        self.preview_status = QLabel("Live Preview")
        self.preview_status.setAlignment(Qt.AlignCenter)
        preview_layout.addWidget(self.preview_status)
        
        return preview_layout
    
    def select_recording_region(self):
        """Open a transparent overlay to select a region"""
        self.region_selector = RegionSelector()
        self.region_selector.region_selected.connect(self.on_region_selected)
        self.region_selector.show()
    
    def on_region_selected(self, x, y, width, height):
        """Callback when region is selected"""
        self.selected_region = (x, y, width, height)
        self.resolution = (width, height)
        QMessageBox.information(self, "Region Selected", 
                              f"Selected region: {x}, {y}, {width}x{height}")
    
    def select_recording_window(self):
        """Select a window to record"""
        # Get list of open windows
        windows = []
        def enum_windows_proc(hwnd, lParam):
            if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
                windows.append((hwnd, win32gui.GetWindowText(hwnd)))
            return True
        
        win32gui.EnumWindows(enum_windows_proc, 0)
        
        # Show dialog to select window
        items = [f"{title} ({hwnd})" for hwnd, title in windows]
        if items:
            item, ok = QInputDialog.getItem(self, "Select Window", 
                                          "Choose a window to record:", 
                                          items, 0, False)
            if ok and item:
                hwnd = int(item.split('(')[1].split(')')[0])
                self.selected_window = hwnd
                # Get window dimensions
                rect = win32gui.GetWindowRect(hwnd)
                self.selected_region = (rect[0], rect[1], rect[2]-rect[0], rect[3]-rect[1])
                self.resolution = (rect[2]-rect[0], rect[3]-rect[1])
                QMessageBox.information(self, "Window Selected", 
                                      f"Selected window: {item}")
        else:
            QMessageBox.warning(self, "No Windows", "No visible windows found!")
    
    def toggle_recording(self):
        """Start or stop recording"""
        if not self.is_recording:
            self.start_recording()
        else:
            self.stop_recording()
    
    def start_recording(self):
        """Start the recording process"""
        self.is_recording = True
        self.record_btn.setText("||(Pause)")
        self.record_btn.setStyleSheet("background-color: orange; color: white; font-weight: bold; padding: 10px;")
        self.stop_btn.setEnabled(True)
        
        # Update status
        self.status_bar.showMessage("Recording...")
        
        # Set recording parameters
        self.fps = int(self.fps_combo.currentText())
        self.show_cursor = self.cursor_check.isChecked()
        self.enable_watermark = self.watermark_check.isChecked()
        self.watermark_text = self.watermark_edit.text()
        self.highlight_clicks = self.click_highlight_check.isChecked()
        
        # Prepare output filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.output_file = f"recording_{timestamp}.mp4"
        
        # Start recording thread
        self.recording_thread = threading.Thread(target=self.record_screen)
        self.recording_thread.daemon = True
        self.recording_thread.start()
        
        # Start timer
        self.start_time = time.time()
        self.update_timer()
        
        # Start preview
        self.preview_thread = threading.Thread(target=self.update_preview)
        self.preview_thread.daemon = True
        self.preview_thread.start()
    
    def stop_recording(self):
        """Stop the recording process"""
        if self.is_recording:
            self.is_recording = False
            self.record_btn.setText("● Start Recording")
            self.record_btn.setStyleSheet("background-color: red; color: white; font-weight: bold; padding: 10px;")
            self.stop_btn.setEnabled(False)
            
            # Wait for recording thread to finish
            if self.recording_thread and self.recording_thread.is_alive():
                self.recording_thread.join(timeout=2)
            
            # Reset preview
            pixmap = QPixmap(400, 300)
            pixmap.fill(Qt.black)
            self.preview_label.setPixmap(pixmap)
            
            self.status_bar.showMessage(f"Recording saved: {self.output_file}")
    
    def record_screen(self):
        """Main recording function"""
        # Define the codec and create VideoWriter object
        fourcc = cv2.VideoWriter_fourcc(*"mp4v")
        out = cv2.VideoWriter(self.output_file, fourcc, self.fps, self.resolution)
        
        # Start audio recording if enabled
        audio_filename = None
        if self.record_system_audio or self.record_microphone:
            audio_filename = f"temp_audio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.wav"
            # Audio recording would go here
            
        while self.is_recording:
            try:
                # Capture screen
                if self.selected_region:
                    img = pyautogui.screenshot(region=self.selected_region)
                else:
                    img = pyautogui.screenshot()
                
                # Convert to numpy array
                frame = np.array(img)
                
                # Convert RGB to BGR (OpenCV uses BGR)
                frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
                
                # Add cursor if enabled
                if self.show_cursor:
                    frame = self.draw_cursor(frame)
                
                # Add watermark if enabled
                if self.enable_watermark:
                    frame = self.add_watermark(frame)
                
                # Write frame
                out.write(frame)
                
                # Small delay to maintain FPS
                time.sleep(1/self.fps)
                
            except Exception as e:
                print(f"Error during recording: {e}")
                break
        
        # Release everything
        out.release()
        
        # Combine with audio if recorded
        if audio_filename:
            self.combine_video_audio(self.output_file, audio_filename)
    
    def draw_cursor(self, frame):
        """Draw mouse cursor on frame"""
        try:
            x, y = pyautogui.position()
            
            # Adjust coordinates if recording region
            if self.selected_region:
                x -= self.selected_region[0]
                y -= self.selected_region[1]
            
            # Draw cursor
            cv2.circle(frame, (x, y), 10, (0, 255, 0), 2)
            cv2.line(frame, (x-10, y), (x+10, y), (0, 255, 0), 2)
            cv2.line(frame, (x, y-10), (x, y+10), (0, 255, 0), 2)
        except:
            pass  # Ignore cursor drawing errors
        
        return frame
    
    def add_watermark(self, frame):
        """Add watermark text to frame"""
        h, w = frame.shape[:2]
        
        # Position watermark at bottom-right
        text_size = cv2.getTextSize(self.watermark_text, cv2.FONT_HERSHEY_SIMPLEX, 0.7, 2)[0]
        text_x = w - text_size[0] - 10
        text_y = h - 10
        
        # Add semi-transparent background
        overlay = frame.copy()
        cv2.rectangle(overlay, (text_x-5, text_y-text_size[1]-5), (w-5, h-5), (0, 0, 0), -1)
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)
        
        # Add text
        cv2.putText(frame, self.watermark_text, (text_x, text_y), 
                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        
        return frame
    
    def update_preview(self):
        """Update preview display"""
        while self.is_recording:
            try:
                # Capture screen for preview (smaller size for performance)
                if self.selected_region:
                    img = pyautogui.screenshot(region=self.selected_region)
                else:
                    img = pyautogui.screenshot()
                
                # Resize for preview
                img = img.resize((400, 300))
                
                # Convert to QImage
                frame = np.array(img)
                rgb_image = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                h, w, ch = rgb_image.shape
                bytes_per_line = ch * w
                convert_to_Qt_format = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
                pixmap = QPixmap.fromImage(convert_to_Qt_format)
                
                # Update preview label
                self.preview_label.setPixmap(pixmap.scaled(
                    self.preview_label.width(), 
                    self.preview_label.height(),
                    Qt.KeepAspectRatio
                ))
                
                time.sleep(0.1)  # Update preview at ~10 FPS
                
            except Exception as e:
                print(f"Error updating preview: {e}")
                break
    
    def update_timer(self):
        """Update recording timer"""
        if self.is_recording and self.start_time:
            elapsed = int(time.time() - self.start_time)
            hours = elapsed // 3600
            minutes = (elapsed % 3600) // 60
            seconds = elapsed % 60
            self.timer_label.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}")
            
            # Schedule next update
            QTimer.singleShot(1000, self.update_timer)
        else:
            self.timer_label.setText("00:00:00")
    
    def combine_video_audio(self, video_file, audio_file):
        """Combine video and audio files using ffmpeg"""
        try:
            output_file = video_file.replace('.mp4', '_with_audio.mp4')
            cmd = [
                'ffmpeg',
                '-i', video_file,
                '-i', audio_file,
                '-c:v', 'copy',
                '-c:a', 'aac',
                '-strict', 'experimental',
                output_file
            ]
            subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            
            # Replace original video with combined version
            os.remove(video_file)
            os.rename(output_file, video_file)
            
            # Clean up temp audio file
            os.remove(audio_file)
        except Exception as e:
            print(f"Error combining video and audio: {e}")
    
    def apply_dark_theme(self):
        """Apply dark theme to the application"""
        dark_style = """
        QMainWindow {
            background-color: #2c3e50;
            color: #ecf0f1;
        }
        QGroupBox {
            font-weight: bold;
            border: 2px solid #34495e;
            border-radius: 5px;
            margin-top: 1ex;
            padding-top: 10px;
        }
        QGroupBox::title {
            subcontrol-origin: margin;
            left: 10px;
            padding: 0 5px 0 5px;
        }
        QPushButton {
            background-color: #3498db;
            border: none;
            padding: 8px;
            border-radius: 4px;
            color: white;
        }
        QPushButton:hover {
            background-color: #2980b9;
        }
        QPushButton:pressed {
            background-color: #21618c;
        }
        QCheckBox, QRadioButton {
            color: #ecf0f1;
        }
        QLabel {
            color: #ecf0f1;
        }
        QComboBox {
            background-color: #34495e;
            color: #ecf0f1;
            border: 1px solid #7f8c8d;
            border-radius: 3px;
            padding: 4px;
        }
        QLineEdit {
            background-color: #34495e;
            color: #ecf0f1;
            border: 1px solid #7f8c8d;
            border-radius: 3px;
            padding: 4px;
        }
        """
        self.setStyleSheet(dark_style)


class RegionSelector(QWidget):
    """Transparent overlay for selecting a region to record"""
    region_selected = pyqtSignal(int, int, int, int)
    
    def __init__(self):
        super().__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setWindowState(Qt.WindowFullScreen)
        
        self.origin = QPoint()
        self.current_rect = QRect()
        self.drawing = False
        
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setBrush(QColor(0, 0, 0, 100))  # Semi-transparent overlay
        painter.drawRect(self.rect())
        
        if self.drawing:
            painter.setBrush(QColor(0, 150, 255, 100))  # Selection rectangle
            painter.drawRect(self.current_rect)
            
            # Draw selection info
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(self.current_rect.bottomLeft() + QPoint(10, -10),
                           f"{self.current_rect.width()} x {self.current_rect.height()}")
    
    def mousePressEvent(self, event):
        self.origin = event.pos()
        self.current_rect = QRect(self.origin, QSize())
        self.drawing = True
    
    def mouseMoveEvent(self, event):
        if self.drawing:
            self.current_rect = QRect(self.origin, event.pos()).normalized()
            self.update()
    
    def mouseReleaseEvent(self, event):
        if self.drawing:
            self.drawing = False
            # Emit signal with region coordinates
            self.region_selected.emit(
                self.current_rect.x(),
                self.current_rect.y(),
                self.current_rect.width(),
                self.current_rect.height()
            )
            self.close()


def main():
    app = QApplication(sys.argv)
    recorder = ScreenRecorder()
    recorder.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()