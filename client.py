import sys
import socket
import threading
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QTextEdit, QLineEdit, QPushButton, QLabel, QHBoxLayout
from PyQt5.QtCore import Qt

class ChatClient(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt Chat Client")
        self.setGeometry(200, 200, 500, 600)

        self.client = None
        self.nickname = "Client"

        self.init_ui()
        self.connect_to_server()

    def init_ui(self):
        self.layout = QVBoxLayout()

        # Label
        self.label = QLabel("Chat Window")
        self.layout.addWidget(self.label)

        # Chat display
        self.chat_display = QTextEdit()
        self.chat_display.setReadOnly(True)
        self.layout.addWidget(self.chat_display)

        # Input layout
        input_layout = QHBoxLayout()
        self.input_box = QLineEdit()
        self.input_box.setPlaceholderText("Type your message...")
        self.input_box.returnPressed.connect(self.send_message)
        input_layout.addWidget(self.input_box)

        self.send_button = QPushButton("Send")
        self.send_button.clicked.connect(self.send_message)
        input_layout.addWidget(self.send_button)
        self.layout.addLayout(input_layout)

        # Nickname input
        nick_layout = QHBoxLayout()
        self.nickname_input = QLineEdit()
        self.nickname_input.setPlaceholderText("Enter nickname")
        self.nickname_input.setText("Client")
        nick_layout.addWidget(self.nickname_input)

        self.connect_btn = QPushButton("Connect")
        self.connect_btn.clicked.connect(self.connect_to_server)
        nick_layout.addWidget(self.connect_btn)
        self.layout.addLayout(nick_layout)

        self.setLayout(self.layout)

    def connect_to_server(self):
        if self.client:
            self.client.close()
        self.client = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.nickname = self.nickname_input.text().strip() or "Client"

        try:
            self.client.connect(('127.0.0.1', 55555))
            # Wait for NICK handshake
            server_msg = self.client.recv(1024).decode('utf-8')
            if server_msg == "NICK":
                self.client.send(self.nickname.encode('utf-8'))

            self.chat_display.append("✅ Connected to server.")

            threading.Thread(target=self.receive_messages, daemon=True).start()

        except Exception as e:
            self.chat_display.append(f"⚠ Connection error: {e}")

    def receive_messages(self):
        while True:
            try:
                message = self.client.recv(2048).decode('utf-8')
                if message:
                    self.chat_display.append(message)
                    # Auto-scroll
                    self.chat_display.verticalScrollBar().setValue(
                        self.chat_display.verticalScrollBar().maximum()
                    )
            except:
                self.chat_display.append("⚠ Disconnected from server.")
                break

    def send_message(self):
        message = self.input_box.text().strip()
        if message:
            full_message = f"{self.nickname}: {message}"
            try:
                self.client.send(full_message.encode('utf-8'))
                self.input_box.clear()
            except:
                self.chat_display.append("⚠ Failed to send message.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = ChatClient()
    window.show()
    sys.exit(app.exec_())
