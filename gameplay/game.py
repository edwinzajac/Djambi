import copy
import pygame
import logging

from config.const import *
from board.board import Board
from .dragger import Dragger
from .player import Player

logger = logging.getLogger(__name__)

class Game:

    def __init__(self, player_data=None):
        if player_data is None:
            # Default players if none provided
            player1 = Player("Player 1", "Purple", 0)
            player2 = Player("Player 2", "Red", 1)
            player3 = Player("Player 3", "Yellow", 2)
            player4 = Player("Player 4", "Blue", 3)
            player_list = [player1, player2, player3, player4]
        else:
            # Create players from setup data
            player_list = []
            for i, (name, color) in enumerate(player_data):
                player_list.append(Player(name, color, i))
        
        self.board = Board(player_list)
        self.dragger = Dragger()
        # Track current player index for turn management
        self.current_player_index = 0
        logger.info(f"Current player: {self.current_player}")
    
        logger.info(f"Game Created")
        
        # Font for displaying turn info
        pygame.font.init()
        self.font = pygame.font.SysFont('monospace', 20, bold=True)
        self.small_font = pygame.font.SysFont('monospace', 14)
        self.messages = []
        self.end_turn_rect = None
        
        # History for undo
        self.history = []

        self.log_message(f"Turn: {self.current_player.name}")

    @property
    def current_player(self):
        return self.board.player_list[self.current_player_index]

    def next_player(self):
        """Advance to the next player in the player_list."""
        self.current_player_index = (self.current_player_index + 1) % len(self.board.player_list)
        logger.info(f"Next player: {self.current_player}")

    def can_play_color(self, color):
        """Return True if the given color matches the current player's color."""
        return color == self.current_player.color

    def can_end_turn(self):
        """Return True if the current turn can be ended."""
        return self.board.first_phase

    def end_turn(self):
        """End the current player's turn if allowed."""
        if not self.can_end_turn():
            self.log_message("Finish action before ending turn")
            return False

        self.next_player()
        self.log_message(f"Turn: {self.current_player.name}")
        return True

   
    def show_bg(self, surface):
        '''
            Show the background, including all the squares and the trone      
        '''
        
        ## Drawing squares
        for row in range(ROWS):
            for col in range(COLS):
                if (row + col) % 2 == 0:
                    color = PRIMARY_CHECKERBOARD_COLOR 
                else:
                    color = SECONDARY_CHECKERBOARD_COLOR 
                    
                if self.board.current_square_coord is not None and self.board.current_square_coord == (row,col): # on surligne la case cliquée        
                    color = (255,160,160)
                
                rect = ( col*SQSIZE + MARGIN//2 , row * SQSIZE + MARGIN//2 , SQSIZE, SQSIZE )
                pygame.draw.rect(surface, color, rect)
                
                
        ## Drawing trone
        path_trone = "./assets/images/bg/Trone.png"
        img = pygame.image.load(path_trone)
        img = pygame.transform.smoothscale(img,(1.2*SQSIZE,1.2*SQSIZE))
        img_center = HEIGHT//2 + MARGIN//2, WIDTH//2 + MARGIN//2 
        img_rect = img.get_rect(center = img_center)
        surface.blit(img,img_rect)
               

    def show_pieces(self, surface):
        '''
            Showing pieces on the board after having loaded the textures of the pieces from images
        '''
        
        dragged_piece = None
        
        for row in range(ROWS):
            for col in range(COLS):
                
                if self.board.squares[row][col].has_piece():
                    
                    piece = self.board.squares[row][col].piece
                    
                    if piece is not self.dragger.piece:
                        
                        img = pygame.image.load(piece.texture)
                        img = pygame.transform.smoothscale(img, (SQSIZE,SQSIZE))
                        img_center = col * SQSIZE + SQSIZE//2 + MARGIN//2, row * SQSIZE + SQSIZE//2 + MARGIN//2
                        piece.texture_rect = img.get_rect(center = img_center)
                        surface.blit(img, piece.texture_rect)
                    
                    else:
                        
                        # We draw this piece only in the end
                        dragged_piece = piece
                   
        if dragged_piece is not None:   
            img = pygame.image.load(dragged_piece.texture)
            img = pygame.transform.smoothscale(img, (SQSIZE,SQSIZE))
            
            # Clamp mouse position to keep piece visible within the window
            clamped_x = max(0, min(self.dragger.mouseX, WIDTH + MARGIN + 200))
            clamped_y = max(0, min(self.dragger.mouseY, HEIGHT + MARGIN))
            
            img_center = clamped_x, clamped_y
            dragged_piece.texture_rect = img.get_rect(center = img_center)
            surface.blit(img, dragged_piece.texture_rect)
    
    def show_moves(self,surface):
        '''
            Show possible moves thanks to Square's attribute "is_possible_move"
        '''
        for row in range(ROWS):
            for col in range(COLS):
                square = self.board.squares[row][col]
                if square.is_possible_move:
                    color = POSSIBLE_MOVE_COLOR 
                    circle_center = col * SQSIZE + SQSIZE//2 + MARGIN//2, row * SQSIZE + SQSIZE//2 + MARGIN//2
                    pygame.draw.circle(surface, color, circle_center, SQSIZE//10)

    def log_message(self, message):
        """Add a message to the game log."""
        self.messages.append(message)
        if len(self.messages) > 15:  # Keep last 15 messages
            self.messages.pop(0)

    def draw_sidebar(self, surface):
        """Draw the sidebar with game info and logs."""
        # Sidebar background
        sidebar_rect = (WIDTH + MARGIN, 0, SIDEBAR_WIDTH, HEIGHT + MARGIN)
        pygame.draw.rect(surface, (40, 40, 40), sidebar_rect)
        
        # Turn Info
        turn_text = f"Turn: {self.current_player.name}"
        color_text = f"Color: {self.current_player.color}"
        phase_text = "Phase: Move" if self.board.first_phase else "Phase: Action"
        
        turn_surface = self.font.render(turn_text, True, (255, 255, 255))
        color_surface = self.font.render(color_text, True, (255, 255, 255))
        phase_surface = self.small_font.render(phase_text, True, (200, 200, 200))
        
        surface.blit(turn_surface, (WIDTH + MARGIN + 10, 20))
        surface.blit(color_surface, (WIDTH + MARGIN + 10, 50))
        surface.blit(phase_surface, (WIDTH + MARGIN + 10, 75))
        
        # Undo Instruction
        undo_text = "Press Z to Undo"
        undo_surface = self.small_font.render(undo_text, True, (150, 150, 150))
        surface.blit(undo_surface, (WIDTH + MARGIN + 10, 100))

        if not self.can_end_turn():
            hint_surface = self.small_font.render("Finish action to end turn", True, (160, 160, 160))
            surface.blit(hint_surface, (WIDTH + MARGIN + 10, 120))

        # End Turn button
        button_width = SIDEBAR_WIDTH - 20
        button_height = 40
        button_x = WIDTH + MARGIN + 10
        button_y = HEIGHT + MARGIN - button_height - 20
        self.end_turn_rect = pygame.Rect(button_x, button_y, button_width, button_height)

        if self.can_end_turn():
            button_color = (70, 160, 90)
            text_color = (255, 255, 255)
        else:
            button_color = (90, 90, 90)
            text_color = (170, 170, 170)

        pygame.draw.rect(surface, button_color, self.end_turn_rect, border_radius=6)
        end_turn_text = self.font.render("End Turn", True, text_color)
        text_rect = end_turn_text.get_rect(center=self.end_turn_rect.center)
        surface.blit(end_turn_text, text_rect)

        # Logs
        y_offset = 120
        log_title = self.font.render("Game Log:", True, (200, 200, 200))
        surface.blit(log_title, (WIDTH + MARGIN + 10, y_offset))
        y_offset += 30
        
        for msg in self.messages[-15:]:
            msg_surface = self.small_font.render(msg, True, (180, 180, 180))
            surface.blit(msg_surface, (WIDTH + MARGIN + 10, y_offset))
            y_offset += 20

    def save_snapshot(self):
        """Save the current game state to history."""
        snapshot = {
            'board': copy.deepcopy(self.board),
            'current_player_index': self.current_player_index
        }
        self.history.append(snapshot)
        
        #Limit history to 50 moves
        if len(self.history) > 50:
            self.history.pop(0)
        logger.debug("Game state saved.")

    def undo(self):
        """Restore the previous game state."""
        if not self.history:
            self.log_message("Nothing to undo!")
            return

        snapshot = self.history.pop()
        self.board = snapshot['board']
        self.current_player_index = snapshot['current_player_index']
        
        # We need to make sure the dragger doesn't hold a reference to a piece from the old board
        self.dragger.piece = None
        self.dragger.dragging = False
        
        self.log_message("Undo performed.")
        logger.info("Undo performed.")
