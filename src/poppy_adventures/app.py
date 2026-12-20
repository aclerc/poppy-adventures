"""The game window: draws the game, and turns key presses into moves.

The loop is `async` because the browser build (pygbag) requires it to yield once a frame.
"""

import asyncio
from collections.abc import Sequence

import pygame

from poppy_adventures import art
from poppy_adventures.game import Game
from poppy_adventures.tuning import TUNING, Point

MESSAGE_LINE_SPACING = 44
MESSAGE_BORDER = 4
INSTRUCTIONS = (
    "Poppy's Adventures",
    "LEFT and RIGHT walk Poppy, UP jumps",
    "Collect paw coins, and jump on cats!",
    "With the ice power, SPACE throws ice",
    "Press any key to start!",
)
LOST_MESSAGE = ("Bad luck! Press P to try again.",)


def steering_direction(*, left_held: bool, right_held: bool) -> int:
    """Return the way the arrow keys are walking Poppy, with both keys cancelling out."""
    return int(right_held) - int(left_held)


def draw_message(surface: pygame.Surface, lines: Sequence[str], *, font: pygame.font.Font, centre: Point) -> None:
    """Draw lines of text on a card."""
    rendered = [font.render(line, True, TUNING.text_colour) for line in lines]  # noqa: FBT003
    first_line_y = centre[1] - (len(rendered) - 1) * MESSAGE_LINE_SPACING // 2
    rects = [
        image.get_rect(center=(centre[0], first_line_y + index * MESSAGE_LINE_SPACING))
        for index, image in enumerate(rendered)
    ]
    card = rects[0].unionall(rects).inflate(48, 36)
    pygame.draw.rect(surface, TUNING.sky_colour, card, border_radius=18)
    pygame.draw.rect(surface, TUNING.ink_colour, card, MESSAGE_BORDER, border_radius=18)
    for image, rect in zip(rendered, rects, strict=True):
        surface.blit(image, rect)


def poppy_tint(game: Game) -> art.Tint:
    """Return the colour wash Poppy is drawn with: red while flashing, else blue once icy."""
    if game.poppy_flashing:
        return art.Tint.HURT
    if game.icy:
        return art.Tint.ICY
    return art.Tint.NONE


def draw_game(surface: pygame.Surface, game: Game, *, font: pygame.font.Font, counter_font: pygame.font.Font) -> None:
    """Draw everything in the game, and the try-again message once Poppy has faded away."""
    art.draw_course(surface, game.poppy.course)
    for coin in game.coins:
        art.draw_coin(surface, centre=coin.centre)
    if game.ice_power is not None:
        art.draw_ice_power(surface, centre=game.ice_power.centre)
    cat = game.cat
    art.draw_cat(surface, feet=cat.feet, phase=cat.walk_phase, opacity=cat.opacity, chilled=cat.chilled)
    poppy = game.poppy
    art.draw_poppy(
        surface,
        feet=poppy.feet,
        facing=poppy.facing,
        phase=poppy.walk_phase,
        airborne=not poppy.on_ground,
        opacity=game.poppy_opacity,
        tint=poppy_tint(game),
    )
    for ice_ball in game.ice_balls:
        art.draw_ice_ball(surface, centre=ice_ball.centre)
    for pop in game.coin_pops:
        art.draw_coin(surface, centre=pop.centre, opacity=pop.opacity)
    art.draw_star_bar(surface, stars=game.stars)
    art.draw_coin_counter(surface, coins=game.coins_collected, font=counter_font)
    if game.poppy_vanished:
        draw_message(surface, LOST_MESSAGE, font=font, centre=(TUNING.screen_width // 2, TUNING.screen_height // 2))


async def run() -> None:
    """Open the game window and play until the player closes it."""
    pygame.init()
    screen = pygame.display.set_mode((TUNING.screen_width, TUNING.screen_height))
    pygame.display.set_caption("Poppy's Adventures")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, TUNING.message_font_size)
    counter_font = pygame.font.Font(None, TUNING.counter_font_size)

    game = Game()
    started = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and started and event.key == pygame.K_p:
                game.try_again()
            elif event.type == pygame.KEYDOWN and started and event.key == pygame.K_SPACE:
                game.throw_ice_ball()
            elif event.type in {pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN}:
                started = True

        draw_game(screen, game, font=font, counter_font=counter_font)
        if started:
            keys = pygame.key.get_pressed()
            game.steer(steering_direction(left_held=keys[pygame.K_LEFT], right_held=keys[pygame.K_RIGHT]))
            if keys[pygame.K_UP]:
                game.jump()
            game.tick(clock.get_time() / 1000)
        else:
            centre = (TUNING.screen_width // 2, TUNING.screen_height // 2)
            draw_message(screen, INSTRUCTIONS, font=font, centre=centre)
        pygame.display.flip()

        clock.tick(TUNING.frames_per_second)
        await asyncio.sleep(0)

    pygame.quit()
