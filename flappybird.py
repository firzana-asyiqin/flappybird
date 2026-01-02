import pygame
import random
import time
from pygame.locals import *

# Initialize pygame and display
pygame.init()
screen = pygame.display.set_mode((450, 600))  # Set up the display
pygame.display.set_caption('Flappy Bird')

# Load digit images for score display
digit_images = [pygame.image.load(f'/home/firzana/Downloads/flappybird/{i}.png').convert_alpha() for i in range(10)]

# VARIABLES
SCREEN_WIDHT = 450
SCREEN_HEIGHT = 600
SPEED = 20
GRAVITY = 2.5
GAME_SPEED = 15

GROUND_WIDHT = 2 * SCREEN_WIDHT
GROUND_HEIGHT = 100

PIPE_WIDHT = 80
PIPE_HEIGHT = 500
PIPE_GAP = 150

# Paths for assets
wing = '/home/firzana/Downloads/flappybird/wing.wav'
hit = '/home/firzana/Downloads/flappybird/hit.wav'

# Add the game-over image
GAME_OVER_IMAGE = pygame.image.load('/home/firzana/Downloads/flappybird/gameover.png').convert_alpha()

# Fonts
font = pygame.font.Font(None, 36)

# Background images
BACKGROUND = pygame.image.load('/home/firzana/Downloads/flappybird/background-day.png')
BACKGROUND = pygame.transform.scale(BACKGROUND, (SCREEN_WIDHT, SCREEN_HEIGHT))
BACKGROUND_NIGHT = pygame.image.load('/home/firzana/Downloads/flappybird/background-night.png')
BACKGROUND_NIGHT = pygame.transform.scale(BACKGROUND_NIGHT, (SCREEN_WIDHT, SCREEN_HEIGHT))

BEGIN_IMAGE = pygame.image.load('/home/firzana/Downloads/flappybird/message.png').convert_alpha()


# Classes
class Bird(pygame.sprite.Sprite):
    def __init__(self):
        pygame.sprite.Sprite.__init__(self)
        self.images = [
            pygame.image.load('/home/firzana/Downloads/flappybird/bluebird-upflap.png').convert_alpha(),
            pygame.image.load('/home/firzana/Downloads/flappybird/bluebird-midflap.png').convert_alpha(),
            pygame.image.load('/home/firzana/Downloads/flappybird/bluebird-downflap.png').convert_alpha(),
        ]
        self.speed = SPEED
        self.current_image = 0
        self.image = self.images[self.current_image]
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        self.rect[0] = SCREEN_WIDHT / 6
        self.rect[1] = SCREEN_HEIGHT / 2

    def update(self):
        self.current_image = (self.current_image + 1) % 3
        self.image = self.images[self.current_image]
        self.speed += GRAVITY
        self.rect[1] += self.speed

    def bump(self):
        self.speed = -SPEED

    def begin(self):
        self.current_image = (self.current_image + 1) % 3
        self.image = self.images[self.current_image]


class Pipe(pygame.sprite.Sprite):
    def __init__(self, inverted, xpos, ysize):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load('/home/firzana/Downloads/flappybird/pipe-green.png').convert_alpha()
        self.image = pygame.transform.scale(self.image, (PIPE_WIDHT, PIPE_HEIGHT))
        self.rect = self.image.get_rect()
        self.rect[0] = xpos

        if inverted:
            self.image = pygame.transform.flip(self.image, False, True)
            self.rect[1] = -(self.rect[3] - ysize)
        else:
            self.rect[1] = SCREEN_HEIGHT - ysize

        self.mask = pygame.mask.from_surface(self.image)

    def update(self):
        self.rect[0] -= GAME_SPEED


class Ground(pygame.sprite.Sprite):
    def __init__(self, xpos):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load('/home/firzana/Downloads/flappybird/base.png').convert_alpha()
        self.image = pygame.transform.scale(self.image, (GROUND_WIDHT, GROUND_HEIGHT))
        self.mask = pygame.mask.from_surface(self.image)
        self.rect = self.image.get_rect()
        self.rect[0] = xpos
        self.rect[1] = SCREEN_HEIGHT - GROUND_HEIGHT

    def update(self):
        self.rect[0] -= GAME_SPEED


