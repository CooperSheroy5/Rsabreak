"""Embedded matplotlib charts for RSA classical/quantum scaling narrative."""

from __future__ import annotations

from PyQt6.QtWidgets import QVBoxLayout, QWidget
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg
from matplotlib.figure import Figure

from core.scaling_analysis import build_scaling_data


class SummitCharts(QWidget):
    """Three-chart visualization panel used in the main window center column."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.figure = Figure(figsize=(10, 9), facecolor="#111318")
        self.canvas = FigureCanvasQTAgg(self.figure)
        self.ax_classical, self.ax_quantum, self.ax_longevity = self.figure.subplots(3, 1)
        self.ax_longevity_qubits = self.ax_longevity.twinx()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.canvas)

        self.update_charts(selected_key_size=2048, available_logical_qubits=3200)

    def update_charts(self, selected_key_size: int, available_logical_qubits: int) -> None:
        """Redraw all graphs when key size or qubit budget changes."""
        data = build_scaling_data(available_logical_qubits)

        self._draw_classical_graph(
            selected_key_size=selected_key_size,
            key_sizes=data.key_sizes,
            classical_days=data.classical_days,
        )
        self._draw_quantum_overlay_graph(
            selected_key_size=selected_key_size,
            key_sizes=data.key_sizes,
            classical_days=data.classical_days,
            quantum_days=data.quantum_days,
        )
        self._draw_longevity_graph(
            years=data.years,
            projected_qubits=data.projected_logical_qubits,
            breakable_key_bits=data.projected_breakable_key_bits,
            longevity_by_key=data.longevity_by_key_size,
        )

        self.figure.tight_layout(pad=1.8)
        self.canvas.draw_idle()

    def _draw_classical_graph(
        self,
        selected_key_size: int,
        key_sizes: list[int],
        classical_days: list[float],
    ) -> None:
        ax = self.ax_classical
        ax.clear()
        self._style_axis(ax)

        ax.semilogy(
            key_sizes,
            classical_days,
            color="#f5a623",
            marker="o",
            linewidth=2.4,
            label="Classical factoring effort",
        )
        if selected_key_size in key_sizes:
            idx = key_sizes.index(selected_key_size)
            ax.scatter(
                [selected_key_size],
                [classical_days[idx]],
                color="#ffd27a",
                s=70,
                zorder=5,
            )

        ax.set_title(
            "Graph 1: Key Size vs Classical Attack Time",
            color="#e6edf3",
            fontsize=11,
            loc="left",
        )
        ax.set_xlabel("RSA Key Size (bits)", color="#a9b1bc")
        ax.set_ylabel("Estimated Time (days, log scale)", color="#a9b1bc")
        ax.legend(loc="upper left", frameon=False, fontsize=8)

    def _draw_quantum_overlay_graph(
        self,
        selected_key_size: int,
        key_sizes: list[int],
        classical_days: list[float],
        quantum_days: list[float],
    ) -> None:
        ax = self.ax_quantum
        ax.clear()
        self._style_axis(ax)

        ax.semilogy(
            key_sizes,
            quantum_days,
            color="#2dd4ff",
            marker="o",
            linewidth=2.4,
            label="Quantum model (Shor scaling)",
        )
        ax.semilogy(
            key_sizes,
            classical_days,
            color="#f5a623",
            linestyle="--",
            linewidth=1.8,
            label="Classical model (NFS scaling)",
        )

        if selected_key_size in key_sizes:
            idx = key_sizes.index(selected_key_size)
            ax.scatter(
                [selected_key_size],
                [quantum_days[idx]],
                color="#89f5ff",
                s=70,
                zorder=5,
            )

        ax.set_title(
            "Graph 2: Key Size vs Quantum Attack Time (Curve Overlay)",
            color="#e6edf3",
            fontsize=11,
            loc="left",
        )
        ax.set_xlabel("RSA Key Size (bits)", color="#a9b1bc")
        ax.set_ylabel("Estimated Time (days, log scale)", color="#a9b1bc")
        ax.legend(loc="upper left", frameon=False, fontsize=8)

    def _draw_longevity_graph(
        self,
        years: list[int],
        projected_qubits: list[int],
        breakable_key_bits: list[int],
        longevity_by_key: dict[int, int | None],
    ) -> None:
        ax_left = self.ax_longevity
        ax_right = self.ax_longevity_qubits

        ax_left.clear()
        ax_right.clear()
        self._style_axis(ax_left)
        self._style_axis(ax_right)

        ax_right.plot(
            years,
            projected_qubits,
            color="#7aa2f7",
            linewidth=2.2,
            label="Projected logical qubits",
        )
        ax_left.step(
            years,
            breakable_key_bits,
            where="mid",
            color="#61d095",
            linewidth=2.4,
            label="Largest breakable RSA key",
        )

        ax_left.set_title(
            "Graph 3: Projected RSA Longevity vs Quantum Advancement",
            color="#e6edf3",
            fontsize=11,
            loc="left",
        )
        ax_left.set_xlabel("Year", color="#a9b1bc")
        ax_left.set_ylabel("Breakable RSA Key Size (bits)", color="#a9b1bc")
        ax_right.set_ylabel("Available Logical Qubits", color="#a9b1bc")

        message_lines = []
        for key_size in (512, 1024, 2048, 4096):
            years_to_break = longevity_by_key.get(key_size)
            if years_to_break is None:
                message_lines.append(f"{key_size}-bit: beyond projection horizon")
            else:
                message_lines.append(f"{key_size}-bit: ~{years_to_break} years")

        ax_left.text(
            0.01,
            0.03,
            "Projected years to quantum break:\n" + "\n".join(message_lines),
            transform=ax_left.transAxes,
            color="#b7c0cc",
            fontsize=8,
            va="bottom",
            ha="left",
            bbox={"facecolor": "#131722", "alpha": 0.65, "edgecolor": "#2a3444"},
        )

    @staticmethod
    def _style_axis(axis) -> None:
        axis.set_facecolor("#111318")
        axis.tick_params(axis="x", colors="#9aa5b1")
        axis.tick_params(axis="y", colors="#9aa5b1")
        for spine in axis.spines.values():
            spine.set_color("#2a2f3a")
        axis.grid(color="#262b36", linestyle="--", linewidth=0.6, alpha=0.9)
