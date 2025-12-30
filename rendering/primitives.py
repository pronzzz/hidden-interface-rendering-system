import numpy as np
import cv2

# Primitives generate masks of (height, width)
# We use OpenCV for rasterization efficiency

class UIPrimitive:
    def render(self, canvas_width: int, canvas_height: int) -> np.ndarray:
        raise NotImplementedError

class HighContrastRect(UIPrimitive):
    def __init__(self, x: int, y: int, w: int, h: int, filled: bool = True):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.filled = filled
        
    def render(self, canvas_width: int, canvas_height: int) -> np.ndarray:
        canvas = np.zeros((canvas_height, canvas_width), dtype=np.float32)
        thickness = -1 if self.filled else 2
        # Draw white rect
        return cv2.rectangle(canvas, (self.x, self.y), (self.x + self.w, self.y + self.h), 1.0, thickness)

class ThickLine(UIPrimitive):
    """
    Lines must be thicker than usual to survive diffusion.
    """
    def __init__(self, start: tuple, end: tuple, thickness: int = 3):
        self.start = start
        self.end = end
        self.thickness = thickness
        
    def render(self, canvas_width: int, canvas_height: int) -> np.ndarray:
        canvas = np.zeros((canvas_height, canvas_width), dtype=np.float32)
        return cv2.line(canvas, self.start, self.end, 1.0, self.thickness)

class DotGrid(UIPrimitive):
    """
    A grid of dots, useful for ambient status patterns.
    """
    def __init__(self, rows: int, cols: int, spacing: int, radius: int = 1):
        self.rows = rows
        self.cols = cols
        self.spacing = spacing
        self.radius = radius
        
    def render(self, canvas_width: int, canvas_height: int) -> np.ndarray:
        canvas = np.zeros((canvas_height, canvas_width), dtype=np.float32)
        start_x = (canvas_width - (self.cols * self.spacing)) // 2
        start_y = (canvas_height - (self.rows * self.spacing)) // 2
        
        for r in range(self.rows):
            for c in range(self.cols):
                cx = start_x + c * self.spacing
                cy = start_y + r * self.spacing
                cv2.circle(canvas, (cx, cy), self.radius, 1.0, -1)
        return canvas
