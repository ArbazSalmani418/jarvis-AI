from PyQt5.QtWidgets import (QApplication, QMainWindow, QTextEdit, QStackedWidget, QWidget, QLineEdit, QGridLayout, QVBoxLayout, QHBoxLayout, QPushButton, QFrame, QLabel, QSizePolicy)
from PyQt5.QtGui import QIcon, QPainter, QMovie, QColor, QTextCharFormat, QFont, QPixmap, QTextBlockFormat
from PyQt5.QtCore import Qt, QSize, QTimer
from dotenv import dotenv_values
import sys
import os
import json
import requests

# Load environment variables
env_vars = dotenv_values(".env")
Assistantname = env_vars.get("Assistantname") or "Jarvis"
old_chat_message = ""
# Directory paths
current_dir = os.getcwd()
TempDirPath = rf"{current_dir}\Frontend\Files"
GraphicsDirPath = rf"{current_dir}\Frontend\Graphics"

# Ensure temp files exist for smooth first run
os.makedirs(TempDirPath, exist_ok=True)
for _fname, _default in [("Responses.data", ""), ("Status.data", ""), ("AuthToken.data", "")]:
    _fpath = rf"{TempDirPath}\{_fname}"
    if not os.path.exists(_fpath):
        with open(_fpath, 'w', encoding='utf-8') as _f:
            _f.write(_default)

AuthTokenPath = rf"{TempDirPath}\AuthToken.data"

def read_auth_token():
    try:
        with open(AuthTokenPath, 'r', encoding='utf-8') as f:
            token = f.read().strip()
            return token
    except FileNotFoundError:
        return ""

def write_auth_token(token):
    with open(AuthTokenPath, 'w', encoding='utf-8') as f:
        f.write(token or "")

def clear_auth_token():
    write_auth_token("")

def is_logged_in():
    return bool(read_auth_token())

def verify_auth_token():
    token = read_auth_token()
    if not token:
        return False
    try:
        resp = requests.get(
            "http://127.0.0.1:5001/me",
            headers={"Authorization": f"Bearer {token}"},
            timeout=5,
        )
        if resp.ok:
            return True
    except Exception:
        pass
    clear_auth_token()
    return False

def AnswerModifier(Answer):
    lines = Answer.split('\n')
    non_empty_lines = [line.strip() for line in lines if line.strip()]
    modified_answer = '\n'.join(non_empty_lines)
    return modified_answer


def QueryModifier(Query):
    new_query = Query.lower().strip()
    query_words  = new_query.split()
    question_words = ['how','what','who','where','when','why','which','whom','can you',"what's", "where's","how's"]

    if any(word + " " in new_query for word in question_words):
        if query_words[-1][-1] in ['.','?','!']:
            new_query = new_query[:-1] + "?"
        else:
            new_query += "?"
    else:
        if query_words[-1][-1] in ['.','?','!']:
            new_query = new_query[:-1] + '.'
        else:
            new_query += '.'

    return new_query.capitalize()


def SetMicrophoneStatus(Command):
    with open(TempDirectoryPath('Mic.data'), 'w', encoding='utf-8') as file:
        file.write(Command)
    

def GetMicrophoneStatus():
    
    with open(TempDirectoryPath('Mic.data'), 'r', encoding='utf-8') as file:
        Status = file.read().strip()
    return Status


def SetAsssistantStatus(Status):
    with open(rf'{TempDirPath}\Status.data','w',encoding='utf-8') as file:
        file.write(Status)


def GetAssistantStatus():
    with open(rf'{TempDirPath}\Status.data', 'r', encoding='utf-8') as file:
        Status = file.read()
    return Status
    

    
# Define placeholders for the missing functions
def MicButtonInitiated():
    SetMicrophoneStatus("False")

def MicButtonClosed():
    SetMicrophoneStatus("True")

def GraphicsDirectoryPath(Filename):
    path = rf'{GraphicsDirPath}\{Filename}'
    return path


def TempDirectoryPath(Filename):
    path = rf'{TempDirPath}\{Filename}'
    return path

def ShowTextToScreen(Text):
    with open (rf'{TempDirPath}\Responses.data','w', encoding='utf-8') as file:
        file.write(Text)

    
