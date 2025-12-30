from abc import ABC, abstractmethod
import numpy as np
from scipy.ndimage import gaussian_filter

class Material(ABC):
    """
    Abstract base class for surface materials in Hidden Interfaces.
    """
    def __init__(self, name: str, thickness_mm: float):
        self.name = name
        self.thickness_mm = thickness_mm
    
    @abstractmethod
    def apply_optical_filter(self, image_buffer: np.ndarray) -> np.ndarray:
        """
        Simulates the visual effect of seeing the interface through this material.
        
        Args:
            image_buffer: The source image from the display (pixels in float 0.0-1.0).
            
        Returns:
            The perceived image after passing through the material.
        """
        pass

    def _apply_diffusion(self, buffer: np.ndarray, sigma: float) -> np.ndarray:
        """Helper to apply Gaussian diffusion (blur)."""
        return gaussian_filter(buffer, sigma=sigma)
        
    def _apply_attenuation(self, buffer: np.ndarray, transmission_factor: float) -> np.ndarray:
        """Helper to apply light attenuation (dimming)."""
        return buffer * transmission_factor

    def __repr__(self):
        return f"<Material: {self.name} ({self.thickness_mm}mm)>"
