from .base import Material
import numpy as np

class WoodVeneer(Material):
    """
    Thin wood veneer (e.g. maple, oak).
    High diffusion along grain (anisotropic), high attenuation.
    """
    def __init__(self, thickness_mm: float = 0.5):
        super().__init__("Wood Veneer", thickness_mm)
        # Wood scatters light significantly
        self.diffusion_sigma = 2.0 * thickness_mm 
        self.transmission = 0.3 / thickness_mm # Thicker = much darker
        
    def apply_optical_filter(self, image_buffer: np.ndarray) -> np.ndarray:
        # TODO: Add anisotropic diffusion for wood grain later
        # For now, isotropic diffusion
        diffused = self._apply_diffusion(image_buffer, self.diffusion_sigma)
        return self._apply_attenuation(diffused, self.transmission)

class Fabric(Material):
    """
    Woven fabric (e.g. cotton, linen).
    Medium diffusion, pattern noise (grid-like).
    """
    def __init__(self, thickness_mm: float = 1.0, weave_density: float = 0.8):
        super().__init__("Fabric", thickness_mm)
        self.diffusion_sigma = 1.5 * thickness_mm
        self.transmission = 0.5 * weave_density
        self.grain_noise = 0.05 # Add texture noise
        
    def apply_optical_filter(self, image_buffer: np.ndarray) -> np.ndarray:
        diffused = self._apply_diffusion(image_buffer, self.diffusion_sigma)
        attenuated = self._apply_attenuation(diffused, self.transmission)
        
        # Simulate weave texture interaction (simplified)
        noise = np.random.normal(1.0, self.grain_noise, image_buffer.shape)
        return np.clip(attenuated * noise, 0.0, 1.0)

class Paper(Material):
    """
    Heavy cardstock or washi paper.
    Very high diffusion (soft glow), good transmission.
    """
    def __init__(self, thickness_mm: float = 0.2):
        super().__init__("Paper", thickness_mm)
        self.diffusion_sigma = 3.0 # Very soft
        self.transmission = 0.8 # Translucent
        
    def apply_optical_filter(self, image_buffer: np.ndarray) -> np.ndarray:
        diffused = self._apply_diffusion(image_buffer, self.diffusion_sigma)
        return self._apply_attenuation(diffused, self.transmission)

class SmokedPlastic(Material):
    """
    Translucent black acrylic or polycarbonate.
    Low diffusion (sharp), uniform attenuation.
    """
    def __init__(self, thickness_mm: float = 2.0):
        super().__init__("Smoked Plastic", thickness_mm)
        self.diffusion_sigma = 0.5 # Keeps edges sharp
        self.transmission = 0.4 
        
    def apply_optical_filter(self, image_buffer: np.ndarray) -> np.ndarray:
        diffused = self._apply_diffusion(image_buffer, self.diffusion_sigma)
        return self._apply_attenuation(diffused, self.transmission)
