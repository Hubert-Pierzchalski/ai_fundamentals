import tkinter as tk
from tkinter import ttk
import numpy as np
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

from dataloader import DataLoader
from Def_not_my_brain import SingleNeuron, activation_functions


class NeuronApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Single Neuron Classifier")

        self.dataloader = None
        self.neuron = SingleNeuron([0.1, -0.1], activation_functions["sigmoid"])
        self.show_boundary = False

        controls = tk.Frame(root, padx=10, pady=10)
        controls.pack(side=tk.LEFT, fill=tk.Y)

        self.modes_var = self._add_field(controls, "Modes per class:", "2")
        self.samples_var = self._add_field(controls, "Samples per mode:", "50")
        self.lr_var = self._add_field(controls, "Learning rate:", "0.05")
        self.epochs_var = self._add_field(controls, "Epochs:", "50")

        tk.Label(controls, text="Activation:").pack(anchor="w", pady=(6, 0))
        self.act_var = tk.StringVar(value="sigmoid")
        ttk.Combobox(controls, textvariable=self.act_var, values=list(activation_functions.keys()), state="readonly", width=15).pack(fill=tk.X, pady=2)

        tk.Button(controls, text="Generate Data", command=self.generate_data).pack(fill=tk.X, pady=(10, 3))
        tk.Button(controls, text="Train", command=self.train_neuron).pack(fill=tk.X, pady=3)
        tk.Button(controls, text="Evaluate", command=self.evaluate_neuron).pack(fill=tk.X, pady=3)

        self.status_var = tk.StringVar(value="")
        tk.Label(controls, textvariable=self.status_var, justify=tk.LEFT, pady=10).pack(anchor="w")

        self.fig = Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=root)
        self.canvas.get_tk_widget().pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.generate_data()

    def _add_field(self, parent, label, default):
        tk.Label(parent, text=label).pack(anchor="w", pady=(4, 0))
        var = tk.StringVar(value=default)
        tk.Entry(parent, textvariable=var, width=18).pack(fill=tk.X)
        return var

    def generate_data(self):
        modes = max(1, int(self.modes_var.get()))
        samples = max(1, int(self.samples_var.get()))
        self.dataloader = DataLoader(modes_per_class=modes, samples_per_mode=samples)
        self.neuron = SingleNeuron(np.random.normal(0, 0.1, size=2), activation_functions[self.act_var.get()])
        self.show_boundary = False
        self.status_var.set(f"Generated {len(self.dataloader)} samples")
        self.draw_plot()

    def train_neuron(self):
        lr = float(self.lr_var.get())
        epochs = max(1, int(self.epochs_var.get()))
        act_name = self.act_var.get()

        self.neuron = SingleNeuron(np.random.normal(0, 0.1, size=2), activation_functions[act_name], learning_rate=lr)
        self.neuron.fit(self.dataloader, epochs=epochs)
        self.show_boundary = True
        self._update_status_and_plot(act_name)

    def evaluate_neuron(self):
        act_name = self.act_var.get()
        self.neuron.set_activation(activation_functions[act_name])
        self.show_boundary = True
        self._update_status_and_plot(act_name)

    def _update_status_and_plot(self, act_name):
        preds = self.neuron.predict(self.dataloader.samples)
        acc = np.mean(preds == self.dataloader.labels) * 100
        w = self.neuron.weight
        self.status_var.set(f"Activation: {act_name}\nAccuracy: {acc:.1f}%\nw: [{w[0]:.2f}, {w[1]:.2f}]\nb: {self.neuron.bias:.2f}")
        self.draw_plot()

    def draw_plot(self):
        self.ax.clear()
        X, y = self.dataloader.samples, self.dataloader.labels
        pad = 0.5
        x_min, x_max = X[:, 0].min() - pad, X[:, 0].max() + pad
        y_min, y_max = X[:, 1].min() - pad, X[:, 1].max() + pad

        if self.show_boundary:
            xx, yy = np.meshgrid(np.linspace(x_min, x_max, 200), np.linspace(y_min, y_max, 200))
            grid = np.c_[xx.ravel(), yy.ravel()]
            zz = self.neuron.predict(grid).reshape(xx.shape)
            self.ax.contourf(xx, yy, zz, levels=[-0.5, 0.5, 1.5], colors=["#ffcccc", "#cce5ff"], alpha=0.6)

        self.ax.scatter(X[y == 0, 0], X[y == 0, 1], c="red", edgecolors="k", label="Class 0")
        self.ax.scatter(X[y == 1, 0], X[y == 1, 1], c="blue", edgecolors="k", label="Class 1")
        self.ax.set_xlim(x_min, x_max)
        self.ax.set_ylim(y_min, y_max)
        self.ax.set_xlabel("x")
        self.ax.set_ylabel("y")
        self.ax.legend(loc="upper right")
        self.canvas.draw()


if __name__ == "__main__":
    root = tk.Tk()
    NeuronApp(root)
    root.mainloop()
