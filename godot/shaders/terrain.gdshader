// 섬 바닥 전체를 그래픽 카드에서 한 번에 그림
// 칸마다 지형 종류(splat 텍스처)를 부드럽게 보간 + 노이즈로 경계를 불규칙하게 → 칸 모양(바둑판)이 안 보임
shader_type canvas_item;

uniform sampler2D splat_a : filter_linear;   // R 모래, G 바다, B 민물
uniform sampler2D splat_b : filter_linear;   // R 숲바닥, G 꽃풀, B 돌길
uniform sampler2D splat_c : filter_linear;   // R 바위, G 바다 깊이
// 폰은 한 번에 쓸 수 있는 그림 수가 적음 → 바닥 그림은 묶음 두 장으로 (따로 넣으면 물이 하얗게 나옴). 여기 sampler 는 7장을 넘기지 말 것
uniform sampler2DArray ground_a : repeat_enable, filter_linear_mipmap;   // 0 풀 1 꽃풀 2 숲 3 흙길
uniform sampler2DArray ground_b : repeat_enable, filter_linear_mipmap;   // 0 모래 1 물 2 바위
uniform sampler2D tex_noise : repeat_enable, filter_linear_mipmap;
uniform float b_px = 512.0;      // ground_b 한 장의 크기 (눈 섬은 400)
uniform float lake_layer = 1.0;  // 호수 그림 (눈 섬은 3 = 얼음)
uniform float relief = 0.14;       // 땅의 높낮이 느낌 세기
uniform float rich = 0.0;         // 세기. 풀밭을 짙은 풀·마른 풀로 얼룩얼룩 섞음 (첫 섬, ground_a 5장)
uniform float forest_mix = 0.2;  // 숲 바닥 진하기 (안개 해안은 1 = 오아시스 풀밭)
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
	vec2 tuv = p / b_px;                          // 질감 1px = 기본 0.5px
	float n1 = texture(tex_noise, p / 900.0).r;
	float n2 = texture(tex_noise, p / 260.0 + vec2(0.37, 0.71)).r;
	float nz = n1 * 0.7 + n2 * 0.3;

	// 픽셀 바닥 그림 4장 (400점짜리). 색은 그림 그대로
	vec2 guv = p / 400.0;
	vec3 col = texture(ground_a, vec3(guv, 0.0)).rgb;
	vec2 gd = dFdx(guv); vec2 ge = dFdy(guv);
	if (rich > 0.0) {      // 같은 풀밭이라도 군데군데 마른 풀, 짙은 풀
		vec2 pp = floor(p * 2.0) / 2.0;
		float soft = (1.0 - rich) * 0.09;      // 모래·눈은 경계를 부드럽게
		float m1 = texture(tex_noise, pp / 2300.0 + vec2(0.13, 0.52)).r * 0.75 + n2 * 0.25;
		float m2 = texture(tex_noise, pp / 2900.0 + vec2(0.61, 0.08)).r * 0.72 + n2 * 0.28;
		col = mix(col, textureGrad(ground_a, vec3(guv, 4.0), gd, ge).rgb, rich * 0.75 * smoothstep(0.53 - soft, 0.60 + soft, m1));
		col = mix(col, textureGrad(ground_a, vec3(guv, 1.0), gd, ge).rgb, rich * 0.85 * smoothstep(0.53 - soft, 0.59 + soft, m2));
	}
	col = mix(col, texture(ground_a, vec3(guv, 1.0)).rgb, edge(b.r, nz, 0.3));
	col = mix(col, texture(ground_a, vec3(guv, 2.0)).rgb, forest_mix * edge(a.a, nz, 0.3));   // 숲 바닥은 은은하게 (진하면 그림자 얼룩처럼 보임)
	col = mix(col, texture(ground_a, vec3(guv, 3.0)).rgb, edge(b.g, nz * 0.6 + 0.4 * texture(tex_noise, floor(p * 2.0) / 2.0 / 90.0).r, 0.025));
	col = mix(col, texture(ground_b, vec3(tuv * 0.8, 2.0)).rgb, edge(b.b, nz, 0.12));   // 바위 땅 바닥 (자갈·이끼)

	// 땅의 높낮이: 완만한 언덕처럼 왼쪽 위 비탈은 밝고 오른쪽 아래 비탈은 어두움
	vec2 hd = vec2(70.0, 90.0);
	float h0 = textureLod(tex_noise, (p - hd) / 2600.0, 3.0).r - textureLod(tex_noise, (p + hd) / 2600.0, 3.0).r;
	float slope = clamp(h0 * 2.2, -1.0, 1.0) * relief;
	col *= 1.0 - slope * vec3(1.0, 0.9, 0.75);

	// 모래 (해변)
	// 바다와 맞닿는 곳은 늘 모래 (풀이 바다 끝에 묻어 나오지 않게 바다 쪽으로 모래를 넓혀 깖)
	float ws = edge(clamp(a.r + a.g * 2.2, 0.0, 1.0), nz, 0.05);   // 번지지 않고 또렷한 모래밭 가장자리
	col = mix(col, texture(ground_b, vec3(tuv, 0.0)).rgb, ws);

	// 민물 (천천히 흐름)
	float lk = clamp(a.b + a.g * smoothstep(0.02, 0.2, a.b), 0.0, 1.0);   // 강어귀: 민물이 바다까지 이어지게
	float wl = edge(lk, nz, 0.1);
	vec3 lake = texture(ground_b, vec3(tuv + (lake_layer < 1.5 ? vec2(TIME * 0.004, TIME * 0.002) : vec2(0.0)), lake_layer)).rgb;
	col = mix(col, lake, wl);

	// 바다: 해안은 밝은 청록, 멀수록 짙은 파랑
	float wsea = edge(a.g, nz, 0.08);
	vec3 seatex = texture(ground_b, vec3(tuv + vec2(TIME * 0.003, TIME * 0.0015), 1.0)).rgb;
	// 지도 끝에서 바다 색이 뚝 끊기지 않게 가장자리로 갈수록 깊은 색
	vec2 em = min(suv, 1.0 - suv);
	float deep = max(b.a, 1.0 - smoothstep(0.0, 0.07, min(em.x, em.y)));
	vec3 seacol = mix(seatex, seatex * vec3(0.55, 0.7, 0.85), smoothstep(0.0, 1.0, deep));
	col = mix(col, seacol, wsea);

	// 물가 거품 (바다·민물 경계에서 출렁임)
	float shore = a.g + (nz - 0.5) * 0.42;
	float foam = 1.0 - smoothstep(0.0, 0.07, abs(shore - 0.5 + 0.06 * sin(TIME * 1.3 + nz * 9.0)));
	col = mix(col, vec3(1.0), foam * 0.55 * (1.0 - smoothstep(0.05, 0.3, a.b)));   // 강어귀엔 물결선 없음
	float lshore = lk + (nz - 0.5) * 0.42;
	float lfoam = 1.0 - smoothstep(0.0, 0.05, abs(lshore - 0.5));
	col = mix(col, vec3(0.92, 0.98, 1.0), lfoam * 0.35 * (1.0 - smoothstep(0.1, 0.4, a.g)));

	// 물 반짝임: 물결 위 작은 점들이 제각각 켜졌다 꺼짐 (2px 칸, 얼음에는 없음)
	float wet = max(wsea, lake_layer < 1.5 ? wl * 0.8 : 0.0);
	if (wet > 0.5) {
		vec2 g = floor(p / vec2(26.0, 15.0));
		float h = fract(sin(dot(g, vec2(127.1, 311.7))) * 43758.5453);
		float h2 = fract(h * 91.7);
		vec2 f = floor((p - g * vec2(26.0, 15.0) - vec2(6.0 + 12.0 * h2, 5.0 + 4.0 * fract(h * 37.3))) / 1.5);
		float tw = smoothstep(0.55, 1.0, sin(TIME * (0.9 + h2) + h * 40.0)) * step(0.62, h + n1 * 0.35);
		float star = step(abs(f.x) + abs(f.y) * 2.0, 3.0);
		col += vec3(1.0, 0.98, 0.88) * star * tw * 0.55 * wet;
	}

	COLOR = vec4(col, 1.0);
}
