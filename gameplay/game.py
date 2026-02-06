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
        
        # History for undo
        self.history = []

    @property
    def current_player(self):
        return self.board.player_list[self.current_player_index]

    def next_player(self):
        """Advance to the next player, handling double turn if needed."""
        board = self.board
        # If double turn is pending and current player matches, do not advance
        if board.double_turn_pending and self.current_player.color == board.double_turn_color:
            board.double_turn_pending = False
            self.log_message(f"Double turn for {self.current_player.name}!")
            logger.info(f"Double turn for {self.current_player}")
            return
        self.current_player_index = (self.current_player_index + 1) % len(self.board.player_list)
        logger.info(f"Next player: {self.current_player}")

    def can_play_color(self, color):
        """Return True if the given color matches the current player's color."""
        return color == self.current_player.color

   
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
        y = 20
        turn_surface = self.font.render(turn_text, True, (255, 255, 255))
        color_surface = self.font.render(color_text, True, (255, 255, 255))
        surface.blit(turn_surface, (WIDTH + MARGIN + 10, y))
        y += 30
        surface.blit(color_surface, (WIDTH + MARGIN + 10, y))
        y += 30
        # Double turn indicator
        if self.board.double_turn_pending and self.current_player.color == self.board.double_turn_color:
            double_surface = self.font.render("Double tour !", True, (255, 215, 0))
            surface.blit(double_surface, (WIDTH + MARGIN + 10, y))
            y += 30
        
        # Undo Instruction
        undo_text = "Press Z to Undo"
        undo_surface = self.small_font.render(undo_text, True, (150, 150, 150))
        surface.blit(undo_surface, (WIDTH + MARGIN + 10, 80))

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
