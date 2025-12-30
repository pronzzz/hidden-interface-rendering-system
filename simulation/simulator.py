import numpy as np
import matplotlib.pyplot as plt
import os
import sys

# Ensure parent directory is in path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from display.pmoled import PMOLEDDisplay
from materials.library import WoodVeneer, Fabric, SmokedPlastic, Paper
from parallel_engine.renderer import ParallelRenderer
from rendering.primitives import HighContrastRect, DotGrid
from interfaces.controller import VisibilityController

def run_simulation():
    print("Initializing Hidden Interface System...")
    
    # 1. Setup Hardware
    WIDTH, HEIGHT = 128, 64
    display = PMOLEDDisplay(WIDTH, HEIGHT)
    
    # 2. Setup Engine
    wood = WoodVeneer(thickness_mm=0.6)
    renderer = ParallelRenderer(WIDTH, HEIGHT, target_material=wood)
    
    # 3. Setup Logic
    controller = VisibilityController(fade_duration_s=0.5, active_duration_s=2.0)
    controller.trigger() # Wake up interface
    
    # 4. Simulation Loop (Single Frame Snapshot)
    # Advance time to fully visible state
    controller.state = controller.state.VISIBLE
    controller.current_opacity = 1.0
    
    print(f"Material: {wood.name}")
    print(f"Interface State: {controller.state}")
    
    # Render Content
    renderer.clear()
    
    # Draw a "Battery" icon and some dots
    rect = HighContrastRect(10, 20, 30, 20, filled=False)
    fill = HighContrastRect(14, 24, 15, 12, filled=True)
    dots = DotGrid(rows=3, cols=5, spacing=6, radius=2)
    
    renderer.draw_primitive(rect.render(WIDTH, HEIGHT), controller.get_opacity())
    renderer.draw_primitive(fill.render(WIDTH, HEIGHT), controller.get_opacity())
    
    # Combine with dots on the right side? No, just draw dots separate
    dots_mask = dots.render(WIDTH, HEIGHT)
    # Shift dots to right
    dots_shifted = np.roll(dots_mask, 60, axis=1)    
    renderer.draw_primitive(dots_shifted, controller.get_opacity())
    
    # Get Compensated Buffer
    source_buffer = renderer.render_frame()
    
    # Update Display
    display.set_buffer(source_buffer)
    
    # 5. Simulate Material Transport ( what the USER sees)
    physical_output = display.get_physical_brightness_map()
    perceived_image = wood.apply_optical_filter(physical_output)
    
    # 6. Visualization
    fig, axes = plt.subplots(3, 1, figsize=(6, 8))
    
    # Raw Buffer (What is sent to OLED)
    axes[0].imshow(source_buffer, cmap='inferno', vmin=0, vmax=1)
    axes[0].set_title("1. Compensated Source Buffer (To OLED)")
    axes[0].axis('off')
    
    # Ideal Output (If no material existed)
    axes[1].imshow(physical_output, cmap='gray', vmin=0, vmax=display.max_brightness)
    axes[1].set_title("2. Physical OLED Emission")
    axes[1].axis('off')
    
    # Perceived (Through Material)
    axes[2].imshow(perceived_image, cmap='magma')
    axes[2].set_title(f"3. Perceived through {wood.name} (Simulated)")
    axes[2].axis('off')
    
    plt.tight_layout()
    output_path = os.path.join(os.path.dirname(__file__), "simulation_result.png")
    plt.savefig(output_path)
    print(f"Simulation saved to {output_path}")

if __name__ == "__main__":
    run_simulation()
