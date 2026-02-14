"""Primary PyQt6 window for the RSA Quantum Summit stage demo."""

from __future__ import annotations

from datetime import datetime

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QComboBox,
    QFormLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.rsa_engine import RSAEngine
from ui.attack_panel import AttackPanel
from ui.charts import SummitCharts


class MainWindow(QMainWindow):
    """Top-level application window orchestrating all demo panels."""

    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("RSA Quantum Vulnerability Demo - AI Summit 2026")
        self.resize(1650, 980)

        self.rsa_engine = RSAEngine()
        self._build_ui()
        self._wire_events()
        self._apply_dark_theme()
        self._refresh_charts()

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)

        root = QVBoxLayout(central)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(10)

        top_row = QHBoxLayout()
        top_row.setSpacing(10)

        self.left_panel = self._build_left_panel()
        self.charts_panel = SummitCharts()
        self.attack_panel = AttackPanel()

        top_row.addWidget(self.left_panel, stretch=3)
        top_row.addWidget(self.charts_panel, stretch=4)
        top_row.addWidget(self.attack_panel, stretch=3)
        root.addLayout(top_row, stretch=8)

        log_group = QGroupBox("Structured Output Log")
        log_layout = QVBoxLayout(log_group)
        self.log_output = QPlainTextEdit()
        self.log_output.setReadOnly(True)
        self.log_output.setMinimumHeight(190)
        self.log_output.setPlaceholderText("Timestamped events and simulation results...")
        log_layout.addWidget(self.log_output)

        self.closing_message = QLabel(
            "RSA is secure against classical computers when properly implemented.\n"
            "However, its mathematical foundation is not quantum-resistant.\n"
            "Post-quantum cryptography is required for long-term security."
        )
        self.closing_message.setWordWrap(True)
        self.closing_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        log_layout.addWidget(self.closing_message)

        root.addWidget(log_group, stretch=2)

        self._append_log_block(
            "--------------------------------\n"
            "SESSION: RSA Quantum Summit Demo\n"
            "Status: READY\n"
            "--------------------------------"
        )

    def _build_left_panel(self) -> QWidget:
        panel = QWidget()
        layout = QVBoxLayout(panel)
        layout.setContentsMargins(8, 8, 8, 8)
        layout.setSpacing(10)

        rsa_group = QGroupBox("RSA Today")
        rsa_layout = QVBoxLayout(rsa_group)

        key_row = QHBoxLayout()
        self.key_size_selector = QComboBox()
        self.key_size_selector.addItems(["512", "1024", "2048", "4096"])
        self.generate_key_button = QPushButton("Generate RSA Key")
        key_row.addWidget(QLabel("Key Size"))
        key_row.addWidget(self.key_size_selector)
        key_row.addWidget(self.generate_key_button)
        rsa_layout.addLayout(key_row)

        self.security_dependency_label = QLabel(
            "Security depends on difficulty of factoring n = p x q."
        )
        self.security_dependency_label.setWordWrap(True)
        rsa_layout.addWidget(self.security_dependency_label)

        metadata_form = QFormLayout()
        self.modulus_bits_value = QLabel("-")
        self.modulus_preview_value = QLabel("-")
        self.public_exponent_value = QLabel("-")
        self.classical_security_value = QLabel("-")
        self.industry_note_value = QLabel("-")
        self.industry_note_value.setWordWrap(True)

        metadata_form.addRow("Modulus Size", self.modulus_bits_value)
        metadata_form.addRow("Modulus Preview", self.modulus_preview_value)
        metadata_form.addRow("Public Exponent", self.public_exponent_value)
        metadata_form.addRow("Classical Security", self.classical_security_value)
        metadata_form.addRow("Industry Note", self.industry_note_value)
        rsa_layout.addLayout(metadata_form)

        crypto_group = QGroupBox("Encrypt / Decrypt Demonstration")
        crypto_layout = QVBoxLayout(crypto_group)

        crypto_layout.addWidget(QLabel("Plaintext"))
        self.plaintext_input = QPlainTextEdit()
        self.plaintext_input.setPlaceholderText("Enter a message for OAEP-encrypted RSA demo...")
        self.plaintext_input.setMaximumHeight(90)
        crypto_layout.addWidget(self.plaintext_input)

        self.encrypt_button = QPushButton("Encrypt")
        crypto_layout.addWidget(self.encrypt_button)

        crypto_layout.addWidget(QLabel("Ciphertext (Base64)"))
        self.ciphertext_output = QPlainTextEdit()
        self.ciphertext_output.setPlaceholderText("Ciphertext appears here...")
        self.ciphertext_output.setMaximumHeight(95)
        crypto_layout.addWidget(self.ciphertext_output)

        self.decrypt_button = QPushButton("Decrypt")
        crypto_layout.addWidget(self.decrypt_button)

        crypto_layout.addWidget(QLabel("Recovered Plaintext"))
        self.decrypted_output = QPlainTextEdit()
        self.decrypted_output.setReadOnly(True)
        self.decrypted_output.setMaximumHeight(90)
        crypto_layout.addWidget(self.decrypted_output)

        layout.addWidget(rsa_group, stretch=5)
        layout.addWidget(crypto_group, stretch=5)
        return panel

    def _wire_events(self) -> None:
        self.generate_key_button.clicked.connect(self._generate_rsa_key)
        self.encrypt_button.clicked.connect(self._encrypt_message)
        self.decrypt_button.clicked.connect(self._decrypt_message)

        self.key_size_selector.currentTextChanged.connect(
            lambda _: self._refresh_charts()
        )
        self.attack_panel.qubits_changed.connect(lambda _: self._refresh_charts())
        self.attack_panel.log_message.connect(self._append_log_block)
        self.attack_panel.quantum_simulated.connect(lambda _: self._refresh_charts())

    def _generate_rsa_key(self) -> None:
        key_size = int(self.key_size_selector.currentText())
        try:
            metadata = self.rsa_engine.generate_keypair(key_size)
        except Exception as exc:  # pragma: no cover - backend dependent
            self._show_error(f"Key generation failed: {exc}")
            return

        self.modulus_bits_value.setText(f"{metadata.modulus_bits} bits")
        self.modulus_preview_value.setText(metadata.modulus_preview)
        self.public_exponent_value.setText(str(metadata.public_exponent))
        self.classical_security_value.setText(metadata.classical_security_level)
        self.industry_note_value.setText(metadata.industry_note)
        self.attack_panel.quantum_key_selector.setCurrentText(str(key_size))
        self._refresh_charts()

        self._append_log_block(
            "--------------------------------\n"
            "EVENT: RSA Key Generation\n"
            f"Key Size: {metadata.key_size} bits\n"
            f"Public Exponent: {metadata.public_exponent}\n"
            f"Modulus Size: {metadata.modulus_bits} bits\n"
            "--------------------------------"
        )

    def _encrypt_message(self) -> None:
        plaintext = self.plaintext_input.toPlainText().strip()
        if not plaintext:
            self._show_error("Provide plaintext before encryption.")
            return

        try:
            ciphertext = self.rsa_engine.encrypt_message(plaintext)
        except Exception as exc:
            self._show_error(f"Encryption failed: {exc}")
            return

        self.ciphertext_output.setPlainText(ciphertext)
        self._append_log_block(
            "--------------------------------\n"
            "EVENT: RSA Encryption\n"
            f"Plaintext Length: {len(plaintext)} bytes\n"
            f"Ciphertext Length: {len(ciphertext)} Base64 chars\n"
            "--------------------------------"
        )

    def _decrypt_message(self) -> None:
        ciphertext = self.ciphertext_output.toPlainText().strip()
        if not ciphertext:
            self._show_error("Provide ciphertext before decryption.")
            return

        try:
            plaintext = self.rsa_engine.decrypt_message(ciphertext)
        except Exception as exc:
            self._show_error(f"Decryption failed: {exc}")
            return

        self.decrypted_output.setPlainText(plaintext)
        self._append_log_block(
            "--------------------------------\n"
            "EVENT: RSA Decryption\n"
            f"Recovered Plaintext Length: {len(plaintext)} bytes\n"
            "--------------------------------"
        )

    def _refresh_charts(self) -> None:
        selected_key_size = int(self.key_size_selector.currentText())
        qubits = self.attack_panel.available_logical_qubits
        self.charts_panel.update_charts(
            selected_key_size=selected_key_size,
            available_logical_qubits=qubits,
        )

    def _append_log_block(self, block: str) -> None:
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_output.appendPlainText(f"[{timestamp}]")
        self.log_output.appendPlainText(block.strip())
        self.log_output.appendPlainText("")
        self.log_output.verticalScrollBar().setValue(
            self.log_output.verticalScrollBar().maximum()
        )

    def _show_error(self, message: str) -> None:
        QMessageBox.critical(self, "RSA Quantum Summit Demo", message)
        self._append_log_block(
            "--------------------------------\n"
            "EVENT: Error\n"
            f"Details: {message}\n"
            "--------------------------------"
        )

    def _apply_dark_theme(self) -> None:
        self.setStyleSheet(
            """
            QWidget {
                background-color: #0f1117;
                color: #e6edf3;
                font-family: "Segoe UI", "Inter", Arial, sans-serif;
                font-size: 11pt;
            }
            QGroupBox {
                border: 1px solid #2b3342;
                border-radius: 9px;
                margin-top: 10px;
                padding: 8px;
                font-weight: 600;
                color: #f5f7fa;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 4px;
            }
            QLabel {
                color: #dbe3ea;
            }
            QPushButton {
                background-color: #1f6feb;
                color: #ffffff;
                border: none;
                border-radius: 7px;
                padding: 8px 12px;
                font-weight: 600;
            }
            QPushButton:hover {
                background-color: #2b7fff;
            }
            QPushButton:pressed {
                background-color: #1557bf;
            }
            QPushButton:disabled {
                background-color: #42506a;
                color: #c0c8d1;
            }
            QComboBox, QPlainTextEdit {
                background-color: #151a22;
                border: 1px solid #2b3342;
                border-radius: 6px;
                padding: 6px;
                color: #edf2f7;
            }
            QProgressBar {
                border: 1px solid #2b3342;
                border-radius: 6px;
                background-color: #141925;
                color: #dfe8f2;
                text-align: center;
            }
            QProgressBar::chunk {
                background-color: #00b894;
                border-radius: 5px;
            }
            QScrollBar:vertical {
                background: #121723;
                width: 10px;
                margin: 0px;
            }
            QScrollBar::handle:vertical {
                background: #2d3748;
                border-radius: 4px;
            }
            """
        )

        self.closing_message.setStyleSheet(
            "QLabel { color: #9be9a8; font-weight: 700; font-size: 11pt; padding: 8px; }"
        )
        self.security_dependency_label.setStyleSheet(
            "QLabel { color: #7dd3fc; font-weight: 600; }"
        )
