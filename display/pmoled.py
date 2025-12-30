import numpy as np

class PMOLEDDisplay:
    """
    Simulates a Passive-Matrix OLED (PMOLED) display constraints.
    
    Key Characteristics tailored for Ambient Computing:
    - Lower duty cycle (less brightness than AMOLED)
    - Row-scanning limitations
    - "Perfect" black levels (crucial for hiding the interface)
    """
    
    def __init__(self, width: int = 128, height: int = 64, max_brightness: float = 1000.0):
        """
        Args:
            width (int): Display width in pixels.
            height (int): Display height in pixels.
            max_brightness (float): Peak brightness in nits (cd/m^2).
        """
        self.width = width
        self.height = height
        self.max_brightness = max_brightness
        
        # The framebuffer is a monochrome float array [0.0, 1.0]
        # We assume monochrome for high contrast hidden interfaces, 
        # but this could be extended to RGB.
        self.buffer = np.zeros((height, width), dtype=np.float32)
        
        # Hardware specific constants
        self.scan_rate_hz = 60.0 # Common for simple PMOLEDs
        self.pixel_pitch_mm = 0.25 # approx for small displays
        
    def clear(self):
        """Clears the display buffer to pure black."""
        self.buffer.fill(0.0)
        
    def set_pixel(self, x: int, y: int, intensity: float):
        """
        Sets a specific pixel brightness.
        
        Args:
            x, y (int): Coordinates
            intensity (float): 0.0 to 1.0
        """
        if 0 <= x < self.width and 0 <= y < self.height:
            self.buffer[y, x] = np.clip(intensity, 0.0, 1.0)
            
    def set_buffer(self, new_buffer: np.ndarray):
        """Batch update the entire buffer."""
        if new_buffer.shape == (self.height, self.width):
            self.buffer = np.clip(new_buffer, 0.0, 1.0)
        else:
            raise ValueError(f"Buffer shape mismatch. Expected {(self.height, self.width)}, got {new_buffer.shape}")

    def get_physical_brightness_map(self) -> np.ndarray:
        """
        Returns the physical brightness map in nits.
        Simulates PMOLED driver behavior where high load on a row might 
        slightly dim pixels (row driver resistance), though we'll keep it 
        simple for now.
        """
        # Linear mapping for now, but good hook for more complex physics later
        return self.buffer * self.max_brightness

    def energy_consumption_watts(self) -> float:
        """
        Estimates power consumption based on active pixels.
        OLED power is roughly proportional to average pixel level.
        """
        # Constants for a hypothetical low-power PMOLED driver
        static_driver_power = 0.01 # Watts (controller)
        max_pixel_power = 0.05 # Watts (all pixels full white)
        
        average_level = np.mean(self.buffer)
        return static_driver_power + (average_level * max_pixel_power)

    def __repr__(self):
        return f"<PMOLEDDisplay {self.width}x{self.height} | Max {self.max_brightness} nits>"
