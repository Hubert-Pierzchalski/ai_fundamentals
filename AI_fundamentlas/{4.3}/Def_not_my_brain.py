import numpy as np

def heaviside(x):
    return np.heaviside(x, 1)

def sigmoid(x):
    x = np.clip(x, -500, 500)
    return 1 / (1 + np.exp(-x))

def relu(x):
    return np.maximum(0, x)

def leaky_relu(x):
    return np.maximum(0.01*x, x)

def d_sigmoid(x):
  s = sigmoid(x)
  return s * (1 - s)

def d_tanh(x):
    return 1 - np.tanh(x)**2

def d_heaviside(x):
    return np.ones_like(x, dtype=float)

activation_functions = {
    "heaviside": (heaviside, d_heaviside),
    "sigmoid": (sigmoid, d_sigmoid),
    "sin": (np.sin, np.cos),
    "tanh": (np.tanh, d_tanh),
    "sign": (np.sign, None),
    "relu": (relu, None),
    "leaky_relu": (leaky_relu, None),
}

def loss_func(true_label, predicted_label):
    return true_label - predicted_label

class SingleNeuron:
    def __init__(self, weight=(0.0, 0.0), activation_function=activation_functions["heaviside"], learning_rate=1e-3):
        self.weight = np.array(weight, dtype=float)
        self.bias = 0.0
        self.set_activation(activation_function)
        self.learning_rate = learning_rate
        self.s = None

    def set_activation(self, activation_function):
        self.activation_function = activation_function[0]
        self.derivative_activation_function = activation_function[1]

    def forward(self, x):
        self.s = np.dot(x, self.weight) + self.bias
        return self.activation_function(self.s)

    def predict(self, x):
        out = self.forward(x)
        if self.activation_function in (np.sign, relu, leaky_relu):
            return (out > 0).astype(int)
        return (out >= 0.5).astype(int)

    def update_weights(self, loss, sample):
        grad_common = self.learning_rate * loss * self.derivative_activation_function(self.s)
        self.weight += grad_common * sample
        self.bias += grad_common

    def train(self, sample, true_label):
        pred = self.forward(sample)
        loss = loss_func(true_label, pred)
        self.update_weights(loss, sample)

    def fit(self, dataloader, epochs=50):
        for _ in range(epochs):
            for sample, label in dataloader:
                self.train(sample, label)