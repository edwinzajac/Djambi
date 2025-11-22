import pygame
import logging

from config.const import *

logger = logging.getLogger(__name__)

class PlayerSetup:
    """Handle player name and color selection before game starts."""
    
    def __init__(self):
        self.available_colors = ["Purple", "Red", "Yellow", "Blue", "Green", "Orange", "Black"]
        self.player_names = ["", "", "", ""]
        self.player_colors = [None, None, None, None]
        self.current_player_index = 0
        self.current_step = "name"  # "name" or "color"
        self.setup_complete = False
        
        # Fonts
        self.large_font = pygame.font.SysFont('monospace', 32, bold=True)
        self.font = pygame.font.SysFont('monospace', 24)
        self.small_font = pygame.font.SysFont('monospace', 16)
        
    def get_player_input(self, screen):
        """Show input screen for all players and collect their names and colors."""
        
        running = True
        clock = pygame.time.Clock()
        
        while running:
            # Draw background
            screen.fill(BG_COLOR)
            
            # Draw title
            title_text = self.large_font.render("DJAMBI - Player Setup", True, (255, 255, 255))
            screen.blit(title_text, (50, 30))
            
            # Stop drawing if setup is complete
            if self.setup_complete:
                break
            
            if self.current_step == "name":
                self._draw_name_input(screen)
            else:  # color selection
                self._draw_color_selection(screen)
            
            pygame.display.update()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    logger.info("Setup cancelled")
                    return None
                
                if self.current_step == "name":
                    self._handle_name_input(event)
                else:
                    self._handle_color_selection(event)
            
            clock.tick(60)
        
        if self.setup_complete:
            return list(zip(self.player_names, self.player_colors))
        return None
    
    def _draw_name_input(self, screen):
        """Draw the name input screen."""
        # Draw current player input field
        instruction_text = self.font.render(
            f"Player {self.current_player_index + 1}, enter your name:",
            True, (200, 200, 200)
        )
        screen.blit(instruction_text, (50, 100))
        
        # Draw input field
        input_rect = pygame.Rect(50, 150, 500, 50)
        pygame.draw.rect(screen, (100, 100, 100), input_rect)
        pygame.draw.rect(screen, (255, 255, 255), input_rect, 2)
        
        # Draw current name
        name_text = self.font.render(self.player_names[self.current_player_index], True, (255, 255, 255))
        screen.blit(name_text, (60, 160))
        
        # Draw instructions
        help_text = self.small_font.render("Press ENTER to confirm, BACKSPACE to delete", True, (150, 150, 150))
        screen.blit(help_text, (50, 220))
        
        # Draw completed players
        y_offset = 300
        completed_text = self.small_font.render("Players entered:", True, (200, 200, 200))
        screen.blit(completed_text, (50, y_offset))
        
        for i in range(self.current_player_index):
            player_info = f"  Player {i + 1}: {self.player_names[i]} ({self.player_colors[i]})"
            player_text = self.small_font.render(player_info, True, (100, 200, 100))
            screen.blit(player_text, (70, y_offset + 30 + i * 25))
    
    def _draw_color_selection(self, screen):
        """Draw the color selection screen."""
        # Ensure index is within bounds
        if self.current_player_index >= len(self.player_names):
            return
        
        instruction_text = self.font.render(
            f"Player {self.current_player_index + 1} ({self.player_names[self.current_player_index]}), select your color:",
            True, (200, 200, 200)
        )
        screen.blit(instruction_text, (50, 100))
        
        # Draw available colors as buttons
        used_colors = [self.player_colors[i] for i in range(self.current_player_index) if self.player_colors[i] is not None]
        available_colors = [c for c in self.available_colors if c not in used_colors]
        
        help_text = self.small_font.render("Use UP/DOWN arrows to select, ENTER to confirm", True, (150, 150, 150))
        screen.blit(help_text, (50, 150))
        
        # Draw color buttons
        y_offset = 200
        for i, color in enumerate(available_colors):
            # Determine button color
            if i == self.current_color_selection:
                button_color = (255, 255, 255)
                text_color = (0, 0, 0)
                highlight = True
            else:
                button_color = (100, 100, 100)
                text_color = (200, 200, 200)
                highlight = False
            
            button_rect = pygame.Rect(50, y_offset + i * 40, 300, 35)
            pygame.draw.rect(screen, button_color, button_rect)
            if highlight:
                pygame.draw.rect(screen, (255, 255, 0), button_rect, 3)
            
            color_text = self.font.render(color.capitalize(), True, text_color)
            screen.blit(color_text, (70, y_offset + i * 40 + 5))
    
    def _handle_name_input(self, event):
        """Handle name input events."""
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Confirm name
                if self.player_names[self.current_player_index].strip():
                    logger.info(f"Player {self.current_player_index + 1} name: {self.player_names[self.current_player_index]}")
                    self.current_step = "color"
                    self.current_color_selection = 0
                else:
                    # Name cannot be empty
                    pass
            
            elif event.key == pygame.K_BACKSPACE:
                # Delete last character
                self.player_names[self.current_player_index] = self.player_names[self.current_player_index][:-1]
            
            else:
                # Add character to name
                if len(self.player_names[self.current_player_index]) < 20:
                    self.player_names[self.current_player_index] += event.unicode
    
    def _handle_color_selection(self, event):
        """Handle color selection events."""
        used_colors = [self.player_colors[i] for i in range(self.current_player_index) if self.player_colors[i] is not None]
        available_colors = [c for c in self.available_colors if c not in used_colors]
        
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_RETURN:
                # Confirm color
                self.player_colors[self.current_player_index] = available_colors[self.current_color_selection]
                logger.info(f"Player {self.current_player_index + 1} color: {self.player_colors[self.current_player_index]}")
                
                self.current_player_index += 1
                if self.current_player_index >= 4:
                    self.setup_complete = True
                else:
                    self.current_step = "name"
                    self.current_color_selection = 0
            
            elif event.key == pygame.K_UP:
                # Move selection up
                self.current_color_selection = (self.current_color_selection - 1) % len(available_colors)
            
            elif event.key == pygame.K_DOWN:
                # Move selection down
                self.current_color_selection = (self.current_color_selection + 1) % len(available_colors)
