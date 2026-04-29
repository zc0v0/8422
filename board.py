from settings import BOARD_WIDTH, BOARD_HEIGHT, COLORS


class Board:
    def __init__(self):
        self.width = BOARD_WIDTH
        self.height = BOARD_HEIGHT
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
    
    def is_valid_position(self, tetromino, offset_x=0, offset_y=0):
        blocks = tetromino.get_blocks()
        for x, y in blocks:
            new_x = x + offset_x
            new_y = y + offset_y
            
            if new_x < 0 or new_x >= self.width:
                return False
            
            if new_y >= self.height:
                return False
            
            if new_y >= 0 and self.grid[new_y][new_x] != 0:
                return False
        
        return True
    
    def is_valid_shape_position(self, shape, x, y):
        for row_idx, row in enumerate(shape):
            for col_idx, cell in enumerate(row):
                if cell == 1:
                    new_x = x + col_idx
                    new_y = y + row_idx
                    
                    if new_x < 0 or new_x >= self.width:
                        return False
                    
                    if new_y >= self.height:
                        return False
                    
                    if new_y >= 0 and self.grid[new_y][new_x] != 0:
                        return False
        
        return True
    
    def lock_tetromino(self, tetromino):
        blocks = tetromino.get_blocks()
        for x, y in blocks:
            if y >= 0:
                self.grid[y][x] = tetromino.shape_index + 1
    
    def check_lines(self):
        lines_to_clear = []
        for row_idx, row in enumerate(self.grid):
            if all(cell != 0 for cell in row):
                lines_to_clear.append(row_idx)
        
        return lines_to_clear
    
    def clear_lines(self, lines):
        for line in lines:
            del self.grid[line]
            self.grid.insert(0, [0 for _ in range(self.width)])
        
        return len(lines)
    
    def get_cell_color(self, row, col):
        cell_value = self.grid[row][col]
        if cell_value == 0:
            return None
        return COLORS[cell_value - 1]
    
    def get_ghost_y(self, tetromino):
        ghost_y = tetromino.y
        while self.is_valid_position(tetromino, 0, ghost_y - tetromino.y + 1):
            ghost_y += 1
        return ghost_y
    
    def reset(self):
        self.grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
