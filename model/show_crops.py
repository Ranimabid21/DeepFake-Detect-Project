import sys
import numpy as np
import matplotlib.pyplot as plt

a = np.load(sys.argv[1])
fig, ax = plt.subplots(2, 10, figsize=(20, 4))
for i, axis in enumerate(ax.flat):
    axis.imshow(a[i])
    axis.axis("off")
plt.show()