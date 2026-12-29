// 안개 해안의 바다 안개: 4px 칸으로 끊어 세 단계로만 흐려짐 (픽셀 그림과 결을 맞춤). 바다는 짙고 뭍으로 갈수록 옅음
shader_type canvas_item;

uniform sampler2D land : filter_linear;       // 육지 1 / 바다 0
uniform sampler2D noise : repeat_enable, filter_linear;
uniform float map_n = 108.0;
uniform float ox = 0.0;
uniform float oy = 70.0;
uniform float power = 1.0;                    // 1 처음, 0.5 구멍을 막은 뒤, 0 걷힘

varying vec2 wpos;

void vertex() { wpos = VERTEX; }

void fragment() {
	vec2 p = floor(wpos / 4.0) * 4.0;
	float u = (p.x - ox) / 32.0;
	float v = (p.y - oy) / 16.0;
	vec2 suv = vec2((u + v) * 0.5, (v - u) * 0.5) / map_n;
	float ld = 0.0;
	if (suv.x > 0.0 && suv.y > 0.0 && suv.x < 1.0 && suv.y < 1.0) ld = smoothstep(0.15, 0.85, texture(land, suv).r);
	vec2 q = vec2(p.x, p.y * 2.0);
	float n = texture(noise, q / 2600.0 + vec2(TIME * 0.0040, 0.0)).r * 0.62 + texture(noise, q / 1100.0 - vec2(TIME * 0.0065, TIME * 0.0020)).r * 0.38;
	float k = clamp((n - 0.5) * 2.4 + 0.5, 0.0, 1.0);
	float edge = 1.0 - power * mix(0.92, 0.10, ld);          // 이 값보다 짙은 곳만 보임
	float s = step(edge, k) + step(edge + 0.16, k) + step(edge + 0.32, k);
	COLOR = vec4(0.95, 0.97, 0.98, s * 0.17);
}
