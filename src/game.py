from player import Player
from ai import AIPlayer
from dice import Dice
import pygame

PLAYER_COLORS = ['red', 'green', 'yellow', 'blue']
SAFE_PATH_INDEXES = [1, 9, 14, 22, 27, 35, 40, 48]

class Game:
    def __init__(self, surface):
        self.surface = surface
        self.players = [Player('red', True), AIPlayer('green'), Player('yellow', True), AIPlayer('blue')]
        self.turn = 0
        self.dice = Dice(680, 150)
        self.dice_rolled = False
        self.dice_value = 0
        self.moveable = []
        self.selected_token = None
        self.extra_turn = False
        self.consecutive_six = 0
        self.ai_delay = 0
        self.winner = []
        self.win_screen = False
        self.finish_order = []
        self.animating_token = None
        self.animate_steps_left = 0
        self.animate_step_size = 1
        self.animate_move_token = None
        self.animate_move_value = 0

    def update(self, event_list):
        if self.win_screen:
            for event in event_list:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
                    self.__init__(self.surface)
            return
        self.dice.update()
        if self.animating_token:
            return self._animate_move()
        player = self.players[self.turn]
        if not self.dice.is_rolling:
            if player.is_human:
                for event in event_list:
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        mx, my = event.pos
                        if (680 < mx < 680+70) and (150 < my < 150+70):
                            if not self.dice_rolled:
                                self.dice.roll()
                                self.dice_rolled = True
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        if self.dice_rolled and self.dice_value:
                            for token in player.movable_tokens(self.dice_value):
                                tx, ty = token.pos()
                                sx, sy = tx-25, ty-25
                                if sx < mx < sx+50 and sy < my < sy+50:
                                    self.start_animated_move(token, self.dice_value)
                                    break
                if self.dice_rolled and not self.dice.is_rolling:
                    self.dice_value = self.dice.last_value
                    self.moveable = player.movable_tokens(self.dice_value)
                    if not self.moveable:
                        self.next_turn()
            else:
                if not self.dice_rolled:
                    self.dice.roll()
                    self.dice_rolled = True
                elif self.dice_rolled and not self.dice.is_rolling:
                    if not self.dice_value:
                        self.dice_value = self.dice.last_value
                    if self.ai_delay < 15:
                        self.ai_delay += 1
                        return
                    self.ai_delay = 0
                    token = player.choose_token(self.dice_value, self.all_tokens())
                    if token:
                        self.start_animated_move(token, self.dice_value)
                    else:
                        self.next_turn()

    def start_animated_move(self, token, move_value):
        self.animating_token = token
        self.animate_steps_left = move_value
        self.animate_move_token = token
        self.animate_move_value = move_value

    def _animate_move(self):
        # Steps along board path
        pygame.time.wait(90)
        if self.animating_token.state == 'base':
            self.animating_token.move_out_of_base()
            self.animate_steps_left -= 1
        elif self.animating_token.state == 'board' and self.animate_steps_left > 0:
            self.animating_token.move_along_path(1)
            self.animate_steps_left -= 1
        elif self.animating_token.state == 'home' and self.animate_steps_left > 0:
            self.animating_token.path_index += 1
            if self.animating_token.move_sound:
                self.animating_token.move_sound.play()
            self.animate_steps_left -= 1
        if self.animate_steps_left <= 0:
            tok = self.animating_token
            self.animating_token = None
            self.handle_token_move(tok, animated=True)

    def draw(self, surface):
        for player in self.players:
            for t in player.tokens:
                if not self.win_screen and player == self.players[self.turn] and t in self.moveable:
                    tx, ty = t.pos()
                    pygame.draw.circle(surface, (250,250,60), (tx,ty), 27, 5)
                t.draw(surface)
        self.dice.draw(surface)
        font = pygame.font.SysFont('Arial', 22, bold=True)
        p = self.players[self.turn]
        clr = (180,30,30) if p.color=='red' else (20,120,60) if p.color=='green' else (192,192,20) if p.color=='yellow' else (40,60,190)
        msg = f"Turn: {p.color.upper()}  Dice: {self.dice_value if self.dice_rolled else '-'}"
        surf = font.render(msg, True, clr)
        surface.blit(surf, (610, 100))
        if self.win_screen:
            font2 = pygame.font.SysFont('Arial', 36, bold=True)
            done = font2.render("Game Over!", True, (60,30,180))
            surface.blit(done, (575, 350))
            font3 = pygame.font.SysFont('Arial', 28)
            for i, clr in enumerate(self.finish_order):
                s = f"{i+1}: {clr.upper()}"
                txt = font3.render(s, True, (180,30,30) if clr=='red' else (20,120,60) if clr=="green" else (192,192,20) if clr=="yellow" else (40,60,190))
                surface.blit(txt, (575, 400+35*i))
            helpmsg = font.render("Press R to Restart", True, (70,70,70))
            surface.blit(helpmsg, (570, 530))

    def handle_token_move(self, token, animated=False):
        player = self.players[self.turn]
        was_in_base = token.state == 'base'
        player.move_token(token, self.dice_value)
        # Capture, only if token moved to board
        if token.state == 'board':
            for otherplayer in self.players:
                if otherplayer.color != player.color:
                    for ot in otherplayer.tokens:
                        if ot.state == 'board' and ot.pos() == token.pos():
                            safe = token.path_index in SAFE_PATH_INDEXES
                            if not safe:
                                ot.state = 'base'
                                ot.path_index = None
                                if hasattr(ot, 'play_capture'):
                                    ot.play_capture()
                                self.extra_turn = True
        # If exactly to home, mark as finished
        if player.completed == 4 and player.color not in self.finish_order:
            self.finish_order.append(player.color)
        if sum([p.completed==4 for p in self.players]) >= len(self.players)-1:
            left = [p.color for p in self.players if p.color not in self.finish_order]
            self.finish_order += left
            self.win_screen = True
        self.check_extra_turn(was_in_base)

    def check_extra_turn(self, was_in_base):
        if self.dice_value == 6:
            self.consecutive_six += 1
            if self.consecutive_six >= 3:
                self.consecutive_six = 0
                self.next_turn()
            else:
                self.dice_rolled = False
                self.dice_value = 0
        elif self.extra_turn:
            self.extra_turn = False
            self.dice_rolled = False
            self.dice_value = 0
        else:
            self.consecutive_six = 0
            self.next_turn()

    def next_turn(self):
        self.turn = (self.turn + 1) % len(self.players)
        while self.players[self.turn].completed == 4:
            self.turn = (self.turn + 1) % len(self.players)
        self.dice_rolled = False
        self.dice_value = 0
        self.extra_turn = False
        self.moveable = []

    def all_tokens(self):
        return [t for p in self.players for t in p.tokens]
