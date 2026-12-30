shader_type canvas_item;
// 나무·덤불이 바람에 살랑임: 그림 아래(뿌리)는 그대로, 위로 갈수록 좌우로 조금 흔들림
uniform float amount = 0.018;   // 그림 높이 대비 흔들림
uniform float speed = 1.3;
// 입체감: 해는 왼쪽 위. 왼쪽 위는 따뜻하게 밝고 오른쪽 아래는 서늘하게 어두움 (그림은 그대로, 색만)
uniform float volume = 0.2;
varying float side;

void vertex() {
	vec2 world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
	float phase = world.x * 0.013 + world.y * 0.007;
	float h = 1.0 / TEXTURE_PIXEL_SIZE.y;
	float top = pow(1.0 - UV.y, 1.6);
	float w = sin(TIME * speed + phase) + 0.35 * sin(TIME * speed * 2.3 + phase * 1.7);
	side = VERTEX.x * TEXTURE_PIXEL_SIZE.x;      // 좌우를 뒤집은 그림도 빛은 늘 왼쪽에서
	VERTEX.x += w * amount * h * top;
}

void fragment() {
	float l = clamp((0.5 - UV.y) * 1.3 - side * 1.1, -1.0, 1.0) * volume;
	COLOR.rgb *= l > 0.0 ? 1.0 + l * vec3(1.1, 1.0, 0.55) : 1.0 + l * vec3(1.15, 0.95, 0.7);
}
