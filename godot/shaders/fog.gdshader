// 아직 안 연 땅을 덮는 뿌연 안개 (원작처럼 하얗게 흐릿한 느낌)
// 연 땅에는 절대 안 덮이고, 경계에서 잠긴 땅 안쪽으로 몇 칸에 걸쳐 서서히 짙어짐
shader_type canvas_item;

uniform sampler2D unlocked : filter_linear;   // 열린 땅 1 / 잠긴 땅 0 (칸 단위)
uniform sampler2D soft : filter_linear;       // 위 값을 넓게 흐린 것 (경계 안쪽으로 서서히)
uniform sampler2D land : filter_linear;       // 육지 1 / 바다 0 (바다엔 안개 없음)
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
	if (suv.x < 0.0 || suv.y < 0.0 || suv.x > 1.0 || suv.y > 1.0) {
		COLOR = vec4(0.0);
	} else {
		float ul = texture(unlocked, suv).r;
		float sm = texture(soft, suv).r;
		// 천천히 흐르는 안개 결
		float n1 = texture(tex_noise, p / 1800.0 + vec2(TIME * 0.0035, TIME * 0.0015)).r;
		float n2 = texture(tex_noise, p / 600.0 + vec2(-TIME * 0.005, TIME * 0.0025)).r;
		float n3 = texture(tex_noise, p / 240.0 + vec2(TIME * 0.008, -TIME * 0.002)).r;
		float wisp = n1 * 0.58 + n2 * 0.32 + n3 * 0.10;
		// 잠긴 땅 안쪽으로 들어갈수록 짙게 (경계 = sm 0.5 근처는 거의 투명)
		float depth = clamp((0.5 - sm) / 0.42, 0.0, 1.0);
		float cover = smoothstep(0.0, 1.0, depth + (wisp - 0.5) * 0.35);
		cover *= 1.0 - smoothstep(0.35, 0.5, ul);        // 연 땅에는 안 덮임
		cover *= smoothstep(0.25, 0.75, texture(land, suv).r);   // 바다는 맑게
		float dens = 0.80 + 0.14 * smoothstep(0.3, 0.75, wisp);  // 아주 짙어도 바닥이 살짝 비침
		vec3 col = mix(vec3(0.86, 0.89, 0.93), vec3(0.98, 0.985, 0.99), smoothstep(0.25, 0.8, wisp));
		COLOR = vec4(col, cover * dens);
	}
}
