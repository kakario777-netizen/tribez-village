// 아직 안 연 땅을 덮는 안개
// 경계에서 약 2.5칸까지는 구름 없이 '반투명하게 흐리게'(뒤 그림을 번지게)만 하고,
// 그 안쪽(약 3칸)부터 뿌연 구름이 서서히 짙어져 6~7칸이면 거의 덮임. 연 땅과 바다엔 안 덮임
shader_type canvas_item;

uniform sampler2D unlocked : filter_linear;   // 열린 땅 1 / 잠긴 땅 0 (칸 단위)
uniform sampler2D soft : filter_linear;       // 연 땅에서의 칸 거리 / DMAX
uniform sampler2D land : filter_linear;       // 육지 1 / 바다 0
uniform sampler2D tex_noise : repeat_enable, filter_linear_mipmap;
uniform sampler2D screen_tex : hint_screen_texture, filter_linear;
uniform float map_n = 384.0;
uniform float ox = 12288.0;
uniform float oy = 70.0;
uniform float dmax = 16.0;
uniform float blur_px = 5.0;      // 흐림 반경 (화면 픽셀)

varying vec2 wpos;

void vertex() {
	wpos = VERTEX;
}

vec3 blur(vec2 uv, vec2 px) {
	vec3 c = texture(screen_tex, uv).rgb * 0.2;
	float w = 0.2;
	for (int i = 0; i < 8; i++) {
		float a = float(i) * 0.785398;
		vec2 o = vec2(cos(a), sin(a));
		c += texture(screen_tex, uv + o * px * blur_px).rgb * 0.06;
		c += texture(screen_tex, uv + o * px * blur_px * 2.2).rgb * 0.04;
		w += 0.1;
	}
	return c / w;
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
		float d = texture(soft, suv).r * dmax;          // 연 땅에서 몇 칸
		float landm = smoothstep(0.25, 0.75, texture(land, suv).r);
		float n1 = texture(tex_noise, p / 1800.0 + vec2(TIME * 0.0035, TIME * 0.0015)).r;
		float n2 = texture(tex_noise, p / 600.0 + vec2(-TIME * 0.005, TIME * 0.0025)).r;
		float n3 = texture(tex_noise, p / 240.0 + vec2(TIME * 0.008, -TIME * 0.002)).r;
		float wisp = n1 * 0.58 + n2 * 0.32 + n3 * 0.10;
		// 1) 경계 바로 안쪽: 흐림만 (경계선에서 0 → 한 칸 안에서 다 흐려짐)
		float haze = smoothstep(0.5, 1.1, d) * landm;
		// 2) 약 3칸 안쪽부터 구름, 6~7칸이면 거의 덮임 (가장자리는 결 따라 들쭉날쭉)
		float cloud = smoothstep(2.8, 6.5, d + (wisp - 0.5) * 2.4) * landm;
		float dens = 0.80 + 0.14 * smoothstep(0.3, 0.75, wisp);
		float ca = cloud * dens;
		vec3 fogc = mix(vec3(0.86, 0.89, 0.93), vec3(0.98, 0.985, 0.99), smoothstep(0.25, 0.8, wisp));
		if (haze < 0.01) {
			COLOR = vec4(0.0);
		} else {
			vec3 b = ca < 0.98 ? blur(SCREEN_UV, SCREEN_PIXEL_SIZE) : fogc;
			b = mix(b, vec3(0.93, 0.95, 0.97), 0.16);    // 살짝 뿌옇게
			vec3 col = mix(b, fogc, ca);
			COLOR = vec4(col, max(haze * 0.92, ca));
		}
	}
}
