# 📖 Hidden Interface Rendering System (HIRS) - Technical Guide

Welcome to the detailed technical documentation for HIRS. This guide is intended for developers and researchers looking to extend the system or integrate it into their physical products.

## 🧱 Core Concepts

### 1. Ambient Computing Philosophy
HIRS is built on the belief that **technology should accommodate materials, not the other way around**.
- **Traditional Displays**: Require black glass or transparent cutouts.
- **HIRS**: Works through existing surfaces (veneer, cloth) by "fighting" the optical loss with code.

### 2. Optical Compensation
The system addresses two main physical problems:
1.  **Attenuation**: Light gets darker as it passes through material.
    - *Solution*: **Brightness Amplification**. We map the logical "white" to the maximum physical overdrive of the PMOLED.
2.  **Diffusion (Blur)**: Light scatters, blurring edges.
    - *Solution*: **Inverse Diffusion**. We apply a sharpening filter (Unsharp Masking variant) that effectively "pre-distorts" the image. When the material blurs this pre-distorted image, it resolves back into a sharp(er) image.

## 🏗 System Architecture

### Directory Structure
```
hidden-interfaces/
├── display/           # Hardware Abstraction Layer
│   └── pmoled.py      # PMOLED constraints (duty cycle, resolution)
├── materials/         # Optical Model Database
│   ├── base.py        # Abstract Base Class
│   └── library.py     # Wood, Fabric, Paper, Plastic models
├── parallel_engine/   # Rendering Core
│   └── renderer.py    # Implementation of compensation algorithms
├── rendering/         # UI Toolkit
│   └── primitives.py  # Shapes optimized for low-res/high-blur
├── interfaces/        # High-level Logic
│   └── controller.py  # Visibility state machine
└── simulation/        # Virtual Verification
    └── simulator.py   # Run this to test without hardware
```

## 🛠 Extending the System

### Adding a New Material
To add a new material (e.g., "Concrete" or "Frosted Glass"), subclass `Material` in `materials/library.py`.

```python
class FrostedGlass(Material):
    def __init__(self, thickness_mm: float = 3.0):
        super().__init__("Frosted Glass", thickness_mm)
        # Low diffusion but high thickness
        self.diffusion_sigma = 1.0 
        self.transmission = 0.7 
        
    def apply_optical_filter(self, image_buffer: np.ndarray) -> np.ndarray:
        # Custom logic (e.g. adding spectral coloring)
        return super().apply_optical_filter(image_buffer)
```

### Porting to Real Hardware
The `PMOLEDDisplay` class in `display/pmoled.py` currently writes to a NumPy buffer. To use real hardware:
1.  Replace `PMOLEDDisplay` with a wrapper around a driver library (e.g., `luma.oled` for Raspberry Pi).
2.  In `set_buffer()`, send the numpy array to the SPI/I2C bus.

```python
# Pseudo-code for hardware integration
import luma.oled.device
class RealPMOLED(PMOLEDDisplay):
    def __init__(self):
        self.device = luma.oled.device.ssd1306(...)
    
    def set_buffer(self, new_buffer):
        # Convert float [0,1] to int [0, 255] and send
        image_data = (new_buffer * 255).astype(np.uint8)
        self.device.display(image_data)
```

## ⚖️ License
This project is open-source under the MIT License. See `LICENSE` for details.
