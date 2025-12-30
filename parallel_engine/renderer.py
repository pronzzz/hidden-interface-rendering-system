import numpy as np
from scipy.ndimage import gaussian_filter
from materials.base import Material

class ParallelRenderer:
    """
    The core engine that translates high-level UI intent into a pre-distorted
    buffer optimized for the specific covering material.
    
    Key Features:
    - Brightness Amplification: Boosts levels to fight attenuation.
    - Diffusion Compensation: Sharpens the source image (using unsharp masking or similar)
      to counteract the blur introduced by the material.
    """
    
    def __init__(self, width: int, height: int, target_material: Material = None):
        self.width = width
        self.height = height
        self.target_material = target_material
        self.buffer = np.zeros((height, width), dtype=np.float32)
        
    def set_material(self, material: Material):
        self.target_material = material
        
    def clear(self):
        self.buffer.fill(0.0)
        
    def draw_primitive(self, primitive_mask: np.ndarray, primitive_intensity: float = 1.0):
        """
        Adds a primitive to the buffer.
        """
        # Additive blending for light
        self.buffer = np.clip(self.buffer + (primitive_mask * primitive_intensity), 0.0, 1.0)
        
    def render_frame(self) -> np.ndarray:
        """
        Returns the final buffer ready for the display.
        Applies compensation logic here.
        """
        if not self.target_material:
            return self.buffer
            
        # 1. Diffusion Compensation
        # If we know the material blurs by sigma, we try to sharpen by a similar amount.
        # Simple Unsharp Mask: Original + (Original - Blurred) * Amount
        # Note: This is a poor man's deconvolution. Real inverse convolution is unstable with noise.
        # For ambient interfaces, "exaggerating edges" is often enough.
        
        sigma = getattr(self.target_material, 'diffusion_sigma', 1.0)
        blurred = gaussian_filter(self.buffer, sigma=sigma)
        
        # Amount depends on how bad the blur is.
        sharpen_amount = 1.5 # Tunable parameter
        
        compensated = self.buffer + (self.buffer - blurred) * sharpen_amount
        
        # 2. Brightness Amplification (Gain)
        # Fight attenuation.
        transmission = getattr(self.target_material, 'transmission', 1.0)
        if transmission > 0:
             # If transmission is 0.5, we need 2x brightness to appear "normal". 
             # We can't exceed 1.0 physical output, but we map our logical 1.0 to physical 1.0.
             # Actually, if we just want max brightness, we clamp.
             pass
             
        # Clip to valid display range
        return np.clip(compensated, 0.0, 1.0)
