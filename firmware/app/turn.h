/* Turns, as quaternions. A direction has three parts: to the right, down and forward, seen from the head. */
#ifndef TURN_H
#define TURN_H

struct turn {
    float w, x, y, z;
};

/* First b, then a */
static inline struct turn turn_mul(struct turn a, struct turn b) {
    return (struct turn){a.w * b.w - a.x * b.x - a.y * b.y - a.z * b.z, a.w * b.x + a.x * b.w + a.y * b.z - a.z * b.y,
                         a.w * b.y - a.x * b.z + a.y * b.w + a.z * b.x, a.w * b.z + a.x * b.y - a.y * b.x + a.z * b.w};
}

static inline struct turn turn_back(struct turn a) {
    return (struct turn){a.w, -a.x, -a.y, -a.z};
}

/* By a small angle about an axis, in radians: good to 1e-7 up to 0.2. The length stays one */
static inline struct turn turn_by(const float v[3]) {
    float q = 0.25f * (v[0] * v[0] + v[1] * v[1] + v[2] * v[2]);
    float s = 0.5f * (1.0f - q * (1.0f / 6.0f - q * (1.0f / 120.0f)));
    return (struct turn){1.0f - q * (0.5f - q * (1.0f / 24.0f)), v[0] * s, v[1] * s, v[2] * s};
}

/* The same turn as a matrix, by rows */
static inline void turn_matrix(struct turn q, float m[9]) {
    float x = 2 * q.x, y = 2 * q.y, z = 2 * q.z;
    m[0] = 1 - y * q.y - z * q.z; m[1] = x * q.y - z * q.w; m[2] = x * q.z + y * q.w;
    m[3] = x * q.y + z * q.w; m[4] = 1 - x * q.x - z * q.z; m[5] = y * q.z - x * q.w;
    m[6] = x * q.z - y * q.w; m[7] = y * q.z + x * q.w; m[8] = 1 - x * q.x - y * q.y;
}

static inline void matrix_mul(const float a[9], const float b[9], float out[9]) {
    for (int i = 0; i < 9; i += 3)
        for (int j = 0; j < 3; j++) out[i + j] = a[i] * b[j] + a[i + 1] * b[3 + j] + a[i + 2] * b[6 + j];
}

static inline void matrix_flip(const float a[9], float out[9]) {
    for (int i = 0; i < 9; i++) out[i] = a[3 * (i % 3) + i / 3];
}

#endif
