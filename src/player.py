from token import Token

class Player:
    def __init__(self, color, is_human=True):
        self.color = color
        self.tokens = [Token(color, i) for i in range(4)]
        self.is_human = is_human
        self.completed = 0

    def movable_tokens(self, dice_value):
        return [t for t in self.tokens if t.can_move(dice_value)]

    def move_token(self, token, dice_value):
        # Move out of base
        if token.state == 'base' and dice_value == 6:
            token.move_out_of_base()
        elif token.state == 'board':
            token.move_along_path(dice_value)
            # If reached home column
            if token.state == 'home' and token.path_index == 5:
                token.finished = True
                self.completed += 1
        elif token.state == 'home':
            token.path_index += dice_value
            if token.path_index == 5:
                token.finished = True
                self.completed += 1
