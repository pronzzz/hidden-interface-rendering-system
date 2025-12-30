from enum import Enum, auto
import time

class InterfaceState(Enum):
    HIDDEN = auto()
    FADE_IN = auto()
    VISIBLE = auto()
    FADE_OUT = auto()

class VisibilityController:
    """
    Manages the 'Hidden Interface' lifecycle. 
    The interface is typically completely off (HIDDEN), and only reveals 
    itself when needed, then disappears again.
    """
    
    def __init__(self, fade_duration_s: float = 1.0, active_duration_s: float = 5.0):
        self.state = InterfaceState.HIDDEN
        self.fade_duration = fade_duration_s
        self.active_duration = active_duration_s
        
        self.start_time = 0.0
        self.current_opacity = 0.0
        
    def trigger(self):
        """External event triggers the interface (e.g. proximity sensor)."""
        if self.state == InterfaceState.HIDDEN:
            self.state = InterfaceState.FADE_IN
            self.start_time = time.time()
        elif self.state == InterfaceState.FADE_OUT:
            # Reverse direction
            self.state = InterfaceState.FADE_IN
            # Adjust start time to match current opacity
            elapsed = self.current_opacity * self.fade_duration
            self.start_time = time.time() - elapsed
        elif self.state == InterfaceState.VISIBLE:
            # Reset timeout
            self.start_time = time.time()

    def update(self):
        """Update state machine logic. Should be called every frame loop."""
        now = time.time()
        
        if self.state == InterfaceState.HIDDEN:
            self.current_opacity = 0.0
            
        elif self.state == InterfaceState.FADE_IN:
            elapsed = now - self.start_time
            self.current_opacity = min(elapsed / self.fade_duration, 1.0)
            if self.current_opacity >= 1.0:
                self.state = InterfaceState.VISIBLE
                self.start_time = now # Reset timer for active duration
                
        elif self.state == InterfaceState.VISIBLE:
            self.current_opacity = 1.0
            if (now - self.start_time) > self.active_duration:
                self.state = InterfaceState.FADE_OUT
                self.start_time = now
                
        elif self.state == InterfaceState.FADE_OUT:
            elapsed = now - self.start_time
            self.current_opacity = max(1.0 - (elapsed / self.fade_duration), 0.0)
            if self.current_opacity <= 0.0:
                self.state = InterfaceState.HIDDEN

    def get_opacity(self) -> float:
        return self.current_opacity
