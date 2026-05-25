import sys
import time

import glfw
from OpenGL.GL import *
import numpy as np
import glm

program = None
buffer = None
color_buffer = None
vao = None

# kod zrodlowy shadera wierzochlkow
vertex_shader_source = """
#version 330 core

layout (location = 0) in vec3 position;
layout (location = 1) in vec3 attr_color;

out vec4 vertex_color;

uniform mat4 M_matrix;
uniform mat4 V_matrix;
uniform mat4 P_matrix;

void main(void) {
    // dzielenie calk = wierz, modulo=kolumna. siatka 10*10
    int row = gl_InstanceID/10;
    int col = gl_InstanceID%10;
    
    //odejmujemy 5.0 zeby srodek byl w 0,0
    float x_offset = (float(col)-5.0)*1.5;
    float z_offset = (float(row)-5.0)*1.5;
    
    //wektor przesuniecie
    vec3 offset = vec3(x_offset, 0.0, z_offset);
    
    //obracamy wierzcolek
    vec4 rotated_pos = M_matrix*vec4(position, 1.0);
    
    // przesuwamy wierzcholek 
    vec4 final_pos = rotated_pos + vec4(offset, 0.0);
    
    //rzutujemy na ekran
    gl_Position = P_matrix * V_matrix * final_pos;

    vertex_color = vec4(attr_color, 1.0);
}
"""

# kod zrodlowy shadera fragmentow
fragment_shader_source = """
#version 330 core

in vec4 vertex_color;

out vec4 color;

void main(void) {
    color = vertex_color;
}
"""


def compile_shaders():
    # tworzenie shaderow
    vs = glCreateShader(GL_VERTEX_SHADER)
    glShaderSource(vs, vertex_shader_source)
    glCompileShader(vs)
    if glGetShaderiv(vs, GL_COMPILE_STATUS) != GL_TRUE:
        print("Vertex Shade Error: ", glGetShaderInfoLog(vs))

    fs = glCreateShader(GL_FRAGMENT_SHADER)
    glShaderSource(fs, fragment_shader_source)
    glCompileShader(fs)
    if glGetShaderiv(fs, GL_COMPILE_STATUS) != GL_TRUE:
        print("Fragment Shader Error: ", glGetShaderInfoLog(fs))

    # linkowanie programu
    prog = glCreateProgram()
    glAttachShader(prog, vs)
    glAttachShader(prog, fs)
    glLinkProgram(prog)

    if glGetProgramiv(prog, GL_LINK_STATUS) != GL_TRUE:
        print("Link Error: ", glGetProgramInfoLog(prog))

    # delete po linkowaniu
    glDeleteShader(vs)
    glDeleteShader(fs)

    return prog


