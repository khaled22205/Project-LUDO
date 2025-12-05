from player import Player

class AIPlayer(Player):
    def __init__(self, color):
        super().__init__(color, is_human=False)

    def choose_token(self, dice_value, board_state):
        # Placeholder AI: just pick first movable
        options = self.movable_tokens(dice_value)
        if options:
            return options[0]
        return None
