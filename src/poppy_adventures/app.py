"""The game window: draws the course and Poppy, and turns arrow keys into moves.

The loop is `async` because the browser build (pygbag) requires it to yield once a frame.
"""

import asyncio
from collections.abc import Sequence

import pygame

from poppy_adventures import art
from poppy_adventures.poppy import Poppy
from poppy_adventures.tuning import TUNING, Point

MESSAGE_LINE_SPACING = 44
MESSAGE_BORDER = 4
INSTRUCTIONS = (
    "Poppy's Adventures",
    "LEFT and RIGHT walk Poppy, UP jumps",
    "Press any key to start!",
)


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


def draw_game(surface: pygame.Surface, poppy: Poppy) -> None:
    """Draw the course with Poppy on it."""
    art.draw_course(surface, poppy.course)
    art.draw_poppy(surface, feet=poppy.feet, facing=poppy.facing)


async def run() -> None:
    """Open the game window and play until the player closes it."""
    pygame.init()
    screen = pygame.display.set_mode((TUNING.screen_width, TUNING.screen_height))
    pygame.display.set_caption("Poppy's Adventures")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, TUNING.message_font_size)

    poppy = Poppy()
    started = False
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type in {pygame.KEYDOWN, pygame.MOUSEBUTTONDOWN}:
                started = True

        draw_game(screen, poppy)
        if started:
            keys = pygame.key.get_pressed()
            poppy.steer(steering_direction(left_held=keys[pygame.K_LEFT], right_held=keys[pygame.K_RIGHT]))
            if keys[pygame.K_UP]:
                poppy.jump()
            poppy.tick(clock.get_time() / 1000)
        else:
            centre = (TUNING.screen_width // 2, TUNING.screen_height // 2)
            draw_message(screen, INSTRUCTIONS, font=font, centre=centre)
        pygame.display.flip()

        clock.tick(TUNING.frames_per_second)
        await asyncio.sleep(0)

    pygame.quit()