def startup():
    global program, buffer, vao, color_buffer

    glClearColor(0.0, 0.0, 0.0, 1.0)
    glEnable(GL_DEPTH_TEST)

    # kompilacja
    program = compile_shaders()

    # definicja geometrii szescianu
    # x, y, z

    vertices = np.array([
        -0.5, -0.5, -0.5, 0.5, -0.5, -0.5, 0.5, 0.5, -0.5,
        0.5, 0.5, -0.5, -0.5, 0.5, -0.5, -0.5, -0.5, -0.5,

        -0.5, -0.5, 0.5, 0.5, -0.5, 0.5, 0.5, 0.5, 0.5,
        0.5, 0.5, 0.5, -0.5, 0.5, 0.5, -0.5, -0.5, 0.5,

        -0.5, 0.5, 0.5, -0.5, 0.5, -0.5, -0.5, -0.5, -0.5,
        -0.5, -0.5, -0.5, -0.5, -0.5, 0.5, -0.5, 0.5, 0.5,

        0.5, 0.5, 0.5, 0.5, 0.5, -0.5, 0.5, -0.5, -0.5,
        0.5, -0.5, -0.5, 0.5, -0.5, 0.5, 0.5, 0.5, 0.5,

        -0.5, -0.5, -0.5, 0.5, -0.5, -0.5, 0.5, -0.5, 0.5,
        0.5, -0.5, 0.5, -0.5, -0.5, 0.5, -0.5, -0.5, -0.5,

        -0.5, 0.5, -0.5, 0.5, 0.5, -0.5, 0.5, 0.5, 0.5,
        0.5, 0.5, 0.5, -0.5, 0.5, 0.5, -0.5, 0.5, -0.5
    ], dtype='float32')

    # kolory - po 1 na sciane RGB
    c1 = [1.0, 0.0, 0.0] #red
    c2 = [0.0, 1.0, 0.0] #green
    c3 = [0.0, 0.0, 1.0] #blue
    c4 = [1.0, 1.0, 0.0] #yellow
    c5 = [0.0, 1.0, 1.0] #cyan
    c6 = [1.0, 0.0, 1.0] #magenta

    colors = np.array(
        c1*6+c2*6+c3*6+c4*6+c5*6+c6*6,
        dtype='float32'
    )

    # tworzenie vao
    vao = glGenVertexArrays(1)
    glBindVertexArray(vao)

    # tworzenie, ladowanie bufora vbo dla pozycji
    buffer = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, buffer)
    glBufferData(GL_ARRAY_BUFFER, vertices.nbytes, vertices, GL_STATIC_DRAW)
    glVertexAttribPointer(0, 3, GL_FLOAT, GL_FALSE, 0, None)
    glEnableVertexAttribArray(0)

    # vbo dla kolorow
    color_buffer = glGenBuffers(1)
    glBindBuffer(GL_ARRAY_BUFFER, color_buffer)
    glBufferData(GL_ARRAY_BUFFER, colors.nbytes, colors, GL_STATIC_DRAW)
    glVertexAttribPointer(1, 3, GL_FLOAT, GL_FALSE, 0, None)
    glEnableVertexAttribArray(1)

    # odpiecie VAO
    glBindVertexArray(0)


def shutdown():
    global program, buffer, vao, color_buffer
    glDeleteBuffers(1, [buffer])
    glDeleteBuffers(1, [color_buffer])
    glDeleteVertexArrays(1, [vao])
    glDeleteProgram(program)


def render(time):
    global program, vao
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)

    # aktywacja programu shaderow
    glUseProgram(program)

    # macierz widoku - kamera
    V_matrix = glm.lookAt(
        glm.vec3(0.0, 20.0, -20.0),  # pozycja kamery
        glm.vec3(0.0, 0.0, 0.0),  # cel
        glm.vec3(0.0, 1.0, 0.0)  # gora
    )

    # macierz projekcii - rzutowanie
    P_matrix = glm.perspective(
        glm.radians(45.0),  # kad widzenia
        400.0 / 400.0,  # proporcje dla okna 400*400
        0.1,  # bliska plaszczyna obcinania
        100.0  # daleka plaszczyzna obcinania
    )

    M_matrix = glm.rotate(glm.mat4(1.0), time, glm.vec3(1.0, 1.0, 0.0))


    # przekazanie macierzy do shaderow
    glUniformMatrix4fv(glGetUniformLocation(program, "M_matrix"), 1, GL_FALSE, glm.value_ptr(M_matrix))
    glUniformMatrix4fv(glGetUniformLocation(program, "V_matrix"), 1, GL_FALSE, glm.value_ptr(V_matrix))
    glUniformMatrix4fv(glGetUniformLocation(program, "P_matrix"), 1, GL_FALSE, glm.value_ptr(P_matrix))

    # rysowania
    glBindVertexArray(vao)


    glDrawArraysInstanced(GL_TRIANGLES, 0, 36, 100)

    glBindVertexArray(0)


def main():
    if not glfw.init():
        sys.exit(-1)

    glfw.window_hint(glfw.CONTEXT_VERSION_MAJOR, 3)
    glfw.window_hint(glfw.CONTEXT_VERSION_MINOR, 3)
    glfw.window_hint(glfw.OPENGL_PROFILE, glfw.OPENGL_CORE_PROFILE)

    window = glfw.create_window(500, 500, __file__, None, None)
    if not window:
        glfw.terminate()
        sys.exit(-1)

    glfw.make_context_current(window)

    startup()
    while not glfw.window_should_close(window):
        render(glfw.get_time())
        glfw.swap_buffers(window)
        glfw.poll_events()
    shutdown()

    glfw.terminate()


if __name__ == '__main__':
    main()