
from board.piece import Corpse


class Square:
    
    def __init__(self, row, col, piece = None, is_possible_move = False):
        self.row = row
        self.col = col
        self.piece = piece
        self.is_possible_move = is_possible_move
        
    def has_piece(self): # Check if the square has an object (corpse or piece)
        return self.piece is not None
        
    def has_real_piece(self): # Check if the square has a piece (and not a corpse)
        if self.has_piece():
            return self.piece.__class__ != Corpse
        return False
        
    def has_ennemy_piece(self, piece): # Check if the square has an ennemy piece
        if self.has_real_piece():
            return self.piece.color != piece.color and not self.has_corpse()
        return False
    
    def has_corpse(self): # Check if the square has a corpse
        if self.has_piece():
            return self.piece.__class__ == Corpse
        return False
         
    @staticmethod
    def in_board(*args):
        '''
        Check if the given coordinates are inside the board
        Return True if all arguments are between 0 and 8 included, else False
        '''
        
        for arg in args:
            if arg < 0 or arg > 8:
                return False
        return True