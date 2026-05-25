import sys

import random
import glfw
import math
from OpenGL.GL import *
from OpenGL.GLU import *


grid_size = 0
max_color = 1.0
n = 0
k= 0.01
color_grid = []

def W(x):
    return 0.5*math.exp(-k*x)

def Wc(x):
    return 0.25*math.exp(-k*x)

def get_rand(x, y, size):
    random.seed(int(x*12345+y*67890+size))
    return random.random()*max_color

def startup():
    update_viewport(None, 400, 400)
    glClearColor(0.5, 0.5, 0.5, 1.0)

def shutdown():
    pass

def initial_corn():
    global color_grid, grid_size, max_color
    color_grid[0][0] = random.random()*max_color
    color_grid[0][grid_size-1] = random.random()*max_color
    color_grid[grid_size-1][0] = random.random()*max_color
    color_grid[grid_size-1][grid_size-1] = random.random()*max_color

def plasma(x, y, size):
    if size<2:
        return
    half = size//2

    c1 = color_grid[y][x]
    c2 = color_grid[y][x+size]
    c3 = color_grid[y+size][x]
    c4 = color_grid[y+size][x+size]

    #c_side = random.random()*max_color

    w_c = Wc(size)
    c_center = get_rand(x+half, y+half, size)
    color_grid[y+half][x+half] = (1-4*w_c)*c_center+w_c*(c1+c2+c3+c4)

    w = W(size)
    color_grid[y][x+half] = (1-2*w)*get_rand(x+half, y, size) + w*(c1+c2)
    color_grid[y+size][x + half] = (1 - 2 * w) * get_rand(x+half, y+size, size) + w * (c3 + c4)
    color_grid[y+half][x] = (1 - 2 * w) * get_rand(x, y+half, size) + w * (c1 + c3)
    color_grid[y+half][x + size] = (1 - 2 * w) * get_rand(x+size, y+half, size) + w * (c4 + c2)

    plasma(x, y, half)
    plasma(x+half, y, half)
    plasma(x, y+half, half)
    plasma(x+half, y+half, half)

def draw():
    global color_grid, grid_size

    quad_size = 200.0/(grid_size-1)

    glBegin(GL_QUADS)
    for i in range(grid_size-1):
        for j in range(grid_size-1):
            v1 = color_grid[i][j]
            v2 = color_grid[i][j+1]
            v3 = color_grid[i+1][j+1]
            v4 = color_grid[i+1][j]

            glColor3f(v1, v1, v1)
            glVertex2f(-100 + j*quad_size, -100 + i*quad_size)
            glColor3f(v2, v2, v2)
            glVertex2f(-100 + (j+1)*quad_size, -100 + i*quad_size)
            glColor3f(v3, v3, v3)
            glVertex2f(-100 + (j+1)*quad_size, -100 + (i+1)*quad_size)
            glColor3f(v4, v4, v4)
            glVertex2f(-100 + j*quad_size, -100 + (i+1)*quad_size)

    glEnd()

# def diamond(size, displace):
#     global color_grid, grid_size, max_color
#     half = size//2
#
#     if half <1:
#         return
#
#     for y in range(half, grid_size-half, size):
#         for x in range(half, grid_size-half, size):
#             avg = (color_grid[y-half][x-half]+color_grid[y-half][x+half]+
#                    color_grid[y+half][x-half]+color_grid[y+half][x+half])/4.0
#             color_grid[y][x] = avg+ random.uniform(-displace, displace)
#             color_grid[y][x] = max(0.0, min(max_color, color_grid[y][x]))
#
#     switch = 0
#     for y in range(0, grid_size, half):
#         for x in range(0 if switch==0 else half, grid_size, size):
#             if y%size  == 0 and x%size == 0:
#                 continue
#
#             v1 = color_grid[(y-half)%(grid_size-1)][x]
#             v2 = color_grid[(y+half)%(grid_size-1)][x]
#             v3 = color_grid[y][(x-half)%(grid_size-1)]
#             v4 = color_grid[y][(x+half)%(grid_size-1)]
#
#             avg = (v1+v2+v3+v4)/4.0
#
#             color_grid[y][x] = avg+ random.uniform(-displace, displace)
#             color_grid[y][x] = max(0.0, min(max_color, color_grid[y][x]))
#
#         switch = 1 - switch
#
#     diamond(half, displace*0.5)

def render(time):
    glClear(GL_COLOR_BUFFER_BIT)

    draw()

    glFlush()

def update_viewport(window, width, height):
    if height == 0:
        height = 1
    if width == 0:
        width = 1
    aspect_ratio = width / float(height)

    glMatrixMode(GL_PROJECTION)
    glViewport(0, 0, width, height)
    glLoadIdentity()

    if width <= height:
        glOrtho(-100.0, 100.0, -100.0/aspect_ratio, 100.0/aspect_ratio, 1.0, -1.0)
    else:
        glOrtho(-100.0*aspect_ratio, 100*aspect_ratio, -100.0, 100.0, 1.0, -1.0)

    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()

def main():
    global n, grid_size, color_grid
    n = int(input("Wprowadz n: "))
    grid_size = (2**n)+1
    color_grid = [[0.0 for _ in range(grid_size)] for _ in range(grid_size)]

    initial_corn()
    plasma(0, 0, grid_size-1)

    if not glfw.init():
        sys.exit(-1)

    window = glfw.create_window(400, 400, __file__, None, None)
    if not window:
        glfw.terminate()
        sys.exit(-1)

    glfw.make_context_current(window)
    glfw.set_framebuffer_size_callback(window, update_viewport)
    glfw.swap_interval(1)

    startup()
    while not glfw.window_should_close(window):
        render(glfw.get_time())
        glfw.swap_buffers(window)
        glfw.wait_events()
    shutdown()

if __name__ == '__main__':
    main()