import pygame, math, serial, sys

COM_PORT = "COM22"
BAUD_RATE = 9600

try:
    ser = serial.Serial(COM_PORT, BAUD_RATE, timeout=0.02)
except Exception as e:
    print("Serial open error:", e)
    sys.exit(1)

WIDTH, HEIGHT = 800, 600
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Joystick Controlled Blue Cube")
clock = pygame.time.Clock()

cube_vertices = [
    [-1, -1, -1],
    [1, -1, -1],
    [1, 1, -1],
    [-1, 1, -1],
    [-1, -1, 1],
    [1, -1, 1],
    [1, 1, 1],
    [-1, 1, 1],
]
cube_faces = [
    (0, 1, 2, 3),
    (4, 5, 6, 7),
    (0, 1, 5, 4),
    (2, 3, 7, 6),
    (1, 2, 6, 5),
    (0, 3, 7, 4),
]
face_color = (0, 0, 255)  # all faces blue
SCALE = 120
OFFSET_X, OFFSET_Y = WIDTH // 2, HEIGHT // 2

def rotate_point(x, y, z, ax, ay, az):
    cosx, sinx = math.cos(ax), math.sin(ax)
    y, z = y * cosx - z * sinx, y * sinx + z * cosx
    cosy, siny = math.cos(ay), math.sin(ay)
    x, z = x * cosy + z * siny, -x * siny + z * cosy
    cosz, sinz = math.cos(az), math.sin(az)
    x, y = x * cosz - y * sinz, x * sinz + y * cosz
    return x, y, z

def project(x, y, z):
    factor = SCALE / (z + 5)
    x_proj = x * factor + OFFSET_X
    y_proj = -y * factor + OFFSET_Y
    return int(x_proj), int(y_proj)

ax = ay = az = 0.0
running = True

while running:
    screen.fill((0, 0, 0))

    if ser.in_waiting:
        try:
            line = ser.readline().decode('utf-8', errors='ignore').strip()
            if line:
                parts = line.split(",")
                if len(parts) >= 2:
                    raw_x = int(parts[0])
                    raw_y = int(parts[1])
                    # assume joystick analog 0..1023, center ~512
                    cx = max(0, min(1023, raw_x))
                    cy = max(0, min(1023, raw_y))
                    ang_x_deg = (cy - 512) / 512.0 * 45.0  # tilt -> -45..45
                    ang_y_deg = (cx - 512) / 512.0 * 45.0
                    ax = math.radians(ang_x_deg)
                    ay = math.radians(ang_y_deg)
        except Exception:
            pass

    transformed_vertices = []
    for v in cube_vertices:
        x, y, z = rotate_point(v[0], v[1], v[2], ax, ay, az)
        transformed_vertices.append((x, y, z))

    face_depths = []
    for i, face in enumerate(cube_faces):
        z_avg = sum(transformed_vertices[v][2] for v in face) / 4.0
        face_depths.append((i, z_avg))
    face_depths.sort(key=lambda x: x[1], reverse=True)

    for face_index, _ in face_depths:
        face = cube_faces[face_index]
        points = [project(*transformed_vertices[v]) for v in face]
        pygame.draw.polygon(screen, face_color, points)

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
ser.close()
