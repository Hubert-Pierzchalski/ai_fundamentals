#!/usr/bin/env python3
# Based on https://python101.readthedocs.io/pl/latest/pygame/pong/#
import pygame
from typing import Type
import skfuzzy as fuzz
import skfuzzy.control as fuzzcontrol

FPS = 30


class Board:
    def __init__(self, width: int, height: int):
        self.surface = pygame.display.set_mode((width, height), 0, 32)
        pygame.display.set_caption("AIFundamentals - PongGame")

    def draw(self, *args):
        background = (0, 0, 0)
        self.surface.fill(background)
        for drawable in args:
            drawable.draw_on(self.surface)

        pygame.display.update()


class Drawable:
    def __init__(self, x: int, y: int, width: int, height: int, color=(255, 255, 255)):
        self.width = width
        self.height = height
        self.color = color
        self.surface = pygame.Surface(
            [width, height], pygame.SRCALPHA, 32
        ).convert_alpha()
        self.rect = self.surface.get_rect(x=x, y=y)

    def draw_on(self, surface):
        surface.blit(self.surface, self.rect)


class Ball(Drawable):
    def __init__(
        self,
        x: int,
        y: int,
        radius: int = 20,
        color=(255, 10, 0),
        speed: int = 3,
    ):
        super(Ball, self).__init__(x, y, radius, radius, color)
        pygame.draw.ellipse(self.surface, self.color, [0, 0, self.width, self.height])
        self.x_speed = speed
        self.y_speed = speed
        self.start_speed = speed
        self.start_x = x
        self.start_y = y
        self.start_color = color
        self.last_collision = 0

    def bounce_y(self):
        self.y_speed *= -1

    def bounce_x(self):
        self.x_speed *= -1

    def bounce_y_power(self):
        self.color = (
            self.color[0],
            self.color[1] + 10 if self.color[1] < 255 else self.color[1],
            self.color[2],
        )
        pygame.draw.ellipse(self.surface, self.color, [0, 0, self.width, self.height])
        self.x_speed *= 1.1
        self.y_speed *= 1.1
        self.bounce_y()

    def reset(self):
        self.rect.x = self.start_x
        self.rect.y = self.start_y
        self.x_speed = self.start_speed
        self.y_speed = self.start_speed
        self.color = self.start_color
        self.bounce_y()

    def move(self, board: Board, *args):
        self.rect.x += round(self.x_speed)
        self.rect.y += round(self.y_speed)

        if self.rect.x < 0 or self.rect.x > (
            board.surface.get_width() - self.rect.width
        ):
            self.bounce_x()

        if self.rect.y < 0 or self.rect.y > (
            board.surface.get_height() - self.rect.height
        ):
            self.reset()

        timestamp = pygame.time.get_ticks()
        if timestamp - self.last_collision < FPS * 4:
            return

        for racket in args:
            if self.rect.colliderect(racket.rect):
                self.last_collision = pygame.time.get_ticks()
                if (self.rect.right < racket.rect.left + racket.rect.width // 4) or (
                    self.rect.left > racket.rect.right - racket.rect.width // 4
                ):
                    self.bounce_y_power()
                else:
                    self.bounce_y()


class Racket(Drawable):
    def __init__(
        self,
        x: int,
        y: int,
        width: int = 80,
        height: int = 20,
        color=(255, 255, 255),
        max_speed: int = 10,
    ):
        super(Racket, self).__init__(x, y, width, height, color)
        self.max_speed = max_speed
        self.surface.fill(color)

    def move(self, x: int, board: Board):
        delta = x - self.rect.x
        delta = self.max_speed if delta > self.max_speed else delta
        delta = -self.max_speed if delta < -self.max_speed else delta
        delta = 0 if (self.rect.x + delta) < 0 else delta
        delta = (
            0
            if (self.rect.x + self.width + delta) > board.surface.get_width()
            else delta
        )
        self.rect.x += delta


class Player:
    def __init__(self, racket: Racket, ball: Ball, board: Board) -> None:
        self.ball = ball
        self.racket = racket
        self.board = board

    def move(self, x: int):
        self.racket.move(x, self.board)

    def move_manual(self, x: int):
        """
        Do nothing, control is defined in derived classes
        """
        pass

    def act(self, x_diff: int, y_diff: int):
        """
        Do nothing, control is defined in derived classes
        """
        pass


