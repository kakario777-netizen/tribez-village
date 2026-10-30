// 아직 안 연 땅을 덮는 구름 바다 (원작처럼 흰 뭉게구름) — 열린 땅 경계에서 불규칙하게 걷힘
shader_type canvas_item;

uniform sampler2D unlocked : filter_linear;
uniform sampler2D tex_noise : repeat_enable, filter_linear_mipmap;
uniform float map_n = 384.0;
uniform float ox = 12288.0;
uniform float oy = 70.0;

varying vec2 wpos;

void vertex() {
	wpos = VERTEX;
}

void fragment() {
	vec2 p = wpos;
	float u = (p.x - ox) / 32.0;
	float v = (p.y - oy) / 16.0;
	vec2 t = vec2((u + v) * 0.5, (v - u) * 0.5);
	vec2 suv = t / map_n;
	float ul = texture(unlocked, suv).r;
	bool outside = suv.x < 0.0 || suv.y < 0.0 || suv.x > 1.0 || suv.y > 1.0;
	// 섬 밖 바다는 구름 없음 (바다 구름은 따로)
	float n1 = texture(tex_noise, p / 1400.0 + vec2(TIME * 0.004, TIME * 0.002)).r;
	float n2 = texture(tex_noise, p / 420.0 + vec2(-TIME * 0.006, TIME * 0.003)).r;
	float n3 = texture(tex_noise, p / 150.0 + vec2(TIME * 0.01, 0.0)).r;
	float edge_n = n1 * 0.55 + n2 * 0.3 + n3 * 0.15;
	// 경계: 열린 땅 쪽으로 1칸쯤 안쪽에서 시작해 부드럽게 덮임
	float cover = 1.0 - smoothstep(0.22, 0.5, ul + (edge_n - 0.5) * 0.55);
	if (outside) cover = 0.0;
	// 뭉게구름 명암: 밝은 윗면 + 푸른 그늘 골
	float billow = smoothstep(0.25, 0.85, n2 * 0.6 + n3 * 0.4);
	float big = smoothstep(0.3, 0.8, n1);
	vec3 shade = vec3(0.72, 0.79, 0.92);
	vec3 lit = vec3(0.985, 0.99, 1.0);
	vec3 col = mix(shade, lit, 0.35 + 0.45 * billow + 0.2 * big);
	// 경계 가장자리는 살짝 밝게(햇빛 받은 테두리)
	col = mix(col, vec3(1.0), (1.0 - cover) * cover * 1.2);
	COLOR = vec4(col, cover);
}
