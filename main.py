import pygame
import random
import sys
import os # <-- Убедитесь, что 'import os' возвращён!

# --- 1. Инициализация Pygame и Настройки ---
pygame.init()

# Настройки экрана
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Меткий Стрелок: Портфолио Тир")

# Настройки игры
GAME_DURATION_SECONDS = 30  # Длительность игры
# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
RED = (255, 0, 0)  # Добавлено для устранения ошибки Unresolved reference

# Шрифт для счета и таймера
try:
    font_small = pygame.font.Font(pygame.font.match_font('arial'), 30)
    font_large = pygame.font.Font(pygame.font.match_font('arial'), 72)
except:
    font_small = pygame.font.Font(None, 30)
    font_large = pygame.font.Font(None, 72)

# --- 2. Загрузка Ресурсов (ПУТЬ ИСПРАВЛЕН НА 'resources') ---
RESOURCE_DIR = os.path.dirname(__file__)  # Путь к текущей директории


def load_image(name, size=None, alpha=False):
    """Вспомогательная функция для загрузки и масштабирования изображений."""
    # Указываем правильный путь к папке 'resources'
    fullname = os.path.join(RESOURCE_DIR, 'resources', name)
    try:
        image = pygame.image.load(fullname)
        if alpha:
            image = image.convert_alpha()
        else:
            image = image.convert()
        if size:
            image = pygame.transform.scale(image, size)
        return image
    except pygame.error as e:
        print(f"Ошибка загрузки изображения: {fullname}. Ошибка: {e}")
        # Создание заглушки
        placeholder = pygame.Surface(size if size else (50, 50))
        placeholder.fill(random.choice([(255, 0, 0), (0, 255, 0), (0, 0, 255)]))
        return placeholder


def load_sound(name):
    """Вспомогательная функция для загрузки звуков."""
    # Указываем правильный путь к папке 'resources'
    fullname = os.path.join(RESOURCE_DIR, 'resources', name)
    try:
        return pygame.mixer.Sound(fullname)
    except pygame.error as e:
        print(f"Не удалось загрузить звук: {fullname}. Ошибка: {e}")
        return None


# Загрузка Ресурсов
TARGET_SIZE = (80, 80)
BACKGROUND_IMAGES = [
    load_image('background1.jpg', (SCREEN_WIDTH, SCREEN_HEIGHT)),
    load_image('background2.jpg', (SCREEN_WIDTH, SCREEN_HEIGHT)),
    load_image('background3.jpg', (SCREEN_WIDTH, SCREEN_HEIGHT))
]
TARGET_IMAGES = [
    load_image('target1.png', TARGET_SIZE, alpha=True),
    load_image('target2.png', TARGET_SIZE, alpha=True),
    load_image('target3.png', TARGET_SIZE, alpha=True)
]
#hit_sound = load_sound('hit_sound.mp3')
hit_sound = None

# --- 3. Класс и Функции Игры ---

class Target(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        # Предмет произвольно меняется при создании
        self.image = random.choice(TARGET_IMAGES)
        self.rect = self.image.get_rect()
        # Случайное появление
        self.rect.x = random.randint(0, SCREEN_WIDTH - self.rect.width)
        self.rect.y = random.randint(0, SCREEN_HEIGHT - self.rect.height)


targets = pygame.sprite.Group()


def create_target():
    """Создает новую мишень в случайном месте."""
    target = Target()
    targets.add(target)


def draw_text(surf, text, size, x, y, color=WHITE, shadow_color=BLACK):
    """Функция для отрисовки текста с тенью."""
    font = font_large if size == 'large' else font_small

    # Тень
    text_surface = font.render(text, True, shadow_color)
    text_rect = text_surface.get_rect(center=(x + 2, y + 2))
    surf.blit(text_surface, text_rect)

    # Основной текст
    text_surface = font.render(text, True, color)
    text_rect = text_surface.get_rect(center=(x, y))
    surf.blit(text_surface, text_rect)


def reset_game():
    """Сброс всех игровых параметров."""
    global score, game_over, current_background, start_time
    score = 0
    game_over = False
    targets.empty()  # Удалить все мишени
    create_target()
    current_background = random.choice(BACKGROUND_IMAGES)
    start_time = pygame.time.get_ticks()  # Сброс таймера


# --- 4. Основной Игровой Цикл ---

# Начальные переменные
score = 0
clock = pygame.time.Clock()
current_background = random.choice(BACKGROUND_IMAGES)
start_time = pygame.time.get_ticks()
game_over = False

# Установка курсора
pygame.mouse.set_cursor(pygame.SYSTEM_CURSOR_CROSSHAIR)

running = True
# Сброс игры при первом запуске
reset_game()

while running:

    # Обработка событий
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.KEYDOWN:
            # Возможность перезапустить игру
            if game_over and event.key == pygame.K_r:
                reset_game()

        if event.type == pygame.MOUSEBUTTONDOWN and not game_over:
            # Обработка клика только если игра активна
            pos = pygame.mouse.get_pos()
            hit = False

            for target in targets:
                if target.rect.collidepoint(pos):
                    target.kill()
                    score += 1
                    create_target()
                    hit = True
                    if hit_sound:
                        hit_sound.play()
                    break

            # Фон меняется произвольно при попадании
            if hit:
                current_background = random.choice(BACKGROUND_IMAGES)

    # Логика игры (Обновление)
    if not game_over:

        # Обновление таймера
        time_passed = (pygame.time.get_ticks() - start_time) / 1000
        time_left = max(0, GAME_DURATION_SECONDS - time_passed)

        if time_left == 0:
            game_over = True
            targets.empty()  # Убрать мишени при завершении игры

        # Создание новой мишени, если их нет
        if len(targets) == 0:
            create_target()

        # Отрисовка
        screen.blit(current_background, (0, 0))  # Отрисовка фона

        # Отрисовка мишеней
        targets.draw(screen)

        # Отрисовка счета и таймера
        draw_text(screen, f"Счет: {score}", 'small', SCREEN_WIDTH - 60, 30, YELLOW, BLACK)
        draw_text(screen, f"Время: {int(time_left)}", 'small', 70, 30, WHITE, BLACK)

    else:
        # --- Экран "Игра окончена" ---

        screen.blit(current_background, (0, 0))
        overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
        overlay.set_alpha(180)  # Полупрозрачность
        overlay.fill(BLACK)
        screen.blit(overlay, (0, 0))

        # Основной текст
        draw_text(screen, "ИГРА ОКОНЧЕНА", 'large', SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 80, RED, WHITE)
        draw_text(screen, f"Финальный счет: {score}", 'small', SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 20, YELLOW,
                  BLACK)
        draw_text(screen, "Нажмите R для рестарта", 'small', SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 80, WHITE, BLACK)

    # Обновление экрана
    pygame.display.flip()

    # Ограничение FPS
    clock.tick(60)

# Завершение Pygame
pygame.quit()
sys.exit()