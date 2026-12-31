// 섬 지도 바다: 게임 속 바다 그림을 그대로 깔고 가운데는 밝게, 가장자리는 깊게
shader_type canvas_item;
uniform vec2 size = vec2(1000.0, 500.0);
uniform sampler2DArray tex_sea : repeat_enable, filter_linear_mipmap;
void fragment() {
	vec2 p = UV * size;
	vec3 c = texture(tex_sea, vec3(p / 330.0 + vec2(TIME * 0.006, TIME * 0.003), 1.0)).rgb;
	vec2 e = UV - 0.5;
	c = mix(c * vec3(0.92, 1.03, 1.06), c * vec3(0.38, 0.55, 0.72), smoothstep(0.12, 0.62, length(e)));
	// 얇은 물결 하이라이트
	float s = sin(p.x * 0.045 + sin(p.y * 0.06 + TIME * 0.5) * 1.6 + TIME * 0.3) * sin(p.y * 0.09 - TIME * 0.25);
	c += vec3(0.10, 0.14, 0.14) * smoothstep(0.93, 1.0, s);
	COLOR = vec4(c, 1.0);
}
