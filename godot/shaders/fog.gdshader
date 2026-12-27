// 아직 안 연 땅은 살짝 어둡게. 연 영토는 화면에서 반듯한 네모라 네모까지의 거리로 계산. 바다엔 안 덮음
shader_type canvas_item;

uniform vec4 rects[24];          // 연 영토 네모 (왼, 위, 오른, 아래) 기본 px
uniform int rect_n = 0;
uniform sampler2D land : filter_linear;       // 육지 1 / 바다 0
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
	vec2 suv = vec2((u + v) * 0.5, (v - u) * 0.5) / map_n;
	if (suv.x < 0.0 || suv.y < 0.0 || suv.x > 1.0 || suv.y > 1.0) {
		COLOR = vec4(0.0);
	} else {
		float d = 1e6;   // 연 땅 네모까지 거리 (px)
		for (int i = 0; i < rect_n; i++) {
			vec4 r = rects[i];
			vec2 q = max(max(r.xy - p, p - r.zw), vec2(0.0));
			d = min(d, length(q));
		}
		vec2 lm = texture(land, suv).rg;
		float landm = smoothstep(0.25, 0.75, lm.r);
		// 경계선에서 바로 한 단계, 안쪽으로 갈수록 조금 더
		float dark = smoothstep(0.0, 14.0, d) * 0.2 + smoothstep(14.0, 200.0, d) * 0.2 + smoothstep(260.0, 420.0, d) * 0.1;
		dark = mix(dark, smoothstep(0.0, 420.0, d) * 0.46, smoothstep(0.2, 0.8, lm.g));   // 바위산은 말뚝이 없으니 선 없이 서서히
		COLOR = vec4(0.04, 0.06, 0.03, dark * landm);
	}
}