def is_off_screen(sprite):
    return sprite.rect[0] < -(sprite.rect[2])


def get_random_pipes(xpos):
    size = random.randint(100, 300)
    pipe = Pipe(False, xpos, size)
    pipe_inverted = Pipe(True, xpos, SCREEN_HEIGHT - size - PIPE_GAP)
    return pipe, pipe_inverted


def reset_game():
    global bird, bird_group, ground_group, pipe_group, score

    # Reset bird
    bird = Bird()
    bird_group = pygame.sprite.Group()
    bird_group.add(bird)

    # Reset ground
    ground_group = pygame.sprite.Group()
    for i in range(2):
        ground = Ground(GROUND_WIDHT * i)
        ground_group.add(ground)

    # Reset pipes
    pipe_group = pygame.sprite.Group()
    for i in range(2):
        pipes = get_random_pipes(SCREEN_WIDHT * i + 800)
        pipe_group.add(pipes[0])
        pipe_group.add(pipes[1])


def show_start_screen():
    global begin
    begin = True
    while begin:
        clock.tick(15)
        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()
            if event.type == KEYDOWN:
                if event.key == K_SPACE or event.key == K_UP:
                    bird.bump()
                    pygame.mixer.music.load(wing)
                    pygame.mixer.music.play()
                    begin = False

        screen.blit(BACKGROUND, (0, 0))
        screen.blit(BEGIN_IMAGE, (120, 150))

        bird.begin()
        ground_group.update()
        bird_group.draw(screen)
        ground_group.draw(screen)

        pygame.display.update()




