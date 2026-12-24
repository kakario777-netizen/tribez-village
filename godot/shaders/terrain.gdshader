// 섬 바닥 전체를 그래픽 카드에서 한 번에 그림
// 칸마다 지형 종류(splat 텍스처)를 부드럽게 보간 + 노이즈로 경계를 불규칙하게 → 칸 모양(바둑판)이 안 보임
shader_type canvas_item;

uniform sampler2D splat_a : filter_linear;   // R 모래, G 바다, B 민물
uniform sampler2D splat_b : filter_linear;   // R 숲바닥, G 꽃풀, B 돌길
uniform sampler2D splat_c : filter_linear;   // R 바위, G 바다 깊이
uniform sampler2D unlocked : filter_linear;  // 열린 땅 1, 잠긴 땅 0
uniform float grid_mode = 0.0;   // 1: 건물 숨기기 모드 주황 격자
uniform sampler2D tex_grass : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_flower : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_forest : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_sand : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_water : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_sea : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_path : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_rock : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_macro : repeat_enable, filter_linear_mipmap;
uniform sampler2D tex_noise : repeat_enable, filter_linear_mipmap;
uniform float map_n = 384.0;
uniform float ox = 12288.0;
uniform float oy = 70.0;

varying vec2 wpos;

vec2 isot(vec2 q) {   // 화면 → 정마름모 칸 좌표
	float u = (q.x - ox) / 32.0;
	float v = (q.y - oy) / 16.0;
	return vec2((u + v) * 0.5, (v - u) * 0.5);
}

void vertex() {
	wpos = VERTEX;   // 노드가 원점에 있으므로 정점 좌표 = 세계 좌표(기본 px)
}

float edge(float w, float n, float soft) {
	return smoothstep(0.5 - soft, 0.5 + soft, w + (n - 0.5) * 0.42);
}

