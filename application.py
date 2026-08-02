# application.py

from enum import Enum, auto

from game import Game
from Entities.player_factory import create_player


class ApplicationState(Enum):
    MENU = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_COMPLETE = auto()
    EXITING = auto()


class Application:
    def __init__(self, screen, clock):
        self.screen = screen
        self.clock = clock

        self.state = ApplicationState.MENU
        self.game = None

    def start_new_game(self):
        player = create_player()

        self.game = Game(
            screen=self.screen,
            clock=self.clock,
            player=player,
            starting_level_id="Level1",
        )

        self.state = ApplicationState.PLAYING

    def run(self):
        # Initially skip the real menu while developing.
        self.start_new_game()

        while self.state is not ApplicationState.EXITING:
            if self.state is ApplicationState.PLAYING:
                result = self.game.tick()

                if result.quit_requested:
                    self.state = ApplicationState.EXITING

                elif result.game_complete:
                    self.state = ApplicationState.EXITING
                    #self.state = ApplicationState.GAME_COMPLETE

            elif self.state is ApplicationState.MENU:
                self._update_menu()

            elif self.state is ApplicationState.PAUSED:
                self._update_pause_menu()

            elif self.state is ApplicationState.GAME_COMPLETE:
                self._update_game_complete_screen()

    def _update_menu(self):
        pass

    def _update_pause_menu(self):
        pass

    def _update_game_complete_screen(self):
        pass