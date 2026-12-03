shader_type canvas_item;
// 나무·덤불이 바람에 살랑임: 그림 아래(뿌리)는 그대로, 위로 갈수록 좌우로 조금 흔들림
uniform float amount = 0.018;   // 그림 높이 대비 흔들림
uniform float speed = 1.3;

void vertex() {
	vec2 world = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
	float phase = world.x * 0.013 + world.y * 0.007;
	float h = 1.0 / TEXTURE_PIXEL_SIZE.y;
	float top = pow(1.0 - UV.y, 1.6);
	float w = sin(TIME * speed + phase) + 0.35 * sin(TIME * speed * 2.3 + phase * 1.7);
	VERTEX.x += w * amount * h * top;
}