void fragment() {
	vec2 p = wpos;
	vec2 t = isot(p);   // 네모 칸 좌표   // 칸 좌표
	vec2 suv = t / map_n;
	vec3 sa3 = texture(splat_a, suv).rgb;
	vec3 sb3 = texture(splat_b, suv).rgb;
	vec3 sc3 = texture(splat_c, suv).rgb;
	if (suv.x < 0.0 || suv.y < 0.0 || suv.x > 1.0 || suv.y > 1.0) {
		sa3 = vec3(0.0, 1.0, 0.0); sb3 = vec3(0.0); sc3 = vec3(0.0, 1.0, 0.0);
	}
	// 예전 이름으로 맞춤: a = (모래, 바다, 민물, 숲), b = (꽃, 길, 바위, 깊이)
	vec4 a = vec4(sa3, sb3.r);
	vec4 b = vec4(sb3.g, sb3.b, sc3.r, sc3.g);
	vec2 tuv = p / 512.0;                          // 질감 1px = 기본 0.5px
	float n1 = texture(tex_noise, p / 900.0).r;
	float n2 = texture(tex_noise, p / 260.0 + vec2(0.37, 0.71)).r;
	float nz = n1 * 0.7 + n2 * 0.3;

	// 풀밭 + 큰 얼룩 (23도 돌려 3.7배 크게 → 반복 무늬 깨기)
	vec3 col = texture(tex_grass, tuv).rgb;
	float ca = 0.92050, sa = 0.39073;
	vec2 mp = vec2(ca * p.x + sa * p.y, -sa * p.x + ca * p.y) / (512.0 * 3.7);
	vec4 mc = texture(tex_macro, mp);
	col = mix(col, mc.rgb, mc.a);
	col = mix(col, texture(tex_flower, tuv).rgb, edge(b.r, nz, 0.2));
	col = mix(col, mix(col, texture(tex_forest, tuv).rgb, 0.22), edge(a.a, nz, 0.3));   // 숲 바닥은 은은하게 (진하면 그림자 얼룩처럼 보임)
	col = mix(col, texture(tex_path, tuv).rgb, edge(b.g, nz, 0.12));
	// 원작처럼 연두 대신 진하고 깊은 풀색 (길은 덜 바뀌게)
	vec3 deep = col * vec3(0.80, 0.86, 0.72);
	deep = mix(vec3(dot(deep, vec3(0.3, 0.59, 0.11))), deep, 0.80) * vec3(1.0, 0.985, 0.93);   // 형광 느낌을 가라앉혀 건물이 돋보이게
	col = mix(deep, mix(vec3(dot(col, vec3(0.3, 0.59, 0.11))), col, 0.78) * vec3(1.0, 0.97, 0.90), edge(b.g, nz, 0.12));
	col = mix(col, texture(tex_rock, tuv * 0.8).rgb, edge(b.b, nz, 0.12));   // 바위 땅 바닥 (자갈·이끼)

	// 모래 (해변)
	float ws = edge(a.r, nz, 0.14);
	col = mix(col, texture(tex_sand, tuv).rgb, ws);

	// 민물 (천천히 흐름)
	float wl = edge(a.b, nz, 0.1);
	vec3 lake = texture(tex_water, tuv + vec2(TIME * 0.004, TIME * 0.002)).rgb;
	col = mix(col, lake, wl);

	// 바다: 해안은 밝은 청록, 멀수록 짙은 파랑
	float wsea = edge(a.g, nz, 0.08);
	vec3 seatex = texture(tex_sea, tuv + vec2(TIME * 0.003, TIME * 0.0015)).rgb;
	vec3 seacol = mix(seatex, seatex * vec3(0.55, 0.7, 0.85), smoothstep(0.0, 1.0, b.a));
	col = mix(col, seacol, wsea);

	// 물가 거품 (바다·민물 경계에서 출렁임)
	float shore = a.g + (nz - 0.5) * 0.42;
	float foam = 1.0 - smoothstep(0.0, 0.07, abs(shore - 0.5 + 0.06 * sin(TIME * 1.3 + nz * 9.0)));
	col = mix(col, vec3(1.0), foam * 0.55);
	float lshore = a.b + (nz - 0.5) * 0.42;
	float lfoam = 1.0 - smoothstep(0.0, 0.05, abs(lshore - 0.5));
	col = mix(col, vec3(0.92, 0.98, 1.0), lfoam * 0.35);

	// 잠긴 땅: 살짝 어둡고 탁하게 + 경계선
	float land = 1.0 - wsea;
	float ul = texture(unlocked, suv).r;
	float open_ = smoothstep(0.42, 0.58, ul);
	vec3 dull = mix(vec3(dot(col, vec3(0.3, 0.59, 0.11))), col, 0.65) * 0.74;
	float fw = max(fwidth(ul), 1e-4);
	float line = 1.0 - clamp(abs(ul - 0.5) / fw - 0.6, 0.0, 1.0);
	float dash = step(0.0, sin((p.x + p.y * 2.0) * 0.18));
	// 건물 숨기기(배치 보기) 모드: 원작처럼 열린 땅에 주황 격자 (칸마다 밝기 번갈아, 칸 사이 진한 줄)
	if (grid_mode > 0.5) {
		float op = open_ * land * (1.0 - wl);
		vec2 tc = isot(p);
		vec2 fr = fract(tc);
		float chk = mod(floor(tc.x) + floor(tc.y), 2.0);
		float gap = 1.0 - step(0.05, fr.x) * step(0.05, fr.y) * step(fr.x, 0.95) * step(fr.y, 0.95);
		vec3 org = mix(vec3(0.84, 0.47, 0.20), vec3(0.92, 0.58, 0.28), chk);
		org = mix(org, vec3(0.66, 0.33, 0.12), gap * 0.75);
		col = mix(col, mix(col * vec3(1.05, 0.72, 0.45), org, 0.7), op);
	}
	COLOR = vec4(col, 1.0);
}
