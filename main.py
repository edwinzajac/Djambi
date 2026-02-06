import pygame
import time
import logging
import numpy as np

from config.const import *
from gameplay.game import Game
from gameplay.setup import PlayerSetup

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

class Main:

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WIDTH+MARGIN+SIDEBAR_WIDTH, HEIGHT+MARGIN))
        self.screen.fill(BG_COLOR)
        pygame.display.set_caption('DJAMBIIIIITITOO')
        
        # Setup players
        setup = PlayerSetup()
        player_data = setup.get_player_input(self.screen)
        
        if player_data is None:
            logger.info("Player setup cancelled")
            quit()
        
        self.game = Game(player_data)

    def mainloop(self):
        
        running = True
        
        # For keeping the same framerate
        clock = pygame.time.Clock()
        
        game = self.game
        board = self.game.board
        screen = self.screen
        dragger = self.game.dragger
        
        
        while running:
            
            game.show_bg(screen)
            
            game.show_pieces(screen)
            
            game.show_moves(screen)

            game.draw_sidebar(screen)
            
            for event in pygame.event.get():
                
                # Quit the gamme
                if event.type == pygame.QUIT:
                    logger.info("End of Game")
                    running = False
                    break
                
                # Key press
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_z:
                        game.undo()
                        # Need to update local board reference if undo changed the board object
                        board = game.board
                        # Also reset dragger just in case
                        dragger = game.dragger

                # click
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    logger.info("EVENT: MOUSEBUTTONDOWN")
                    dragger.update_mouse(event.pos)
                    
                    clicked_row = (dragger.mouseY-MARGIN//2)//SQSIZE
                    clicked_col = (dragger.mouseX-MARGIN//2)//SQSIZE
                    
                    # Check if click is inside the board
                    if not (0 <= clicked_row < ROWS and 0 <= clicked_col < COLS):
                        logger.info("Click outside board")
                        continue
                                 
                    # Color the square and select the square
                    board.current_square_coord = (clicked_row,clicked_col)    
                    
                    square_has_piece = board.squares[clicked_row][clicked_col].has_real_piece()
                    has_clicked_piece = board.clicked_piece is not None
                    is_dragging_a_piece = dragger.dragging
                    current_player = game.current_player
                    # Helper to check whether a piece belongs to current player
                    def is_current_player_piece(p):
                        return p is not None and getattr(p, 'color', None) == current_player.color
                    def is_bonus_piece(p):
                        return not board.bonus_move_active or p is board.bonus_move_piece
                    
                    # Either it is a piece and no piece has been clicked just before
                    if square_has_piece and not has_clicked_piece:
                        piece = board.squares[clicked_row][clicked_col].piece
                        # Only allow selecting your own pieces
                        if not is_current_player_piece(piece):
                            logger.info(f"Ignored click on {piece} - not current player's piece ({current_player.color})")
                            game.log_message(f"Wait for {current_player.color} turn")
                        elif not is_bonus_piece(piece):
                            game.log_message("Bonus move: move the capturing piece")
                        else:
                            logger.info(f"Piece clicked: {piece} in main loop, condition 1")
                            dragger.save_initial(event.pos)
                            dragger.drag_piece(piece)
                            board.get_possible_moves(piece, clicked_row, clicked_col)
                            board.clicked_piece = piece
                    
                    # Either it is a piece and a piece has been clicked just before
                    elif square_has_piece and has_clicked_piece:
                        # Check if clicking on the already-selected piece (allows re-dragging)
                        if board.clicked_piece == board.squares[clicked_row][clicked_col].piece:
                            logger.info(f"Re-dragging already selected piece")
                            dragger.save_initial(event.pos)
                            dragger.drag_piece(board.clicked_piece)
                        # Otherwise, attempt to use the previously selected piece to move/capture
                        # Only allow if the clicked (selected) piece belongs to current player
                        elif not is_current_player_piece(board.clicked_piece):
                            logger.info(f"Ignored move attempt - selected piece {board.clicked_piece} is not current player's piece ({current_player.color})")
                            game.log_message(f"Wait for {current_player.color} turn")
                        else:
                            piece = board.squares[clicked_row][clicked_col].piece
                            if not is_bonus_piece(piece):
                                game.log_message("Bonus move: move the capturing piece")
                                continue
                            logger.info(f"Piece clicked: {piece} in main loop, condition 2")
                            # Only proceed if target is a valid possible move
                            if board.squares[clicked_row][clicked_col].is_possible_move:
                                game.save_snapshot()
                                board.move_piece(board.clicked_piece, clicked_row, clicked_col)
                                if board.bonus_move_just_granted:
                                    game.log_message("Bonus move: move the capturing piece")
                                    board.bonus_move_just_granted = False
                                # If after the move we are back to first phase, the turn ended -> next player
                                if board.first_phase and not board.bonus_move_active:
                                    game.next_player()
                                    game.log_message(f"Turn: {game.current_player.name}")
                            else:
                                logger.debug(f"Target ({clicked_row},{clicked_col}) not a possible move for {board.clicked_piece}")
                                game.log_message("Invalid move")

                            board.clicked_piece = None
                            board.reinitialise_moves()
                    
                    elif not square_has_piece and has_clicked_piece: # It is not a piece and a piece is being dragged
                        # Only allow if the selected piece belongs to the current player
                        if not is_current_player_piece(board.clicked_piece):
                            logger.info(f"Ignored move to empty square - selected piece {board.clicked_piece} is not current player's piece ({current_player.color})")
                            # Reset selection
                            board.clicked_piece = None
                        else:
                            logger.info("No piece clicked in main loop, condition 3")
                            # Only proceed if target is a valid possible move
                            if board.squares[clicked_row][clicked_col].is_possible_move:
                                game.save_snapshot()
                                board.move_piece(board.clicked_piece, clicked_row, clicked_col)
                                if board.bonus_move_just_granted:
                                    game.log_message("Bonus move: move the capturing piece")
                                    board.bonus_move_just_granted = False
                                # If after the move we are back to first phase, the turn ended -> next player
                                if board.first_phase and not board.bonus_move_active:
                                    game.next_player()
                                    game.log_message(f"Turn: {game.current_player.name}")
                            else:
                                logger.debug(f"Target ({clicked_row},{clicked_col}) not a possible move for {board.clicked_piece}")
                                game.log_message("Invalid move")

                            board.clicked_piece = None

                        board.reinitialise_moves()
                        
                    else: # It is not a piece and no piece is being dragged
                        
                        logger.info("No piece clicked in main loop, condition 4")  
                        
                        board.clicked_piece = None

                        board.reinitialise_moves()

                # click release
                elif event.type == pygame.MOUSEBUTTONUP:
                    
                    logger.info(f"EVENT: MOUSEBUTTONUP")
                    
                    if dragger.dragging:
                        # Calculate release position
                        dragger.update_mouse(event.pos)
                        released_row = (dragger.mouseY-MARGIN//2)//SQSIZE
                        released_col = (dragger.mouseX-MARGIN//2)//SQSIZE
                        
                        # Check if release is inside board
                        if 0 <= released_row < ROWS and 0 <= released_col < COLS:
                            if board.clicked_piece and board.squares[released_row][released_col].is_possible_move:
                                game.save_snapshot()
                                board.move_piece(board.clicked_piece, released_row, released_col)
                                if board.bonus_move_just_granted:
                                    game.log_message("Bonus move: move the capturing piece")
                                    board.bonus_move_just_granted = False
                                if board.first_phase and not board.bonus_move_active:
                                    game.next_player()
                                    game.log_message(f"Turn: {game.current_player.name}")
                                # After move completes, clear the selection and possible moves
                                board.clicked_piece = None
                                board.reinitialise_moves()
                        
                        dragger.undrag_piece()
                        # Only clear moves if no piece is selected (i.e., didn't make a move)
                        # If a move was made, clicked_piece is already None above
                        # If a move wasn't made, keep the piece selected and moves visible
     
                # Mouse motion
                elif event.type == pygame.MOUSEMOTION:
                    
                    if dragger.dragging:
                        dragger.update_mouse(event.pos)
                        # Piece position is updated continuously and clamped in update_blit
                        
                else:
                    pass
                    #print(pygame.event.event_name(event.type))
            
            pygame.display.update()
            clock.tick(60)  # Keep it to 60 FPS
            #print(clock.get_fps())
            

main = Main()
main.mainloop()


##############################################################################################################

### TODO :

# - Améliorer l'interface graphique (boutons, menus, etc) et ajouter le game log
# - Adapter le drag (ou alors l'enlever? - bug quand on drag hors de la fenêtre)
# - Un système de tour par tour (avec un bouton "Fin de tour")
# - Bonus de l'héritier et possibilité de le manger avec des pièces autres que le militant (+ coup supplémentaire pour la pièce pour quitter éventuellement la place centrale)
# - Gérer la présence de cadavres sur le throne.
#- Test de victoire en fonction des cadavres + création de l'attribut zombie -> cf (https://fr.wikipedia.org/wiki/Djambi -> But du jeu / Mort par encerclement)
# - Changement des couleurs des pièces quand l'héritier est mort
# - Fonctionnalité IA
# - Faire l'adaptation à 2, 3, 5 et 6 joueurs
# - Ajouter des sons ?
# - Sur serveur


