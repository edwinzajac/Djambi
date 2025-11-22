import pygame
import logging

from config.const import *

logger = logging.getLogger(__name__)

class PlayerSetup:
    """Handle player name input before game starts."""
    
    def __init__(self):
        self.players_colors = ["Purple", "Red", "Yellow", "Blue"]
        self.player_names = ["", "", "", ""]
        self.current_player_index = 0
        self.setup_complete = False
        
        # Fonts
        self.large_font = pygame.font.SysFont('monospace', 32, bold=True)
        self.font = pygame.font.SysFont('monospace', 24)
        self.small_font = pygame.font.SysFont('monospace', 16)
        
    def get_player_input(self, screen):
        """Show input screen for all players and collect their names."""
        
        running = True
        clock = pygame.time.Clock()
        
        while running:
            # Draw background
            screen.fill(BG_COLOR)
            
            # Draw title
            title_text = self.large_font.render("DJAMBI - Player Setup", True, (255, 255, 255))
            screen.blit(title_text, (50, 30))
            
            # Draw current player input field
            instruction_text = self.font.render(
                f"Player {self.current_player_index + 1} ({self.players_colors[self.current_player_index]}), enter your name:",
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
                player_info = f"  Player {i + 1} ({self.players_colors[i]}): {self.player_names[i]}"
                player_text = self.small_font.render(player_info, True, (100, 200, 100))
                screen.blit(player_text, (70, y_offset + 30 + i * 25))
            
            pygame.display.update()
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    logger.info("Setup cancelled")
                    return None
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_RETURN:
                        # Confirm name
                        if self.player_names[self.current_player_index].strip():
                            logger.info(f"Player {self.current_player_index + 1} name: {self.player_names[self.current_player_index]}")
                            self.current_player_index += 1
                            
                            if self.current_player_index >= 4:
                                self.setup_complete = True
                                running = False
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
            
            clock.tick(60)
        
        if self.setup_complete:
            return list(zip(self.player_names, self.players_colors))
        return None