def display_question(question, choices, correct_answer):
    def draw_wrapped_text(text, x, y, width, line_spacing=10):
        """Draws wrapped text within a specified width."""
        words = text.split(' ')
        lines = []
        current_line = ""
        for word in words:
            test_line = current_line + word + " "
            if font.size(test_line)[0] <= width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word + " "
        lines.append(current_line)  # Add the last line

        for i, line in enumerate(lines):
            line_surface = font.render(line, True, (255, 255, 255))
            screen.blit(line_surface, (x, y + i * (font.get_height() + line_spacing)))

    user_choice = ""

    while True:
        # Use the night background
        screen.blit(BACKGROUND_NIGHT, (0, 0))

        # Display the wrapped question text
        draw_wrapped_text(question, 20, SCREEN_HEIGHT // 4, SCREEN_WIDHT - 40)

        # Display the choices
        for i, choice in enumerate(choices):
            choice_surface = font.render(choice, True, (255, 255, 255))
            screen.blit(choice_surface, (40, SCREEN_HEIGHT // 2 + i * 40))

        # Highlight the selected choice
        if user_choice:
            selected_choice_surface = font.render(f"Answer: {user_choice}", True, (255, 255, 0))
            screen.blit(selected_choice_surface, (20, SCREEN_HEIGHT - 60))

        pygame.display.update()

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()
            if event.type == KEYDOWN:
                if event.key in [K_a, K_b, K_c, K_d]:  # Allow selection of choices
                    user_choice = chr(event.key).upper()
                elif event.key == K_RETURN and user_choice:
                    if user_choice == correct_answer:
                        return  # Exit function if the answer is correct
                    else:
                        user_choice = ""  # Reset if the answer is incorrect


questions_data = [
    ("What is a network interface?", [
        "A) Internet services",
        "B) Internet protocol",
        "C) Router",
        "D) Device connection point"
    ], "D"),
    ("What is the purpose of DNS?", [
        "A) Resolve IP addresses",
        "B) Monitor network traffic",
        "C) Secure data transmission",
        "D) Configure network interfaces"
    ], "A"),
    ("What command is used to view network interfaces on Linux?", [
        "A) ifconfig",
        "B) ping",
        "C) tracert"
    ], "A"),
    ("Which protocol is used for secure communication over a network?", [
        "A) HTTP",
        "B) HTTPS",
        "C) FTP",
        "D) SMTP"
    ], "B"),
    ("Can a computer have more than one network interface?", [
        "A) YES",
        "B) NO",
    ], "A")
]


def ask_question():
    global answered_questions, score
    if answered_questions < len(questions_data):
        question, choices, correct_answer = questions_data[answered_questions]
        display_question(question, choices, correct_answer)
        answered_questions += 1

        if answered_questions < 5:  # For questions 1 to 4, reset and show start screen
            reset_game()  # Reset the bird, ground, and pipes
            show_start_screen()  # Go back to the start screen

    if answered_questions >= 5:  # After the 5th question, show game over screen
        show_game_over_screen()  # Display the Game Over screen
        answered_questions = 0  # Reset question count
        score = 0  # Reset score
        reset_game()  # Reset the game state



def show_game_over_screen():
    """Display the Game Over screen with a background and wait for ENTER to restart."""
    while True:
        # Display the background
        screen.blit(BACKGROUND, (0, 0))

        # Display the Game Over image and text
        screen.blit(GAME_OVER_IMAGE, (SCREEN_WIDHT // 4, SCREEN_HEIGHT // 4))

        # Update the display
        pygame.display.update()

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                exit()
            if event.type == KEYDOWN:
                if event.key == K_RETURN:
                    reset_game()  # Reset the game state
                    show_start_screen()  # Go back to the start screen
                    return  # Exit the game-over screen



# Groups and Instances
bird_group = pygame.sprite.Group()
bird = Bird()
bird_group.add(bird)

ground_group = pygame.sprite.Group()
for i in range(2):
    ground = Ground(GROUND_WIDHT * i)
    ground_group.add(ground)

pipe_group = pygame.sprite.Group()
for i in range(2):
    pipes = get_random_pipes(SCREEN_WIDHT * i + 800)
    pipe_group.add(pipes[0])
    pipe_group.add(pipes[1])

clock = pygame.time.Clock()

score = 0
answered_questions = 0

# Start the first game screen
show_start_screen()

# Main Game Loop
while True:
    clock.tick(15)
    for event in pygame.event.get():
        if event.type == QUIT:
            pygame.quit()
            exit()
        if event.type == KEYDOWN:
            if event.key == K_SPACE or event.key == K_UP:
                bird.bump()
                pygame.mixer.music.load(wing)
                pygame.mixer.music.play()

    screen.blit(BACKGROUND, (0, 0))

    if is_off_screen(ground_group.sprites()[0]):
        ground_group.remove(ground_group.sprites()[0])
        new_ground = Ground(GROUND_WIDHT - 20)
        ground_group.add(new_ground)

    if is_off_screen(pipe_group.sprites()[0]):
        pipe_group.remove(pipe_group.sprites()[0])
        pipe_group.remove(pipe_group.sprites()[0])
        pipes = get_random_pipes(SCREEN_WIDHT * 2)
        pipe_group.add(pipes[0])
        pipe_group.add(pipes[1])
        score += 1  # Increment score when new pipes are added

    bird_group.update()
    ground_group.update()
    pipe_group.update()

    bird_group.draw(screen)
    pipe_group.draw(screen)
    ground_group.draw(screen)

    # Render the score
    score_str = str(score)
    total_width = sum(digit_images[int(d)].get_width() for d in score_str)
    x_offset = (SCREEN_WIDHT - total_width) // 2
    for i, digit in enumerate(score_str):
        screen.blit(digit_images[int(digit)], (x_offset + i * 20, 20))

    pygame.display.update()

    # Check for collisions
    if (pygame.sprite.groupcollide(bird_group, ground_group, False, False, pygame.sprite.collide_mask) or
            pygame.sprite.groupcollide(bird_group, pipe_group, False, False, pygame.sprite.collide_mask)):
        pygame.mixer.music.load(hit)
        pygame.mixer.music.play()
        time.sleep(1)

        ask_question()  # Ask a question after collision



