import pygame
import sys
import random
import time
from typing import List, Tuple, Optional

# Initialize Pygame
pygame.init()

# Constants
BOARD_SIZE = 5
DOT_SIZE = 20
DOT_SPACING = 80
BOARD_MARGIN = 50
WINDOW_WIDTH = BOARD_MARGIN * 2 + (BOARD_SIZE - 1) * DOT_SPACING
WINDOW_HEIGHT = BOARD_MARGIN * 2 + (BOARD_SIZE - 1) * DOT_SPACING + 100

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GRAY = (128, 128, 128)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)

class KNEKTGame:
    def __init__(self):
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("KNEKT Game")
        self.clock = pygame.time.Clock()
        
        # Game state
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.lines = []  # List of (start_pos, end_pos, player) tuples
        self.current_player = 1  # Player 1 starts
        self.game_over = False
        self.winner = None
        self.vs_computer = False
        self.game_mode_selected = False
        self.computer_move_timer = 0
        self.computer_move_delay = 1000  # 1 second delay
        
        # Font for text
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
    def get_dot_position(self, row: int, col: int) -> Tuple[int, int]:
        """Convert board coordinates to screen coordinates"""
        x = BOARD_MARGIN + col * DOT_SPACING
        y = BOARD_MARGIN + row * DOT_SPACING
        return (x, y)
    
    def get_board_coordinates(self, screen_x: int, screen_y: int) -> Optional[Tuple[int, int]]:
        """Convert screen coordinates to board coordinates"""
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                dot_x, dot_y = self.get_dot_position(row, col)
                distance = ((screen_x - dot_x) ** 2 + (screen_y - dot_y) ** 2) ** 0.5
                if distance <= DOT_SIZE:
                    return (row, col)
        return None
    
    def is_adjacent(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> bool:
        """Check if two positions are adjacent (including diagonally)"""
        row1, col1 = pos1
        row2, col2 = pos2
        
        # Check if positions are within board bounds
        if not (0 <= row1 < BOARD_SIZE and 0 <= col1 < BOARD_SIZE and
                0 <= row2 < BOARD_SIZE and 0 <= col2 < BOARD_SIZE):
            return False
        
        # Check if positions are adjacent (including diagonally)
        row_diff = abs(row1 - row2)
        col_diff = abs(col1 - col2)
        
        return (row_diff <= 1 and col_diff <= 1) and not (row_diff == 0 and col_diff == 0)
    
    def line_exists(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> bool:
        """Check if a line already exists between two positions"""
        for line in self.lines:
            start, end, _ = line
            if ((start == pos1 and end == pos2) or 
                (start == pos2 and end == pos1)):
                return True
        return False
    
    def add_line(self, pos1: Tuple[int, int], pos2: Tuple[int, int]) -> bool:
        """Add a line between two positions if valid"""
        if not pos1 or not pos2:
            return False
        
        if not self.is_adjacent(pos1, pos2):
            return False
        
        if self.line_exists(pos1, pos2):
            return False
        
        self.lines.append((pos1, pos2, self.current_player))
        return True
    
    def check_four_in_line(self) -> bool:
        """Check if current player has 4 lines in a straight line"""
        player_lines = [line for line in self.lines if line and len(line) == 3 and line[2] == self.current_player]
        
        if len(player_lines) < 4:
            return False
        
        # Get all positions connected by player's lines
        positions = set()
        for line in player_lines:
            positions.add(line[0])
            positions.add(line[1])
        
        # Check all possible straight lines of length 4
        directions = [
            (0, 1),   # horizontal
            (1, 0),   # vertical
            (1, 1),   # diagonal \
            (1, -1)   # diagonal /
        ]
        
        for direction in directions:
            dx, dy = direction
            for pos in positions:
                # Check if there's a sequence of 4 consecutive lines starting from this position
                if self.check_consecutive_lines(pos, direction, player_lines, 4):
                    return True
        
        return False
    
    def check_consecutive_lines(self, start_pos: Tuple[int, int], direction: Tuple[int, int], 
                               player_lines: List, target_count: int) -> bool:
        """Check if there are consecutive lines in a direction"""
        dx, dy = direction
        current_pos = start_pos
        consecutive_count = 0
        
        # Check in positive direction
        for _ in range(target_count):
            next_pos = (current_pos[0] + dx, current_pos[1] + dy)
            
            # Check if there's a line between current_pos and next_pos
            if self.has_line_between(current_pos, next_pos, player_lines):
                consecutive_count += 1
                current_pos = next_pos
            else:
                break
        
        return consecutive_count >= target_count
    
    def has_line_between(self, pos1: Tuple[int, int], pos2: Tuple[int, int], 
                        player_lines: List) -> bool:
        """Check if there's a line between two positions in the given lines"""
        for line in player_lines:
            start, end, _ = line
            if ((start == pos1 and end == pos2) or 
                (start == pos2 and end == pos1)):
                return True
        return False
    
    def check_square_or_rectangle(self) -> bool:
        """Check if current player has formed a square or rectangle"""
        player_lines = [line for line in self.lines if line and len(line) == 3 and line[2] == self.current_player]
        
        if len(player_lines) < 4:
            return False
        
        # Get all positions connected by player's lines
        positions = set()
        for line in player_lines:
            positions.add(line[0])
            positions.add(line[1])
        
        # Check for squares/rectangles - need exactly 4 points with 4 lines between them
        pos_list = list(positions)
        if len(pos_list) < 4:
            return False
        
        # Check all combinations of 4 points
        for i in range(len(pos_list)):
            for j in range(i + 1, len(pos_list)):
                for k in range(j + 1, len(pos_list)):
                    for l in range(k + 1, len(pos_list)):
                        if self.is_square_or_rectangle(pos_list[i], pos_list[j], pos_list[k], pos_list[l], player_lines):
                            return True
        
        return False
    
    def is_square_or_rectangle(self, p1: Tuple[int, int], p2: Tuple[int, int], 
                              p3: Tuple[int, int], p4: Tuple[int, int], player_lines: List) -> bool:
        """Check if four points form a square or rectangle with lines between them"""
        points = [p1, p2, p3, p4]
        
        # First check if it's a valid rectangle/square shape
        if not self.is_valid_grid_rectangle(points):
            return False
        
        # For a rectangle/square, we need exactly 4 SIDES (not including diagonals)
        # Check if the 4 sides of the rectangle exist
        sides = self.get_rectangle_sides(points)
        
        side_count = 0
        for side in sides:
            if self.has_line_between(side[0], side[1], player_lines):
                side_count += 1
        
        # For a rectangle/square, we need exactly 4 sides
        return side_count == 4
    
    def get_rectangle_sides(self, points):
        """Get the 4 sides of a rectangle/square (not diagonals)"""
        if len(points) != 4:
            return []
        
        # Sort points to get consistent ordering
        sorted_points = sorted(points)
        
        # For a rectangle, the sides should be:
        # (top-left, top-right), (top-right, bottom-right), 
        # (bottom-right, bottom-left), (bottom-left, top-left)
        
        # Find the corners
        min_x = min(p[0] for p in points)
        max_x = max(p[0] for p in points)
        min_y = min(p[1] for p in points)
        max_y = max(p[1] for p in points)
        
        # Define the 4 corners
        top_left = (min_x, min_y)
        top_right = (max_x, min_y)
        bottom_left = (min_x, max_y)
        bottom_right = (max_x, max_y)
        
        # Return the 4 sides
        return [
            (top_left, top_right),      # top side
            (top_right, bottom_right),  # right side
            (bottom_right, bottom_left), # bottom side
            (bottom_left, top_left)     # left side
        ]
    
    def is_valid_grid_rectangle(self, points):
        """Check if 4 points form a valid rectangle/square in a grid"""
        if len(points) != 4:
            return False
        
        # All points must be distinct
        if len(set(points)) != 4:
            return False
        
        # Sort points by row, then by column
        sorted_points = sorted(points)
        
        # For a rectangle/square in a grid, we need:
        # 1. Points form a proper quadrilateral
        # 2. No three points are collinear
        # 3. Points form a rectangle/square shape
        
        # Check if any three points are collinear
        for i in range(4):
            for j in range(i + 1, 4):
                for k in range(j + 1, 4):
                    if self.are_collinear(points[i], points[j], points[k]):
                        return False
        
        # Check if the points form a proper rectangle/square
        # by ensuring they form a convex quadrilateral
        return self.is_convex_quadrilateral(points)
    
    def is_convex_quadrilateral(self, points):
        """Check if 4 points form a convex quadrilateral that is actually a rectangle/square"""
        if len(points) != 4:
            return False
        
        # Check that no point is inside the triangle formed by the other three
        for i in range(4):
            other_points = [points[j] for j in range(4) if j != i]
            if self.point_inside_triangle(points[i], other_points[0], other_points[1], other_points[2]):
                return False
        
        # Additional check: ensure it's actually a rectangle/square, not just any quadrilateral
        return self.is_actual_rectangle(points)
    
    def is_actual_rectangle(self, points):
        """Check if 4 points form an actual rectangle or square (not just any quadrilateral)"""
        if len(points) != 4:
            return False
        
        # For a rectangle/square in a grid, we can use a simpler approach:
        # Check if the points form a rectangle by verifying:
        # 1. All points have either the same x-coordinate or same y-coordinate as another point
        # 2. The shape forms proper right angles
        
        # Group points by x-coordinate and y-coordinate
        x_coords = [p[0] for p in points]
        y_coords = [p[1] for p in points]
        
        # For a rectangle, we should have exactly 2 unique x-coords and 2 unique y-coords
        unique_x = set(x_coords)
        unique_y = set(y_coords)
        
        if len(unique_x) != 2 or len(unique_y) != 2:
            return False
        
        # Check if all 4 combinations of (x,y) exist
        expected_points = set()
        for x in unique_x:
            for y in unique_y:
                expected_points.add((x, y))
        
        actual_points = set(points)
        
        if expected_points != actual_points:
            return False
        
        return True
    
    def vectors_parallel(self, v1, v2):
        """Check if two vectors are parallel"""
        if v1 == (0, 0) or v2 == (0, 0):
            return False
        
        # Two vectors are parallel if their cross product is zero
        cross_product = v1[0] * v2[1] - v1[1] * v2[0]
        return cross_product == 0
    
    def vectors_perpendicular(self, v1, v2):
        """Check if two vectors are perpendicular"""
        if v1 == (0, 0) or v2 == (0, 0):
            return False
        
        # Two vectors are perpendicular if their dot product is zero
        dot_product = v1[0] * v2[0] + v1[1] * v2[1]
        return dot_product == 0
    
    def are_collinear(self, p1, p2, p3):
        """Check if three points are collinear"""
        # Calculate the cross product to check if points are collinear
        return (p2[0] - p1[0]) * (p3[1] - p1[1]) == (p3[0] - p1[0]) * (p2[1] - p1[1])
    
    def point_inside_triangle(self, point, p1, p2, p3):
        """Check if a point is inside a triangle using barycentric coordinates"""
        def sign(p1, p2, p3):
            return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
        
        d1 = sign(point, p1, p2)
        d2 = sign(point, p2, p3)
        d3 = sign(point, p3, p1)
        
        has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
        has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
        
        return not (has_neg and has_pos)
    
    def check_win_condition(self) -> bool:
        """Check if current player has won"""
        return self.check_four_in_line() or self.check_square_or_rectangle()
    
    def get_all_possible_moves(self):
        """Get all possible moves for any player"""
        possible_moves = []
        for row1 in range(BOARD_SIZE):
            for col1 in range(BOARD_SIZE):
                for row2 in range(BOARD_SIZE):
                    for col2 in range(BOARD_SIZE):
                        pos1 = (row1, col1)
                        pos2 = (row2, col2)
                        if (self.is_adjacent(pos1, pos2) and 
                            not self.line_exists(pos1, pos2)):
                            possible_moves.append((pos1, pos2))
        return possible_moves
    
    def check_game_over_no_moves(self):
        """Check if game is over due to no valid moves"""
        return len(self.get_all_possible_moves()) == 0
    
    def computer_move(self):
        """Advanced computer AI with strategic blocking and offensive moves"""
        if self.game_over:
            return False
        
        # Get all possible moves
        possible_moves = self.get_all_possible_moves()
        
        if not possible_moves:
            return False
        
        # Strategy 1: Check if computer can win immediately
        winning_move = self.find_winning_move(possible_moves, 2)  # Computer is player 2
        if winning_move:
            self.add_line(winning_move[0], winning_move[1])
            return True
        
        # Strategy 2: Block opponent from winning
        blocking_move = self.find_winning_move(possible_moves, 1)  # Opponent is player 1
        if blocking_move:
            self.add_line(blocking_move[0], blocking_move[1])
            return True
        
        # Strategy 3: Make strategic offensive move
        strategic_move = self.find_strategic_move(possible_moves)
        if strategic_move:
            self.add_line(strategic_move[0], strategic_move[1])
            return True
        
        # Strategy 4: Fallback to random move
        move = random.choice(possible_moves)
        if move and len(move) == 2:
            self.add_line(move[0], move[1])
            return True
        
        return False
    
    def find_winning_move(self, possible_moves, player):
        """Find a move that would win for the given player"""
        for move in possible_moves:
            # Temporarily add the line
            temp_line = (move[0], move[1], player)
            self.lines.append(temp_line)
            
            # Check if this would be a winning move
            original_player = self.current_player
            self.current_player = player
            is_winning = self.check_win_condition()
            self.current_player = original_player
            
            # Remove the temporary line
            self.lines.remove(temp_line)
            
            if is_winning:
                return move
        
        return None
    
    def find_strategic_move(self, possible_moves):
        """Find the best strategic move based on position analysis"""
        best_move = None
        best_score = -1
        
        for move in possible_moves:
            score = self.evaluate_move(move)
            if score > best_score:
                best_score = score
                best_move = move
        
        return best_move
    
    def evaluate_move(self, move):
        """Evaluate the strategic value of a move"""
        score = 0
        pos1, pos2 = move
        
        # Score based on position centrality
        center_distance = self.get_distance_from_center(pos1) + self.get_distance_from_center(pos2)
        score += (10 - center_distance) * 2  # Prefer center positions
        
        # Score based on creating threats
        score += self.count_potential_threats(move) * 5
        
        # Score based on blocking opponent threats
        score += self.count_blocking_value(move) * 8
        
        # Score based on connecting existing lines
        score += self.count_connections(move) * 3
        
        return score
    
    def get_distance_from_center(self, pos):
        """Calculate distance from center of board"""
        center = (BOARD_SIZE // 2, BOARD_SIZE // 2)
        return abs(pos[0] - center[0]) + abs(pos[1] - center[1])
    
    def count_potential_threats(self, move):
        """Count how many potential winning sequences this move creates"""
        threats = 0
        pos1, pos2 = move
        
        # Check if this move extends existing lines toward winning sequences
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for direction in directions:
            dx, dy = direction
            # Check both ends of the line
            for start_pos in [pos1, pos2]:
                consecutive = self.count_consecutive_lines(start_pos, direction, 2)  # Computer's lines
                if consecutive >= 2:  # Already has 2+ lines in this direction
                    threats += 1
        
        return threats
    
    def count_blocking_value(self, move):
        """Count how much this move blocks opponent threats"""
        blocking_value = 0
        pos1, pos2 = move
        
        # Temporarily add this line as opponent's
        temp_line = (pos1, pos2, 1)
        self.lines.append(temp_line)
        
        # Check if this blocks opponent from having 3+ consecutive lines
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        
        for direction in directions:
            dx, dy = direction
            for start_pos in [pos1, pos2]:
                consecutive = self.count_consecutive_lines(start_pos, direction, 1)  # Opponent's lines
                if consecutive >= 3:  # Would block a 3+ line sequence
                    blocking_value += 2
        
        # Remove temporary line
        self.lines.remove(temp_line)
        
        return blocking_value
    
    def count_connections(self, move):
        """Count how many existing lines this move connects to"""
        connections = 0
        pos1, pos2 = move
        
        # Count connections to existing computer lines
        for line in self.lines:
            if line[2] == 2:  # Computer's line
                if pos1 in [line[0], line[1]] or pos2 in [line[0], line[1]]:
                    connections += 1
        
        return connections
    
    def count_consecutive_lines(self, start_pos, direction, player):
        """Count consecutive lines in a direction for a specific player"""
        dx, dy = direction
        count = 0
        current_pos = start_pos
        
        # Check in positive direction
        for _ in range(4):  # Check up to 4 positions
            next_pos = (current_pos[0] + dx, current_pos[1] + dy)
            
            # Check if there's a line between current_pos and next_pos for this player
            if self.has_line_between_player(current_pos, next_pos, player):
                count += 1
                current_pos = next_pos
            else:
                break
        
        return count
    
    def has_line_between_player(self, pos1, pos2, player):
        """Check if there's a line between two positions for a specific player"""
        for line in self.lines:
            if line[2] == player:
                start, end, _ = line
                if ((start == pos1 and end == pos2) or 
                    (start == pos2 and end == pos1)):
                    return True
        return False
    
    def handle_click(self, pos: Tuple[int, int]):
        """Handle mouse click"""
        if not self.game_mode_selected:
            return
        
        # Check for Back to Menu button click when game is over
        if self.game_over:
            screen_x, screen_y = pos
            button_center_x = WINDOW_WIDTH // 2
            button_center_y = 80
            
            # Check if click is within button area
            if (abs(screen_x - button_center_x) <= 80 and 
                abs(screen_y - button_center_y) <= 20):
                self.back_to_menu()
            return
        
        # Check if there are any valid moves available
        if self.check_game_over_no_moves():
            print("No valid moves available")
            return
        
        screen_x, screen_y = pos
        clicked_pos = self.get_board_coordinates(screen_x, screen_y)
        
        if clicked_pos is None:
            return
        
        # If this is the first click, store the position
        if not hasattr(self, 'selected_pos'):
            self.selected_pos = clicked_pos
            return
        
        # If this is the second click, try to draw a line
        if self.add_line(self.selected_pos, clicked_pos):
            # Check win condition
            if self.check_win_condition():
                self.game_over = True
                self.winner = self.current_player
            else:
                # Switch players
                self.current_player = 2 if self.current_player == 1 else 1
                
                # If playing against computer and it's computer's turn, start timer
                if self.vs_computer and self.current_player == 2:
                    self.computer_move_timer = pygame.time.get_ticks()
            
            # Clear selection after successful line addition
            if hasattr(self, 'selected_pos'):
                delattr(self, 'selected_pos')
        else:
            # If line addition failed, clear selection anyway
            if hasattr(self, 'selected_pos'):
                delattr(self, 'selected_pos')
    
    def draw_board(self):
        """Draw the game board"""
        self.screen.fill(WHITE)
        
        # Draw dots
        for row in range(BOARD_SIZE):
            for col in range(BOARD_SIZE):
                x, y = self.get_dot_position(row, col)
                pygame.draw.circle(self.screen, BLACK, (x, y), DOT_SIZE // 2)
        
        # Draw lines
        for line in self.lines:
            if line and len(line) == 3:
                start, end, player = line
                start_x, start_y = self.get_dot_position(start[0], start[1])
                end_x, end_y = self.get_dot_position(end[0], end[1])
                
                # Player 1 = Green, Player 2 = Red
                color = GREEN if player == 1 else RED
                pygame.draw.line(self.screen, color, (start_x, start_y), (end_x, end_y), 3)
        
        # Draw selected position highlight
        if hasattr(self, 'selected_pos') and self.selected_pos:
            x, y = self.get_dot_position(self.selected_pos[0], self.selected_pos[1])
            pygame.draw.circle(self.screen, YELLOW, (x, y), DOT_SIZE // 2 + 5, 3)
        
        # Draw UI
        self.draw_ui()
    
    def draw_ui(self):
        """Draw the user interface"""
        if not self.game_mode_selected:
            self.draw_mode_selection()
            return
        
        # Current player indicator
        player_text = f"Player {self.current_player}'s Turn"
        if self.vs_computer and self.current_player == 2:
            player_text = "Computer's Turn"
        
        # Player 1 = Green, Player 2 = Red
        player_color = GREEN if self.current_player == 1 else RED
        text_surface = self.font.render(player_text, True, player_color)
        self.screen.blit(text_surface, (10, WINDOW_HEIGHT - 80))
        
        # Game mode indicator
        mode_text = "vs Computer" if self.vs_computer else "vs Player"
        mode_surface = self.small_font.render(mode_text, True, BLACK)
        self.screen.blit(mode_surface, (10, WINDOW_HEIGHT - 50))
        
        # Instructions
        instructions = [
            "Click two adjacent dots to draw a line",
            "Win by getting 4 lines in a row or forming a square/rectangle",
            "Press 'R' to restart"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_surface = self.small_font.render(instruction, True, GRAY)
            self.screen.blit(inst_surface, (10, WINDOW_HEIGHT - 30 + i * 15))
        
        # Game over message
        if self.game_over:
            if self.winner:
                winner_text = f"Player {self.winner} Wins!" if not self.vs_computer or self.winner == 1 else "Computer Wins!"
                winner_surface = self.font.render(winner_text, True, BLACK)
                text_rect = winner_surface.get_rect(center=(WINDOW_WIDTH // 2, 30))
                self.screen.blit(winner_surface, text_rect)
            else:
                # Draw game
                draw_text = "Game is a Draw!"
                draw_surface = self.font.render(draw_text, True, BLACK)
                draw_rect = draw_surface.get_rect(center=(WINDOW_WIDTH // 2, 30))
                self.screen.blit(draw_surface, draw_rect)
            
            # Back to Menu button
            button_text = "Back to Menu"
            button_surface = self.font.render(button_text, True, WHITE)
            button_rect = button_surface.get_rect(center=(WINDOW_WIDTH // 2, 80))
            
            # Draw button background
            button_bg_rect = pygame.Rect(button_rect.x - 10, button_rect.y - 5, button_rect.width + 20, button_rect.height + 10)
            pygame.draw.rect(self.screen, BLACK, button_bg_rect)
            pygame.draw.rect(self.screen, WHITE, button_bg_rect, 2)
            
            # Draw button text
            self.screen.blit(button_surface, button_rect)
        
    
    def draw_mode_selection(self):
        """Draw the game mode selection screen"""
        title_surface = self.font.render("KNEKT Game", True, BLACK)
        title_rect = title_surface.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.screen.blit(title_surface, title_rect)
        
        subtitle_surface = self.small_font.render("Choose Game Mode:", True, BLACK)
        subtitle_rect = subtitle_surface.get_rect(center=(WINDOW_WIDTH // 2, 140))
        self.screen.blit(subtitle_surface, subtitle_rect)
        
        # Player vs Player button
        pvp_text = "Player vs Player"
        pvp_surface = self.font.render(pvp_text, True, BLACK)
        pvp_rect = pvp_surface.get_rect(center=(WINDOW_WIDTH // 2, 200))
        self.screen.blit(pvp_surface, pvp_rect)
        
        # Player vs Computer button
        pvc_text = "Player vs Computer"
        pvc_surface = self.font.render(pvc_text, True, BLACK)
        pvc_rect = pvc_surface.get_rect(center=(WINDOW_WIDTH // 2, 250))
        self.screen.blit(pvc_surface, pvc_rect)
        
        # Instructions
        instructions = [
            "Click 'Player vs Player' for two human players",
            "Click 'Player vs Computer' to play against AI",
            "Player 1 = Green lines, Player 2 = Red lines"
        ]
        
        for i, instruction in enumerate(instructions):
            inst_surface = self.small_font.render(instruction, True, GRAY)
            inst_rect = inst_surface.get_rect(center=(WINDOW_WIDTH // 2, 320 + i * 20))
            self.screen.blit(inst_surface, inst_rect)
    
    def restart_game(self):
        """Restart the game"""
        self.board = [[None for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]
        self.lines = []
        self.current_player = 1
        self.game_over = False
        self.winner = None
        self.computer_move_timer = 0
        if hasattr(self, 'selected_pos'):
            delattr(self, 'selected_pos')
    
    def back_to_menu(self):
        """Return to the main menu"""
        self.game_mode_selected = False
        self.restart_game()
    
    def handle_mode_selection_click(self, pos: Tuple[int, int]):
        """Handle clicks on the mode selection screen"""
        screen_x, screen_y = pos
        
        # Check if Player vs Player was clicked
        if 150 <= screen_y <= 220 and WINDOW_WIDTH // 2 - 100 <= screen_x <= WINDOW_WIDTH // 2 + 100:
            self.vs_computer = False
            self.game_mode_selected = True
            return True
        
        # Check if Player vs Computer was clicked
        if 200 <= screen_y <= 270 and WINDOW_WIDTH // 2 - 100 <= screen_x <= WINDOW_WIDTH // 2 + 100:
            self.vs_computer = True
            self.game_mode_selected = True
            return True
        
        return False
    
    def run(self):
        """Main game loop"""
        running = True
        
        while running:
            current_time = pygame.time.get_ticks()
            
            # Check if game is over due to no moves available
            if self.game_mode_selected and not self.game_over and self.check_game_over_no_moves():
                print("No more valid moves available - game is a draw")
                self.game_over = True
                self.winner = None  # Draw
            
            # Handle computer move timing
            if (self.game_mode_selected and self.vs_computer and 
                self.current_player == 2 and not self.game_over and 
                self.computer_move_timer > 0 and 
                current_time - self.computer_move_timer >= self.computer_move_delay):
                
                if self.computer_move():
                    # Check win condition after computer move
                    if self.check_win_condition():
                        self.game_over = True
                        self.winner = self.current_player
                    else:
                        self.current_player = 1
                else:
                    # If computer can't move, it's a draw or game over
                    print("Computer has no valid moves - game may be over")
                    self.game_over = True
                    self.winner = 1  # Human player wins by default
                self.computer_move_timer = 0
            
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                
                elif event.type == pygame.MOUSEBUTTONDOWN:
                    if event.button == 1:  # Left click
                        if not self.game_mode_selected:
                            self.handle_mode_selection_click(event.pos)
                        else:
                            self.handle_click(event.pos)
                
                elif event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_r and self.game_mode_selected:
                        self.restart_game()
            
            self.draw_board()
            pygame.display.flip()
            self.clock.tick(60)
        
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    game = KNEKTGame()
    game.run()
