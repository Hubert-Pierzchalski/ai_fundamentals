import numpy as np

def sigmoid(x):
  return 1 / (1 + np.exp(-x))

def ReLU(x):
    return np.maximum(0, x)

def leakyReLU(x):
    return np.maximum(0.01*x, x)

activation_function = [np.heaviside, sigmoid, np.sin, np.tanh, np.sign, ReLU, leakyReLU]



class Single_Neuron:
    def __init__(self, weights, activation_function):
        self.weights = weights
        self.bias = 0
        self.activation_function = activation_function

    def __call__(self, x):
        return self.activation_function(x * self.weights + self.bias)

