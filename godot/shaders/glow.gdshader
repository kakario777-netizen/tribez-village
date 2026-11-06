// 딸 수 있는 산딸기 덤불 뒤의 아주 은은한 빛 (천천히 숨 쉬듯)
shader_type canvas_item;
render_mode blend_add;
uniform vec4 tint : source_color = vec4(1.0, 0.9, 0.55, 1.0);
uniform float strength = 0.30;

void fragment() {
	vec2 p = UV * 2.0 - 1.0;
	p.y *= 1.6;                                   // 바닥에 깔린 납작한 타원
	float r = length(p);
	float a = smoothstep(1.0, 0.0, r);
	a *= a;
	float pulse = 0.82 + 0.18 * sin(TIME * 1.8 + VERTEX.x * 0.01);
	COLOR = vec4(tint.rgb * a * strength * pulse, 1.0);
}