class ChatSection(QWidget):
    def __init__(self):
        super(ChatSection, self).__init__()
        layout = QVBoxLayout(self)
        layout.setContentsMargins(-10, 40, 40, 100)
        layout.setSpacing(-100)

        self.chat_text_edit = QTextEdit()
        self.chat_text_edit.setReadOnly(True)
        self.chat_text_edit.setTextInteractionFlags(Qt.NoTextInteraction)
        self.chat_text_edit.setFrameStyle(QFrame.NoFrame)
        self.chat_text_edit.setAcceptRichText(True)  # Enable HTML content for images
        layout.addWidget(self.chat_text_edit)

        self.setStyleSheet("background-color: black;")
        layout.setSizeConstraint(QVBoxLayout.SetDefaultConstraint)
        layout.setStretch(1, 1)
        self.setSizePolicy(QSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding))

        text_color = QColor(Qt.blue)
        text_color_text = QTextCharFormat()
        text_color_text.setForeground(text_color)
        self.chat_text_edit.setCurrentCharFormat(text_color_text)

        self.gif_label = QLabel()
        self.gif_label.setStyleSheet("border: none;")
        movie = QMovie(rf"{GraphicsDirPath}\Jarvis.gif")
        max_gif_size_W = 480
        max_gif_size_H = 270
        movie.setScaledSize(QSize(max_gif_size_W, max_gif_size_H))
        self.gif_label.setAlignment(Qt.AlignRight | Qt.AlignBottom)
        self.gif_label.setMovie(movie)
        movie.start()
        layout.addWidget(self.gif_label)

        self.label = QLabel("")
        self.label.setStyleSheet("color: white; font-size: 16px; margin-right: 195px; border: none; margin-top: -30px;")
        self.label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.label)

        font = QFont()
        font.setPointSize(13)
        self.chat_text_edit.setFont(font)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.loadMessages)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(200)

        self.chat_text_edit.viewport().installEventFilter(self)
        self.setStyleSheet("""
            QScrollBar:vertical {
                border: none;
                background: black;
                width: 10px;
                margin: 0px 0px 0px 0px;
            }

            QScrollBar::handle:vertical {
                background: white;
                min-height: 20px;
            }

            QScrollBar::add-line:vertical {
                background: black;
                subcontrol-position: bottom;
                subcontrol-origin: margin;
                height: 10px;
            }

            QScrollBar::sub-line:vertical {
                background: black;
                subcontrol-position: top;
                subcontrol-origin: margin;
                height: 10px;
            }

            QScrollBar::up-arrow:vertical, QScrollBar::down-arrow:vertical {
                border: none;
                background: none;
                color: none;
            }

            QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {
                background: none;
            }

        """)

    def loadMessages(self):
        global old_chat_message
        try:
            with open(rf'{TempDirPath}\Responses.data', 'r', encoding='utf-8') as file:
                messages = file.read()
            if messages and messages != old_chat_message:
                self.addMessage(message=messages, color='White')
                old_chat_message = messages
        except FileNotFoundError:
            pass
        
        # Check for generated images
        self.loadGeneratedImages()

    def SpeechRecogText(self):
        try:
            with open(rf'{TempDirPath}\Status.data', 'r', encoding='utf-8') as file:
                messages = file.read()
            self.label.setText(messages)
        except FileNotFoundError:
            pass

    def load_icon(self, path, width=60, height=60):
        pixmap = QPixmap(path)
        new_pixmap = pixmap.scaled(width, height)
        self.icon_label.setPixmap(new_pixmap)

    def toggle_icon(self, event=None):
        # ChatSection does not own a mic icon; keep mic status only
        if getattr(self, 'toggled', True):
            MicButtonInitiated()
        else:
            MicButtonClosed()
        self.toggled = not getattr(self, 'toggled', True)

    def addMessage(self, message, color):
        cursor = self.chat_text_edit.textCursor()
        format = QTextCharFormat()
        formatm = QTextBlockFormat()
        formatm.setTopMargin(10)
        formatm.setLeftMargin(10)
        format.setForeground(QColor(color))
        cursor.setCharFormat(format)
        cursor.setBlockFormat(formatm)
        cursor.insertText(message + "\n")
        self.chat_text_edit.setTextCursor(cursor)

    def loadGeneratedImages(self):
        """Load and display generated images in the chat"""
        try:
            with open(rf'{TempDirPath}\GeneratedImages.data', 'r', encoding='utf-8') as file:
                image_data = json.load(file)
            
            if image_data.get('image_paths'):
                # Add a message indicating images were generated
                self.addMessage(f"Generated {image_data['count']} images for: {image_data['prompt']}", 'Green')
                
                # Display each image
                for i, image_path in enumerate(image_data['image_paths']):
                    if os.path.exists(image_path):
                        self.displayImage(image_path, i + 1)
                
                # Clear the image data file after displaying
                with open(rf'{TempDirPath}\GeneratedImages.data', 'w', encoding='utf-8') as file:
                    file.write('')
                    
        except (FileNotFoundError, json.JSONDecodeError, KeyError):
            pass

    def displayImage(self, image_path, image_number):
        """Display an image in the chat text edit"""
        try:
            # Get the cursor and move to end
            cursor = self.chat_text_edit.textCursor()
            cursor.movePosition(cursor.End)
            
            # Add image label text
            cursor.insertText(f"\n[Generated Image {image_number}]\n")
            
            # Load and scale the image
            pixmap = QPixmap(image_path)
            max_width = 300
            if pixmap.width() > max_width:
                scaled_pixmap = pixmap.scaledToWidth(max_width, Qt.SmoothTransformation)
            else:
                scaled_pixmap = pixmap
            
            # Convert to HTML and insert
            html_content = f'<br><img src="file:///{image_path}" width="{scaled_pixmap.width()}" height="{scaled_pixmap.height()}" style="border: 2px solid #666; margin: 5px; border-radius: 5px;"><br>'
            cursor.insertHtml(html_content)
            
            # Move cursor to end and update
            cursor.movePosition(cursor.End)
            self.chat_text_edit.setTextCursor(cursor)
            
        except Exception as e:
            print(f"Error displaying image {image_path}: {e}")
            # Fallback: just show the image path
            self.addMessage(f"Generated image: {image_path}", 'Blue')



class InitialScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)

        gif_label = QLabel()
        movie = QMovie(GraphicsDirPath + r'\Jarvis.gif')
        gif_label.setMovie(movie)
        max_gif_size_H = int(screen_width / 16 * 9)
        movie.setScaledSize(QSize(screen_width, max_gif_size_H))
        gif_label.setAlignment(Qt.AlignCenter)
        movie.start()

        gif_label.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.icon_label = QLabel()
        pixmap = QPixmap(GraphicsDirPath + r'\Mic_on.png')
        new_pixmap = pixmap.scaled(60, 60)
        self.icon_label.setPixmap(new_pixmap)
        self.icon_label.setFixedSize(150, 150)
        self.icon_label.setAlignment(Qt.AlignCenter)
        self.toggled = True
        self.toggle_icon()
        self.icon_label.mousePressEvent = self.toggle_icon

        self.label = QLabel("")
        self.label.setStyleSheet("color: white; font-size: 16px; margin-bottom: 0;")
        content_layout.addWidget(gif_label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.label, alignment=Qt.AlignCenter)
        content_layout.addWidget(self.icon_label, alignment=Qt.AlignCenter)
        content_layout.setContentsMargins(0, 0, 0, 150)
        self.setLayout(content_layout)

        self.setLayout(content_layout)
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)
        self.setStyleSheet("background-color: black;")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.SpeechRecogText)
        self.timer.start(200)

    def SpeechRecogText(self):
        try:
            with open(TempDirPath + r'\Status.data', 'r', encoding='utf-8') as file:
                messages = file.read()
                self.label.setText(messages)
        except FileNotFoundError:
            pass

    def load_icon(self, path, width=60, height=60):
        pixmap = QPixmap(path)
        new_pixmap = pixmap.scaled(width, height)
        self.icon_label.setPixmap(new_pixmap)

    def toggle_icon(self, event=None):
        if self.toggled:
            self.load_icon(GraphicsDirPath + r'\Mic_on.png', 60, 60)
            MicButtonInitiated()
        else:
            self.load_icon(GraphicsDirPath + r'\Mic_off.png', 60, 60)
            MicButtonClosed()
        self.toggled = not self.toggled


