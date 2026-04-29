import pygame
import sys
from settings import (
    SCREEN_WIDTH, SCREEN_HEIGHT, BLOCK_SIZE, BOARD_OFFSET_X, BOARD_OFFSET_Y,
    PREVIEW_OFFSET_X, PREVIEW_OFFSET_Y, PREVIEW_BLOCK_SIZE,
    WHITE, BLACK, GRAY, DARK_GRAY, LIGHT_GRAY, RED,
    FPS, INITIAL_SPEED, SPEED_INCREASE, MIN_SPEED,
    SCORE_SINGLE, SCORE_DOUBLE, SCORE_TRIPLE, SCORE_TETRIS,
    SCORE_SOFT_DROP, SCORE_HARD_DROP, LEVEL_UP_SCORE
)
from tetromino import Tetromino
from board import Board


class Game:
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("俄罗斯方块")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.large_font = pygame.font.Font(None, 72)
        
        self.board = Board()
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()
        
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        
        self.fall_time = 0
        self.fall_speed = INITIAL_SPEED
        
        self.game_over = False
        self.paused = False
    
    def handle_input(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.MOUSEWHEEL:
                continue
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                continue
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_p:
                    self.paused = not self.paused
                    continue
                
                if self.game_over:
                    if event.key == pygame.K_SPACE:
                        self.reset_game()
                    continue
                
                if self.paused:
                    continue
                
                if event.key == pygame.K_LEFT:
                    if self.board.is_valid_position(self.current_piece, -1, 0):
                        self.current_piece.x -= 1
                
                elif event.key == pygame.K_RIGHT:
                    if self.board.is_valid_position(self.current_piece, 1, 0):
                        self.current_piece.x += 1
                
                elif event.key == pygame.K_DOWN:
                    if self.board.is_valid_position(self.current_piece, 0, 1):
                        self.current_piece.y += 1
                        self.score += SCORE_SOFT_DROP
                
                elif event.key == pygame.K_UP:
                    rotated_shape = self.current_piece.get_rotated_shape()
                    if self.board.is_valid_shape_position(rotated_shape, self.current_piece.x, self.current_piece.y):
                        self.current_piece.rotate_clockwise()
                
                elif event.key == pygame.K_SPACE:
                    self.hard_drop()
    
    def hard_drop(self):
        drop_distance = 0
        while self.board.is_valid_position(self.current_piece, 0, 1):
            self.current_piece.y += 1
            drop_distance += 1
        
        self.score += drop_distance * SCORE_HARD_DROP
        self.lock_piece()
    
    def lock_piece(self):
        self.board.lock_tetromino(self.current_piece)
        
        lines = self.board.check_lines()
        if lines:
            num_lines = len(lines)
            self.board.clear_lines(lines)
            self.lines_cleared += num_lines
            
            if num_lines == 1:
                self.score += SCORE_SINGLE
            elif num_lines == 2:
                self.score += SCORE_DOUBLE
            elif num_lines == 3:
                self.score += SCORE_TRIPLE
            elif num_lines == 4:
                self.score += SCORE_TETRIS
            
            new_level = (self.lines_cleared // 10) + 1
            if new_level > self.level:
                self.level = new_level
                self.fall_speed = max(MIN_SPEED, INITIAL_SPEED - (self.level - 1) * SPEED_INCREASE)
        
        self.current_piece = self.next_piece
        self.next_piece = Tetromino()
        
        if not self.board.is_valid_position(self.current_piece):
            self.game_over = True
    
    def update(self):
        if self.game_over or self.paused:
            return
        
        self.fall_time += self.clock.get_rawtime()
        
        if self.fall_time / 1000 >= self.fall_speed:
            if self.board.is_valid_position(self.current_piece, 0, 1):
                self.current_piece.y += 1
            else:
                self.lock_piece()
            
            self.fall_time = 0
    
    def draw_block(self, surface, x, y, color, size=BLOCK_SIZE):
        pygame.draw.rect(surface, color, (x, y, size, size))
        pygame.draw.rect(surface, LIGHT_GRAY, (x, y, size, size), 2)
        pygame.draw.rect(surface, DARK_GRAY, (x + 2, y + 2, size - 4, size - 4), 1)
    
    def draw_board(self):
        for row in range(self.board.height):
            for col in range(self.board.width):
                x = BOARD_OFFSET_X + col * BLOCK_SIZE
                y = BOARD_OFFSET_Y + row * BLOCK_SIZE
                pygame.draw.rect(self.screen, DARK_GRAY, (x, y, BLOCK_SIZE, BLOCK_SIZE), 1)
                
                color = self.board.get_cell_color(row, col)
                if color:
                    self.draw_block(self.screen, x, y, color)
        
        if not self.game_over:
            blocks = self.current_piece.get_blocks()
            for x, y in blocks:
                if y >= 0:
                    screen_x = BOARD_OFFSET_X + x * BLOCK_SIZE
                    screen_y = BOARD_OFFSET_Y + y * BLOCK_SIZE
                    self.draw_block(self.screen, screen_x, screen_y, self.current_piece.color)
    
    def draw_next_piece(self):
        preview_title = self.font.render("NEXT", True, WHITE)
        self.screen.blit(preview_title, (PREVIEW_OFFSET_X, PREVIEW_OFFSET_Y - 30))
        
        preview_width = len(self.next_piece.shape[0])
        preview_height = len(self.next_piece.shape)
        preview_x = PREVIEW_OFFSET_X + (100 - preview_width * PREVIEW_BLOCK_SIZE) // 2
        preview_y = PREVIEW_OFFSET_Y + (80 - preview_height * PREVIEW_BLOCK_SIZE) // 2
        
        for row_idx, row in enumerate(self.next_piece.shape):
            for col_idx, cell in enumerate(row):
                if cell == 1:
                    x = preview_x + col_idx * PREVIEW_BLOCK_SIZE
                    y = preview_y + row_idx * PREVIEW_BLOCK_SIZE
                    self.draw_block(self.screen, x, y, self.next_piece.color, PREVIEW_BLOCK_SIZE)
    
    def draw_info(self):
        info_x = PREVIEW_OFFSET_X
        
        score_text = self.font.render(f"SCORE", True, WHITE)
        score_value = self.font.render(f"{self.score}", True, WHITE)
        self.screen.blit(score_text, (info_x, 200))
        self.screen.blit(score_value, (info_x, 230))
        
        level_text = self.font.render(f"LEVEL", True, WHITE)
        level_value = self.font.render(f"{self.level}", True, WHITE)
        self.screen.blit(level_text, (info_x, 290))
        self.screen.blit(level_value, (info_x, 320))
        
        lines_text = self.font.render(f"LINES", True, WHITE)
        lines_value = self.font.render(f"{self.lines_cleared}", True, WHITE)
        self.screen.blit(lines_text, (info_x, 380))
        self.screen.blit(lines_value, (info_x, 410))
    
    def draw_game_over(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        game_over_text = self.large_font.render("GAME OVER", True, RED)
        text_rect = game_over_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 50))
        self.screen.blit(game_over_text, text_rect)
        
        score_text = self.font.render(f"Final Score: {self.score}", True, WHITE)
        score_rect = score_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20))
        self.screen.blit(score_text, score_rect)
        
        restart_text = self.font.render("Press SPACE to restart", True, GRAY)
        restart_rect = restart_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80))
        self.screen.blit(restart_text, restart_rect)
    
    def draw_paused(self):
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.fill(BLACK)
        overlay.set_alpha(180)
        self.screen.blit(overlay, (0, 0))
        
        paused_text = self.large_font.render("PAUSED", True, WHITE)
        text_rect = paused_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))
        self.screen.blit(paused_text, text_rect)
        
        resume_text = self.font.render("Press P to resume", True, GRAY)
        resume_rect = resume_text.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 60))
        self.screen.blit(resume_text, resume_rect)
    
    def reset_game(self):
        self.board.reset()
        self.current_piece = Tetromino()
        self.next_piece = Tetromino()
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.fall_time = 0
        self.fall_speed = INITIAL_SPEED
        self.game_over = False
        self.paused = False
    
    def draw(self):
        self.screen.fill(BLACK)
        
        border_rect = (
            BOARD_OFFSET_X - 5,
            BOARD_OFFSET_Y - 5,
            self.board.width * BLOCK_SIZE + 10,
            self.board.height * BLOCK_SIZE + 10
        )
        pygame.draw.rect(self.screen, GRAY, border_rect, 3)
        
        self.draw_board()
        self.draw_next_piece()
        self.draw_info()
        
        if self.paused:
            self.draw_paused()
        
        if self.game_over:
            self.draw_game_over()
        
        pygame.display.update()
    
    def run(self):
        while True:
            self.handle_input()
            self.update()
            self.draw()
            self.clock.tick(FPS)


if __name__ == "__main__":
    game = Game()
    game.run()
