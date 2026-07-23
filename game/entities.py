import pygame

import settings as cfg

class Paddle:
    """ Our main player, Paddle, moves only horizontally. """

    def __init__(self) -> None:
        self.width = cfg.PADDLE_WIDTH
        self.rect = pygame.Rect(0, 0, self.width, cfg.PADDLE_HEIGHT)
        self.rect.midbottom = (cfg.WIDTH // 2, cfg.HEIGHT - 20)
        self.speed = cfg.PADDLE_SPEED
        self.vx = 0
        self.extended = False
        self.laser = False

    def move(self, keys: pygame.key.ScancodeWrapper):
        """ Moves the Paddle if the key is pressed. """
        self.vx = 0
        if keys[pygame.K_LEFT]:
            self.vx = -self.speed
        elif keys[pygame.K_RIGHT]:
            self.vx = self.speed
        
        self.rect.x += self.vx

        # Restrict the Paddle's movement
        if self.rect.left < cfg.FIELD_LEFT:
            self.rect.left = cfg.FIELD_LEFT
        if self.rect.right > cfg.FIELD_RIGHT:
            self.rect.right = cfg.FIELD_RIGHT

    def resize(self, delta: int) -> None:
        """ Grows (delta > 0) or shrinks (delta < 0) the Paddle's width,
        clamped between PADDLE_MIN_WIDTH and PADDLE_MAX_WIDTH, keeping the
        Paddle centered on the same spot. Used by the extend/shrink bonuses.
        """
        center = self.rect.centerx
        self.width = max(
            cfg.PADDLE_MIN_WIDTH,
            min(cfg.PADDLE_MAX_WIDTH, self.width + delta),
        )
        self.rect.width = self.width
        self.rect.centerx = center

        # Keep the Paddle inside the playing field after resizing
        if self.rect.left < cfg.FIELD_LEFT:
            self.rect.left = cfg.FIELD_LEFT
        if self.rect.right > cfg.FIELD_RIGHT:
            self.rect.right = cfg.FIELD_RIGHT

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders the Paddle on the screen. """
        pygame.draw.rect(screen, cfg.PADDLE_COLOR, self.rect, border_radius=5)


class Brick:
    """
        Class for Game's brick.

        HP = -1: Level Boundary
        HP = 0: Indestructable
        HP = 1, 2: One / Two hit
    """
    
    def __init__(self, col: int, row: int, hp: int) -> None:
        self.hp = hp
        self.color = cfg.BRICK_COLORS[hp]
        self.rect = pygame.Rect(
            cfg.FIELD_LEFT + col * cfg.BRICK_WIDTH,
            cfg.TOP_OFFSET + row * cfg.BRICK_HEIGHT,
            cfg.BRICK_WIDTH,
            cfg.BRICK_HEIGHT,
        )

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders a Brick in a certain row and col. """
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, cfg.DARK_GRAY, self.rect, 2)
    
    def hit(self) -> None:
        """ Handles the Brick Hit. """
        if self.hp > 0:
            self.hp -= 1
            if self.hp > 0:
                self.color = cfg.BRICK_COLORS[self.hp]
                return
        return

class Ball:
    """ Ball Actor class. """

    def __init__(self, x: int, y: int) -> None:
        self.radius = cfg.BALL_RADIUS
        self.rect = pygame.Rect(
            x - self.radius,
            y - self.radius,
            2 * self.radius,
            2 * self.radius,
        )
        self.vx = cfg.BALL_SPEED_X
        self.vy = cfg.BALL_SPEED_Y

    def update(self) -> None:
        """ Updates the Ball's position for the each frame. """
        self.rect.x += self.vx
        self.rect.y += self.vy

    def draw(self, screen: pygame.surface) -> None:
        """ Renders the Ball. """
        colour = cfg.BALL_COLOR
        pygame.draw.circle(screen, colour, self.rect.center, self.radius)


class Bonus:
    """ A falling power-up capsule dropped by a destroyed Brick.

    Each Bonus has a `kind` (one of cfg.BONUS_TYPES), a letter/icon and a
    color looked up from settings.py, and falls straight down until it is
    either caught by the Paddle or leaves the screen.
    """

    def __init__(self, x: int, y: int, kind: str) -> None:
        self.kind = kind
        self.size = cfg.BONUS_SIZE
        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = (x, y)
        self.vy = cfg.BONUS_FALL_SPEED
        self.letter = cfg.BONUS_LETTERS[kind]
        self.color = cfg.BONUS_COLORS[kind]
        self._font = pygame.font.SysFont(None, 20)

    def update(self) -> None:
        """ Moves the Bonus capsule down the screen. """
        self.rect.y += self.vy

    def draw(self, screen: pygame.Surface) -> None:
        """ Renders the Bonus capsule with its letter/icon. """
        pygame.draw.rect(screen, self.color, self.rect, border_radius=6)
        pygame.draw.rect(screen, cfg.WHITE, self.rect, 2, border_radius=6)

        text = self._font.render(self.letter, True, cfg.BLACK)
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)