class MessageScreen(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        layout = QVBoxLayout()
        label = QLabel("")
        layout.addWidget(label)
        chat_section = ChatSection()  # Ensure ChatSection is defined elsewhere
        layout.addWidget(chat_section)
        self.setLayout(layout)
        self.setStyleSheet("background-color: black;")
        self.setFixedHeight(screen_height)
        self.setFixedWidth(screen_width)


class LoginScreen(QWidget):
    def __init__(self, parent=None, on_login_success=None):
        super().__init__(parent)
        self.on_login_success = on_login_success
        outer_layout = QVBoxLayout()
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        container = QWidget()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        card = QFrame()
        card.setObjectName("loginCard")
        card.setStyleSheet(
            """
            QFrame#loginCard {
                background-color: #121212;
                border: 1px solid #333;
                border-radius: 8px;
            }
            QLineEdit {
                background: #1c1c1c;
                color: #e6e6e6;
                border: 1px solid #444;
                border-radius: 4px;
                padding: 6px 8px;
                height: 28px;
            }
            QPushButton {
                background: #e6e6e6;
                color: #111;
                border: 1px solid #aaa;
                border-radius: 4px;
                padding: 4px 10px;
                height: 28px;
            }
            QPushButton:hover {
                background: #ffffff;
            }
            QLabel#titleLabel {
                color: #ffffff;
                font-size: 18px;
                font-weight: 600;
            }
            QLabel#statusLabel {
                font-size: 12px;
            }
            """
        )

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(20, 20, 20, 20)
        card_layout.setSpacing(12)

        self.title = QLabel("Sign in")
        self.title.setObjectName("titleLabel")
        self.title.setAlignment(Qt.AlignHCenter)

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email")
        self.email_input.setFixedWidth(280)

        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Password")
        self.password_input.setEchoMode(QLineEdit.Password)
        self.password_input.setFixedWidth(280)

        buttons_row = QHBoxLayout()
        buttons_row.setSpacing(8)
        buttons_row.setContentsMargins(0, 0, 0, 0)
        self.login_button = QPushButton("Login")
        self.login_button.setFixedWidth(90)
        self.login_button.clicked.connect(self.login)
        self.register_button = QPushButton("Register")
        self.register_button.setFixedWidth(90)
        self.register_button.clicked.connect(self.register)
        buttons_row.addStretch(1)
        buttons_row.addWidget(self.login_button)
        buttons_row.addWidget(self.register_button)
        buttons_row.addStretch(1)

        self.status_label = QLabel("")
        self.status_label.setObjectName("statusLabel")
        self.status_label.setAlignment(Qt.AlignHCenter)
        self.status_label.setStyleSheet("color: #FF8080;")

        card_layout.addWidget(self.title)
        card_layout.addSpacing(4)
        card_layout.addWidget(self.email_input, alignment=Qt.AlignHCenter)
        card_layout.addWidget(self.password_input, alignment=Qt.AlignHCenter)
        card_layout.addLayout(buttons_row)
        card_layout.addWidget(self.status_label)

        # Center the card in the window
        wrapper = QHBoxLayout()
        wrapper.addStretch(1)
        wrapper.addWidget(card)
        wrapper.addStretch(1)

        container_layout.addStretch(1)
        container_layout.addLayout(wrapper)
        container_layout.addStretch(1)

        outer_layout.addWidget(container)
        self.setLayout(outer_layout)
        self.setStyleSheet("background-color: black;")

    def set_status(self, text, ok=False):
        color = "#80FF80" if ok else "#FF8080"
        self.status_label.setStyleSheet(f"color: {color}; font-size: 14px;")
        self.status_label.setText(text)

    def login(self):
        email = (self.email_input.text() or "").strip()
        password = self.password_input.text() or ""
        if not email or not password:
            self.set_status("Email and password required")
            return
        # Client-side email validation (simple regex)
        import re
        if not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
            self.set_status("Enter a valid email")
            return
        try:
            resp = requests.post("http://127.0.0.1:5001/login", json={"email": email, "password": password}, timeout=10)
            if resp.ok:
                token = resp.json().get("token", "")
                if token:
                    write_auth_token(token)
                    self.set_status("Login successful", ok=True)
                    if self.on_login_success:
                        self.on_login_success()
                else:
                    self.set_status("No token received")
            else:
                try:
                    err = resp.json().get("error")
                except Exception:
                    err = resp.text
                self.set_status(f"Login failed: {err}")
        except Exception as e:
            self.set_status(f"Error: {e}")

    def register(self):
        email = (self.email_input.text() or "").strip()
        password = self.password_input.text() or ""
        if not email or not password:
            self.set_status("Email and password required")
            return
        import re
        if not re.match(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$", email):
            self.set_status("Enter a valid email")
            return
        try:
            resp = requests.post("http://127.0.0.1:5001/register", json={"email": email, "password": password}, timeout=10)
            if resp.ok:
                self.set_status("Registered. Now login.", ok=True)
            else:
                try:
                    err = resp.json().get("error")
                except Exception:
                    err = resp.text
                self.set_status(f"Register failed: {err}")
        except Exception as e:
            self.set_status(f"Error: {e}")

class CustomTopBar(QWidget):
    def __init__(self, parent, stacked_widget):
        super().__init__(parent)
        self.stacked_widget = stacked_widget
        self.current_screen = None
        self.initUI()

    def initUI(self):
        self.setFixedHeight(50)
        layout = QHBoxLayout(self)
        layout.setAlignment(Qt.AlignRight)

        home_button = QPushButton()
        home_icon = QIcon(GraphicsDirPath + r'\Home.png')
        home_button.setIcon(home_icon)
        home_button.setText("   Home")
        home_button.setStyleSheet("height:40px; line-height:40px; background-color:white; color: black")
        home_button.clicked.connect(self.showInitialScreen)

        message_button = QPushButton()
        message_icon = QIcon(GraphicsDirPath + r'\Chats.png')
        message_button.setIcon(message_icon)
        message_button.setText("   Message")
        message_button.setStyleSheet("height:40px; line-height:40px; background-color:white; color: black")
        message_button.clicked.connect(self.showMessageScreen)

        logout_button = QPushButton("Logout")
        logout_button.setStyleSheet("height:40px; line-height:40px; background-color:white; color: black")
        logout_button.clicked.connect(self.logout)

        minimize_button = QPushButton()
        minimize_icon = QIcon(GraphicsDirPath + r'\Minimize.png')
        minimize_button.setIcon(minimize_icon)
        minimize_button.setFlat(True)
        minimize_button.setStyleSheet("background-color:white")
        minimize_button.clicked.connect(self.minimizeWindow)

        self.maximize_button = QPushButton()
        self.maximize_icon = QIcon(GraphicsDirPath + r'\Maximize.png')
        self.restore_icon = QIcon(GraphicsDirPath + r'\Maximize.png')
        self.maximize_button.setIcon(self.maximize_icon)
        self.maximize_button.setFlat(True)
        self.maximize_button.setStyleSheet("background-color:white")
        self.maximize_button.clicked.connect(self.maximizeWindow)

        close_button = QPushButton()
        close_icon = QIcon(GraphicsDirPath + r'\Close.png')
        close_button.setIcon(close_icon)
        close_button.setStyleSheet("background-color:white")
        close_button.clicked.connect(self.closeWindow)

        layout.addWidget(home_button)
        layout.addWidget(message_button)
        layout.addWidget(logout_button)
        layout.addWidget(minimize_button)
        layout.addWidget(self.maximize_button)
        layout.addWidget(close_button)

        self.draggable = True
        self.offset = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.fillRect(self.rect(), Qt.white)
        super().paintEvent(event)



    def minimizeWindow(self):
        self.parent().showMinimized()

    def maximizeWindow(self):
        if self.parent().isMaximized():
            self.parent().showNormal()
            self.maximize_button.setIcon(self.maximize_icon)
        else:
            self.parent().showMaximized()
            self.maximize_button.setIcon(self.restore_icon)

    def closeWindow(self):
        self.parent().close()

    def showMessageScreen(self):
        if is_logged_in():
            self.stacked_widget.setCurrentIndex(2)
        else:
            self.stacked_widget.setCurrentIndex(0)

    def showInitialScreen(self):
        if is_logged_in():
            self.stacked_widget.setCurrentIndex(1)
        else:
            self.stacked_widget.setCurrentIndex(0)

    def logout(self):
        clear_auth_token()
        self.stacked_widget.setCurrentIndex(0)


class MainWindow(QMainWindow):
    def __init__(self):
        super(MainWindow, self).__init__()
        self.setWindowFlags(Qt.FramelessWindowHint | Qt.Window)
        self.initUI()

    def initUI(self):
        desktop = QApplication.desktop()
        screen_width = desktop.screenGeometry().width()
        screen_height = desktop.screenGeometry().height()
        self.stacked_widget = QStackedWidget(self)
        self.login_screen = LoginScreen(on_login_success=self.show_main)
        initial_screen = InitialScreen()
        message_screen = MessageScreen()
        self.stacked_widget.addWidget(self.login_screen)   # index 0
        self.stacked_widget.addWidget(initial_screen)      # index 1
        self.stacked_widget.addWidget(message_screen)      # index 2
        self.setGeometry(0, 0, screen_width, screen_height)
        self.setStyleSheet("background-color: black;")
        top_bar = CustomTopBar(self, self.stacked_widget)
        self.setMenuWidget(top_bar)
        self.setCentralWidget(self.stacked_widget)
        # Verify token against server before auto-login
        if verify_auth_token():
            self.stacked_widget.setCurrentIndex(1)
        else:
            self.stacked_widget.setCurrentIndex(0)

    def show_main(self):
        self.stacked_widget.setCurrentIndex(1)

def GraphicalUserInterface():
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec_())
# Run the application
if __name__ == "__main__":
    import sys
    app = QApplication(sys.argv)
    main_window = MainWindow()
    main_window.show()
    sys.exit(app.exec_())