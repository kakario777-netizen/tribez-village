// 안개 해안의 바다 안개: 4px 칸으로 끊어 세 단계로만 흐려짐 (픽셀 그림과 결을 맞춤). 바다는 짙고 뭍으로 갈수록 옅음
shader_type canvas_item;

uniform sampler2D land : filter_linear;       // 육지 1 / 바다 0
uniform float map_n = 108.0;
uniform float ox = 0.0;
uniform float oy = 70.0;
uniform float power = 1.0;                    // 1 처음, 0.5 구멍을 막은 뒤, 0 걷힘

varying vec2 wpos;

void vertex() { wpos = VERTEX; }

float h2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vn(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(h2(i), h2(i + vec2(1.0, 0.0)), f.x), mix(h2(i + vec2(0.0, 1.0)), h2(i + vec2(1.0, 1.0)), f.x), f.y);
}

void fragment() {
	vec2 p = floor(wpos / 4.0) * 4.0;
	float u = (p.x - ox) / 32.0;
	float v = (p.y - oy) / 16.0;
	vec2 suv = vec2((u + v) * 0.5, (v - u) * 0.5) / map_n;
	float ld = 0.0;
	if (suv.x > 0.0 && suv.y > 0.0 && suv.x < 1.0 && suv.y < 1.0) ld = smoothstep(0.15, 0.85, texture(land, suv).r);
	vec2 q = vec2(p.x, p.y * 2.0);
	vec2 dr = vec2(TIME * 0.018, 0.0);      // 천천히 흘러감
	float n = vn(q / 330.0 + dr) * 0.55 + vn(q / 150.0 + dr * 1.7) * 0.3 + vn(q / 70.0 + dr * 2.4) * 0.15;
	n += (1.0 - ld) * 0.02 - ld * 1.0;      // 뭍에는 안 덮음
	float edge = 0.86 - power * 0.52;       // 이 값보다 짙은 곳만 보임
	float s = step(edge, n) * 0.30 + step(edge + 0.09, n) * 0.22 + step(edge + 0.18, n) * 0.18;
	COLOR = vec4(0.95, 0.97, 0.98, s);
}
