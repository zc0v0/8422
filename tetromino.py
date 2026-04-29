import random
from settings import COLORS, BOARD_WIDTH

SHAPES = [
    [
        [1, 1, 1, 1]
    ],
    [
        [1, 1],
        [1, 1]
    ],
    [
        [0, 1, 0],
        [1, 1, 1]
    ],
    [
        [0, 1, 1],
        [1, 1, 0]
    ],
    [
        [1, 1, 0],
        [0, 1, 1]
    ],
    [
        [1, 0, 0],
        [1, 1, 1]
    ],
    [
        [0, 0, 1],
        [1, 1, 1]
    ]
]


class Tetromino:
    def __init__(self, shape_index=None):
        if shape_index is None:
            self.shape_index = random.randint(0, len(SHAPES) - 1)
        else:
            self.shape_index = shape_index
        
        self.shape = SHAPES[self.shape_index]
        self.color = COLORS[self.shape_index]
        self.x = BOARD_WIDTH // 2 - len(self.shape[0]) // 2
        self.y = 0
    
    def rotate(self):
        rotated = list(zip(*self.shape[::-1]))
        rotated = [list(row) for row in rotated]
        return rotated
    
    def rotate_clockwise(self):
        self.shape = self.rotate()
    
    def get_rotated_shape(self):
        return self.rotate()
    
    def get_blocks(self):
        blocks = []
        for row_idx, row in enumerate(self.shape):
            for col_idx, cell in enumerate(row):
                if cell == 1:
                    blocks.append((self.x + col_idx, self.y + row_idx))
        return blocks
    
    def get_width(self):
        return len(self.shape[0])
    
    def get_height(self):
        return len(self.shape)
