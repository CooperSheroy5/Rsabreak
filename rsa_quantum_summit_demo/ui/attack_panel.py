"""Right-side controls for classical weakness and quantum simulations."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

from PyQt6.QtCore import QObject, QPropertyAnimation, QRunnable, Qt, QThreadPool, pyqtSignal
from PyQt6.QtWidgets import (
    QComboBox,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QPlainTextEdit,
    QProgressBar,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from core.classical_attacks import (
    AttackResult,
    fermat_close_primes_demo,
    low_exponent_misuse_demo,
    small_key_factorization_demo,
)
from core.quantum_model import (
    QuantumSimulationResult,
    mlkem_comparison_summary,
    simulate_shor_threat,
)


class WorkerSignals(QObject):
    """Signals emitted from background task workers."""

    progress = pyqtSignal(int, str)
    completed = pyqtSignal(object)
    failed = pyqtSignal(str)


class AttackRunnable(QRunnable):
    """QRunnable wrapper for attack functions with progress callbacks."""

    def __init__(self, attack_fn):
        super().__init__()
        self.attack_fn = attack_fn
        self.signals = WorkerSignals()

    def run(self) -> None:
        try:
            result = self.attack_fn(progress_callback=self._on_progress)
            self.signals.completed.emit(result)
        except Exception as exc:  # pragma: no cover - runtime safety
            self.signals.failed.emit(str(exc))

    def _on_progress(self, value: int, message: str) -> None:
        self.signals.progress.emit(value, message)


@dataclass(slots=True)
class AttackConfig:
    explanation: str
    function: Callable[..., AttackResult]


class AttackPanel(QWidget):
    """Unified panel for implementation weaknesses and quantum threat modeling."""

    log_message = pyqtSignal(str)
    qubits_changed = pyqtSignal(int)
    quantum_simulated = pyqtSignal(object)

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.thread_pool = QThreadPool.globalInstance()
        self._progress_animation = QPropertyAnimation()
        self._current_worker: AttackRunnable | None = None

        self.attack_configs: dict[str, AttackConfig] = {
            "Small key factorization": AttackConfig(
                explanation=(
                    "Demonstrates that intentionally tiny RSA moduli can be factored "
                    "with direct trial division."
                ),
                function=small_key_factorization_demo,
            ),
            "Close primes (Fermat attack)": AttackConfig(
                explanation=(
                    "Demonstrates weak prime generation where p and q are too close, "
                    "making Fermat factorization efficient."
                ),
                function=fermat_close_primes_demo,
            ),
            "Low public exponent misuse": AttackConfig(
                explanation=(
                    "Demonstrates textbook RSA misuse with e=3 and no randomized padding, "
                    "allowing cube-root plaintext recovery."
                ),
                function=low_exponent_misuse_demo,
            ),
        }

        self._build_ui()
        self._wire_events()

    @property
    def available_logical_qubits(self) -> int:
        return self.qubits_slider.value()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(10, 10, 10, 10)
        root.setSpacing(12)

        classical_group = QGroupBox("Implementation Weaknesses")
        classical_layout = QVBoxLayout(classical_group)
        classical_layout.setSpacing(8)

        self.attack_selector = QComboBox()
        self.attack_selector.addItems(self.attack_configs.keys())
        classical_layout.addWidget(self.attack_selector)

        self.attack_explanation = QLabel()
        self.attack_explanation.setWordWrap(True)
        classical_layout.addWidget(self.attack_explanation)

        row = QHBoxLayout()
        self.run_attack_button = QPushButton("Run Demonstration")
        row.addWidget(self.run_attack_button)
        classical_layout.addLayout(row)

        self.attack_progress = QProgressBar()
        self.attack_progress.setRange(0, 100)
        self.attack_progress.setValue(0)
        classical_layout.addWidget(self.attack_progress)

        self.attack_status = QLabel("Ready")
        classical_layout.addWidget(self.attack_status)

        self.attack_output = QPlainTextEdit()
        self.attack_output.setReadOnly(True)
        self.attack_output.setPlaceholderText("Attack output will appear here...")
        self.attack_output.setMinimumHeight(170)
        classical_layout.addWidget(self.attack_output)

        quantum_group = QGroupBox("Quantum Threat Model")
        quantum_layout = QVBoxLayout(quantum_group)
        quantum_layout.setSpacing(8)

        self.quantum_key_selector = QComboBox()
        self.quantum_key_selector.addItems(["512", "1024", "2048", "4096"])
        quantum_layout.addWidget(QLabel("Target RSA Key Size"))
        quantum_layout.addWidget(self.quantum_key_selector)

        quantum_layout.addWidget(QLabel("Available Logical Qubits"))
        slider_row = QHBoxLayout()
        self.qubits_slider = QSlider(Qt.Orientation.Horizontal)
        self.qubits_slider.setRange(256, 20000)
        self.qubits_slider.setPageStep(256)
        self.qubits_slider.setSingleStep(64)
        self.qubits_slider.setValue(3200)
        self.qubit_value_label = QLabel("3,200")
        slider_row.addWidget(self.qubits_slider, stretch=1)
        slider_row.addWidget(self.qubit_value_label)
        quantum_layout.addLayout(slider_row)

        self.run_quantum_button = QPushButton("Simulate Shor Model")
        quantum_layout.addWidget(self.run_quantum_button)

        self.quantum_output = QPlainTextEdit()
        self.quantum_output.setReadOnly(True)
        self.quantum_output.setPlaceholderText(
            "Quantum simulation output will appear here..."
        )
        self.quantum_output.setMinimumHeight(220)
        quantum_layout.addWidget(self.quantum_output)

        comparison_group = QGroupBox("Conceptual Comparison: RSA vs ML-KEM")
        comparison_layout = QVBoxLayout(comparison_group)
        comparison_text = QPlainTextEdit()
        comparison_text.setReadOnly(True)
        comparison_text.setPlainText(mlkem_comparison_summary())
        comparison_text.setMinimumHeight(140)
        comparison_layout.addWidget(comparison_text)

        root.addWidget(classical_group, stretch=5)
        root.addWidget(quantum_group, stretch=5)
        root.addWidget(comparison_group, stretch=3)

        self._set_attack_explanation()

    def _wire_events(self) -> None:
        self.attack_selector.currentTextChanged.connect(self._set_attack_explanation)
        self.run_attack_button.clicked.connect(self.run_selected_attack)
        self.run_quantum_button.clicked.connect(self.run_quantum_simulation)
        self.qubits_slider.valueChanged.connect(self._on_qubit_slider_changed)

    def _set_attack_explanation(self) -> None:
        selected = self.attack_selector.currentText()
        config = self.attack_configs[selected]
        self.attack_explanation.setText(config.explanation)

    def _on_qubit_slider_changed(self, value: int) -> None:
        self.qubit_value_label.setText(f"{value:,}")
        self.qubits_changed.emit(value)

    def run_selected_attack(self) -> None:
        selected = self.attack_selector.currentText()
        config = self.attack_configs[selected]

        self.run_attack_button.setEnabled(False)
        self.attack_progress.setValue(0)
        self.attack_status.setText("Running...")
        self.attack_output.clear()

        worker = AttackRunnable(config.function)
        self._current_worker = worker
        worker.signals.progress.connect(self._on_attack_progress)
        worker.signals.completed.connect(self._on_attack_completed)
        worker.signals.failed.connect(self._on_attack_failed)
        self.thread_pool.start(worker)

    def _on_attack_progress(self, value: int, message: str) -> None:
        self.attack_status.setText(message)
        self._progress_animation.stop()
        self._progress_animation = QPropertyAnimation(self.attack_progress, b"value")
        self._progress_animation.setDuration(180)
        self._progress_animation.setStartValue(self.attack_progress.value())
        self._progress_animation.setEndValue(value)
        self._progress_animation.start()

    def _on_attack_completed(self, result: AttackResult) -> None:
        self._current_worker = None
        self.run_attack_button.setEnabled(True)
        self.attack_status.setText("Completed")
        self.attack_progress.setValue(100)

        summary_block = self._format_attack_block(result)
        explanatory = (
            f"{summary_block}\n"
            f"Why this worked:\n- {result.why_it_worked}\n\n"
            f"Proper implementation mitigates this:\n- {result.mitigation}\n\n"
            f"Technical details:\n- {result.details}"
        )
        self.attack_output.setPlainText(explanatory)
        self.log_message.emit(summary_block)

    def _on_attack_failed(self, error_message: str) -> None:
        self._current_worker = None
        self.run_attack_button.setEnabled(True)
        self.attack_status.setText("Failed")
        self.attack_output.setPlainText(
            "Attack demo failed unexpectedly.\n"
            f"Error: {error_message}\n\n"
            "This tool is educational and only targets intentionally weak keys."
        )
        self.log_message.emit(
            "--------------------------------\n"
            "ATTACK: Demonstration Failure\n"
            "Result: ERROR\n"
            "--------------------------------"
        )

    def run_quantum_simulation(self) -> None:
        key_size = int(self.quantum_key_selector.currentText())
        available_qubits = self.qubits_slider.value()
        result = simulate_shor_threat(
            key_size=key_size,
            available_logical_qubits=available_qubits,
        )
        self.quantum_output.setPlainText(self._format_quantum_output(result))
        self.log_message.emit(self._format_quantum_block(result))
        self.quantum_simulated.emit(result)

    @staticmethod
    def _format_attack_block(result: AttackResult) -> str:
        status = "SUCCESS" if result.success else "FAILED"
        return (
            "--------------------------------\n"
            f"ATTACK: {result.attack_name}\n"
            f"Key Size: {result.key_size} bits\n"
            f"Time: {result.elapsed_seconds:.2f} seconds\n"
            f"Result: {status}\n"
            "--------------------------------"
        )

    @staticmethod
    def _format_quantum_block(result: QuantumSimulationResult) -> str:
        return (
            "--------------------------------\n"
            "SIMULATION: Shor's Algorithm\n"
            f"Key Size: {result.key_size} bits\n"
            f"Estimated Required Logical Qubits: {result.required_logical_qubits:,}\n"
            "Estimated Complexity: Polynomial\n"
            f"Result: {result.result}\n"
            "--------------------------------"
        )

    def _format_quantum_output(self, result: QuantumSimulationResult) -> str:
        runtime_line = (
            f"Estimated Runtime (if resourced): {result.estimated_runtime_hours:.2f} hours"
            if result.estimated_runtime_hours is not None
            else "Estimated Runtime (if resourced): N/A at current qubit budget"
        )

        walkthrough = "\n".join(result.walkthrough)
        return (
            f"{self._format_quantum_block(result)}\n"
            f"Classical factoring complexity: {result.classical_complexity}\n"
            f"Quantum factoring complexity: {result.quantum_complexity}\n"
            f"Resource coverage: {result.feasibility_ratio * 100:.1f}%\n"
            f"{runtime_line}\n\n"
            "Reduction summary (factoring -> period finding):\n"
            f"{walkthrough}"
        )
