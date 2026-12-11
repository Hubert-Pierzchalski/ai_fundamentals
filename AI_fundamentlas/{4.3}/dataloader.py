import numpy as np


class DataLoader:
    def __init__(self, modes_per_class=2, samples_per_mode=50, mean_range=(-1.0, 1.0), var_range=(0.05, 0.25), shuffle=True, seed=None):
        self.shuffle = shuffle
        self.rng = np.random.default_rng(seed)
        self.samples, self.labels = self.generate(modes_per_class, samples_per_mode, mean_range, var_range)

    def generate(self, modes_per_class=2, samples_per_mode=50, mean_range=(-1.0, 1.0), var_range=(0.05, 0.25)):
        counts = (modes_per_class, modes_per_class) if isinstance(modes_per_class, int) else modes_per_class
        samples, labels = [], []
        for label, num_modes in enumerate(counts):
            for _ in range(num_modes):
                mean = self.rng.uniform(*mean_range, size=2)
                std = np.sqrt(self.rng.uniform(*var_range, size=2))
                samples.append(self.rng.normal(mean, std, size=(samples_per_mode, 2)))
                labels.append(np.full(samples_per_mode, label, dtype=int))
        self.samples = np.vstack(samples)
        self.labels = np.concatenate(labels)
        return self.samples, self.labels

    def __len__(self):
        return len(self.samples)

    def __iter__(self):
        indices = np.arange(len(self.samples))
        if self.shuffle:
            self.rng.shuffle(indices)
        for i in indices:
            yield self.samples[i], int(self.labels[i])