class PongGame:
    def __init__(
        self, width: int, height: int, player1: Type[Player], player2: Type[Player]
    ):
        pygame.init()
        self.board = Board(width, height)
        self.fps_clock = pygame.time.Clock()
        self.ball = Ball(width // 2, height // 2)

        self.opponent_paddle = Racket(x=width // 2, y=0)
        self.oponent = player1(self.opponent_paddle, self.ball, self.board)

        self.player_paddle = Racket(x=width // 2, y=height - 20)
        self.player = player2(self.player_paddle, self.ball, self.board)

    def run(self):
        while not self.handle_events():
            self.ball.move(self.board, self.player_paddle, self.opponent_paddle)
            self.board.draw(
                self.ball,
                self.player_paddle,
                self.opponent_paddle,
            )
            self.oponent.act(
                self.oponent.racket.rect.centerx - self.ball.rect.centerx,
                self.oponent.racket.rect.centery - self.ball.rect.centery,
            )
            self.player.act(
                self.player.racket.rect.centerx - self.ball.rect.centerx,
                self.player.racket.rect.centery - self.ball.rect.centery,
            )
            self.fps_clock.tick(FPS)

    def handle_events(self):
        for event in pygame.event.get():
            if (event.type == pygame.QUIT) or (
                event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            ):
                pygame.quit()
                return True
        keys = pygame.key.get_pressed()
        if keys[pygame.constants.K_LEFT]:
            self.player.move_manual(0)
        elif keys[pygame.constants.K_RIGHT]:
            self.player.move_manual(self.board.surface.get_width())
        return False


class NaiveOponent(Player):
    def __init__(self, racket: Racket, ball: Ball, board: Board):
        super(NaiveOponent, self).__init__(racket, ball, board)

    def act(self, x_diff: int, y_diff: int):
        x_cent = self.ball.rect.centerx
        self.move(x_cent)


class HumanPlayer(Player):
    def __init__(self, racket: Racket, ball: Ball, board: Board):
        super(HumanPlayer, self).__init__(racket, ball, board)

    def move_manual(self, x: int):
        self.move(x)


# ----------------------------------
# DO NOT MODIFY CODE ABOVE THIS LINE
# ----------------------------------

import numpy as np
import matplotlib.pyplot as plt
import math

class FuzzyPlayer(Player):
    def __init__(self, racket: Racket, ball: Ball, board: Board):
        super(FuzzyPlayer, self).__init__(racket, ball, board)
        # for Mamdami:
        h = 10

        x_dist = fuzz.control.Antecedent(np.linspace(-300, 300, 601), 'x_dist')
        x_dist['far_left'] = fuzz.trapmf(x_dist.universe, [-300, -300, -3 * h, -1.5 * h])
        x_dist['near_left'] = fuzz.trimf(x_dist.universe, [-3 * h, -1.5 * h, 0])
        x_dist['center'] = fuzz.trimf(x_dist.universe, [-1.5 * h, 0, 1.5 * h])
        x_dist['near_right'] = fuzz.trimf(x_dist.universe, [0, 1.5 * h, 3 * h])
        x_dist['far_right'] = fuzz.trapmf(x_dist.universe, [1.5 * h, 3 * h, 300, 300])

        y_dist = fuzz.control.Antecedent(np.linspace(0,400,401), 'y_dist') #values from 0 to 400
        y_dist.automf(3, names=[ "close_to_me", "middle","close_to_opponent"])
        y_dist["close_to_me"] = fuzz.trimf(y_dist.universe, [0,55,90])
        y_dist["middle"] = fuzz.trapmf(y_dist.universe, [50, 90, 310, 350])
        y_dist["close_to_opponent"] = fuzz.trimf(y_dist.universe, [310, 345, 400])

        velocity = fuzz.control.Consequent(np.linspace(-15, 15, 26), 'velocity')  # default centroid
        velocity['fast_left'] = fuzz.trapmf(velocity.universe, [-15, -15, -11, -7])
        velocity['slow_left'] = fuzz.trimf(velocity.universe, [-8, -4, 0])
        velocity['zero'] = fuzz.trimf(velocity.universe, [-3, 0, 3])
        velocity['slow_right'] = fuzz.trimf(velocity.universe, [0, 4, 8])
        velocity['fast_right'] = fuzz.trapmf(velocity.universe, [7, 11, 15, 15])

        rules = [
            fuzz.control.Rule(x_dist['far_left'], velocity['fast_left']),
            fuzz.control.Rule(x_dist['far_right'], velocity['fast_right']),

            # near: slow when the ball is far away (lots of time), fast when it is close to me
            fuzz.control.Rule(x_dist['near_left'] & y_dist['close_to_opponent'], velocity['slow_left']),
            fuzz.control.Rule(x_dist['near_right'] & y_dist['close_to_opponent'], velocity['slow_right']),
            fuzz.control.Rule(x_dist['near_left'] & (y_dist['close_to_me'] | y_dist['middle']), velocity['fast_left']),
            fuzz.control.Rule(x_dist['near_right'] & (y_dist['close_to_me'] | y_dist['middle']), velocity['fast_right']),

            fuzz.control.Rule(x_dist['center'] & (y_dist['close_to_me']|y_dist['middle']|y_dist['close_to_opponent']) , velocity['zero'])
        ]


        self.racket_controller = fuzz.control.ControlSystem(rules)
        self.racket_simulation = fuzz.control.ControlSystemSimulation(self.racket_controller)

        # visualize Mamdami
        # x_dist.view()
        # y_dist.view()

        # for TSK:
        # self.max_v = 10
        # h_tsk = 14
        # self.x_universe = np.linspace(-300,300,601)
        # self.y_universe = np.linspace(0, 400, 401)
        #
        # self.x_mf = {
        #     "far_left": fuzz.trapmf(
        #         self.x_universe,
        #         [
        #             -300, -300, -3 * h_tsk, -1.5 * h_tsk
        #         ],
        #     ),
        #     'near_left' : fuzz.trimf(
        #         self.x_universe,
        #         [
        #             -3 * h_tsk, -1.5 * h_tsk, 0
        #         ]
        #     ),
        #     "center" : fuzz.trimf(
        #         self.x_universe,
        #         [
        #             -1.5 * h_tsk, 0, 1.5 * h_tsk
        #         ]
        #     ),
        #     "near_right" : fuzz.trimf(
        #         self.x_universe,
        #         [
        #             0, 1.5 * h_tsk, 3 * h_tsk
        #         ]
        #     ),
        #     "far_right" : fuzz.trapmf(
        #         self.x_universe,
        #         [
        #             1.5 * h_tsk, 3 * h_tsk, 300, 300
        #         ]
        #     )
        # }
        # self.y_mf = {
        #     "close_to_opponent" : fuzz.trimf(self.y_universe, [0, 40, 80]),
        #     "middle" : fuzz.trapmf(self.y_universe, [40, 80, 320, 360]),
        #     "close_to_me": fuzz.trimf(self.y_universe, [320, 360, 400])
        # }
        # #Grade 5 parameters
        # paddle_offset = racket.width * 0.375 #middle of the edge zone
        # #TSK
        # self.velocity_fx = {
        #     "fast_left" : lambda x_diff, y_diff: -self.max_v,
        #     "slow_left" : lambda x_diff, y_diff: -0.065 * x_diff - math.log(abs(400 - y_diff), 6.2),
        #     "zero" :    lambda x_diff, y_diff: 0,
        #     "slow_right": lambda x_diff, y_diff: 0.065 * x_diff + math.log(abs(400 - y_diff), 6.2,),
        #     "fast_right": lambda x_diff, y_diff: self.max_v,
        #     #GRade 5 velocity
        #     "aim_right": lambda x_diff, y_diff: 1.3 * (x_diff - paddle_offset),
        #     "aim_left": lambda x_diff, y_diff: 1.3 * (x_diff + paddle_offset),
        #
        # }

        # visualize TSK
        # plt.figure()
        # for name, mf in self.x_mf.items():
        #     plt.plot(self.x_universe, mf, label=name)
        # plt.legend()
        # plt.show()
        # ...

    def act(self, x_diff: int, y_diff: int):
        velocity = self.make_decision(x_diff, y_diff)
        self.move(self.racket.rect.x + velocity)

    def make_decision(self, x_diff: int, y_diff: int):
        # x_diff < 0 when ball is on the right No clue why not my code

        x_diff = int(np.clip(x_diff, -300, 300))
        y_diff = int(np.clip(y_diff, 0, 400))
        # for Mamdami:

        self.racket_simulation.input["x_dist"] = float(np.clip(-x_diff, -300, 300))
        self.racket_simulation.input["y_dist"] = y_diff
        self.racket_simulation.compute()
        velocity = self.racket_simulation.output["velocity"]
        # print(x_diff, y_diff,velocity)
        return velocity
        # for TSK:
        # x_vals = {
        #     name: fuzz.interp_membership(self.x_universe, mf, x_diff)
        #     for name, mf in self.x_mf.items()
        # }
        # y_vals = {
        #     name: fuzz.interp_membership(self.y_universe, mf, y_diff)
        #     for name, mf in self.y_mf.items()
        # }
        # # ...
        # #parameters used for
        # # rule activations with Zadeh norms
        # activations = {
        #     "fast_left": max(
        #         x_vals["far_left"],
        #         min(x_vals["near_left"], y_vals["close_to_me"]),
        #     ),
        #     "slow_left": min(
        #         x_vals["near_left"],
        #         max(y_vals["close_to_opponent"], y_vals["middle"]),
        #     ),
        #     "zero": x_vals["center"],
        #     "slow_right": min(
        #         x_vals["near_right"],
        #         max(y_vals["close_to_opponent"], y_vals["middle"]),
        #     ),
        #     "fast_right": max(
        #         x_vals["far_right"],
        #         min(x_vals["near_right"], y_vals["close_to_me"]),
        #     ),
        #     #Grade 5
        #     "aim_right": min(y_vals["close_to_me"], x_vals["near_left"]),
        #     "aim_left": min(y_vals["close_to_me"], x_vals["near_right"])
        # }
        # total = sum(activations.values())
        # if total == 0:
        #     print("ZERO ACTIVATION", x_diff, y_diff, x_vals, y_vals)
        #     return 0
        #
        #
        # velocity = sum(
        #     activations[val] * self.velocity_fx[val](x_diff, y_diff)
        #     for val in activations
        # ) / sum(activations[val] for val in activations)
        #
        # # if abs(velocity) >= 10:
        # #     print("ZERO ACTIVATION", x_diff, y_diff, x_vals, y_vals)
        # return int(round(np.clip(velocity, -self.max_v, self.max_v)))


if __name__ == "__main__":
    # game = PongGame(800, 400, NaiveOponent, HumanPlayer)
    game = PongGame(800, 400, NaiveOponent, FuzzyPlayer)
    game.run()
