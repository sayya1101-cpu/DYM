import matplotlib.pyplot as plt
import numpy as np

# Data from previous UC test calculation
strain = np.array([0, 0.007, 0.013, 0.020, 0.026, 0.033, 0.039, 0.046, 0.050, 0.053])
stress = np.array([0, 0.263, 0.566, 0.908, 1.202, 1.407, 1.503, 1.535, 1.537, 1.503])

plt.figure(figsize=(6, 4))
plt.plot(strain * 100, stress, marker='o', color='#1f77b4', linewidth=2)
plt.title('Stress-Strain Curve (Unconfined Compression Test)', fontsize=12)
plt.xlabel('Axial Strain, $\epsilon$ (%)', fontsize=10)
plt.ylabel('Axial Stress, $\sigma$ (kg/cm²)', fontsize=10)
plt.grid(True, linestyle='--', alpha=0.6)
plt.axhline(y=max(stress), color='r', linestyle=':', label=f'q_u = {max(stress)} kg/cm²')
plt.legend()
plt.tight_layout()
plt.savefig('stress_strain.png', dpi=150)
print("Graph generated successfully.")
