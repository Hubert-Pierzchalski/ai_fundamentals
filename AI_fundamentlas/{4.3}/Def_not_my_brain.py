import numpy as np

def heaviside(x):
    return np.heaviside(x, 1)

def sigmoid(x):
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

def d_relu(x):
    return np.where(x>0, 1.0, 0.0)

def d_leaky_relu(x):
    return np.where(x > 0, 1.0, 0.01)

def d_heaviside(x):
    np.ones_like(x, dtype=float)

activation_functions = [
    (heaviside, d_heaviside),
    (sigmoid, d_sigmoid),
    (np.sin, np.cos),
    (np.tanh, d_tanh),
    (np.sign, d_heaviside), #No information about derivative therefore heaviside's derivative is used.
    (relu, d_relu),
    (leaky_relu, d_leaky_relu)]



class SingleNeuron:
    def __init__(self, weights, activation_function):
        self.weights = weights
        self.bias = 0
        self.activation_function = activation_function

    def __call__(self, x):
        return self.activation_function(x * self.weights + self.bias)

def update_weight(neuron: SingleNeuron):
     pass