// 섬 화면 전체의 빛: 색감 + 지나가는 구름 그늘 + 왼쪽 위에서 드는 햇살 (글자·단추는 위층이라 영향 없음)
shader_type canvas_item;
uniform sampler2D scr : hint_screen_texture, filter_linear;
uniform sampler2D cloud : repeat_enable, filter_linear;
uniform vec2 org;                  // 화면 왼쪽 위의 세계 좌표
uniform vec2 span = vec2(1280.0, 720.0);     // 화면에 보이는 세계 크기
uniform float sat = 1.06;
uniform float con = 1.05;
uniform vec3 cool = vec3(-0.02, 0.0, 0.03);
uniform vec3 warm = vec3(0.035, 0.02, -0.015);
uniform vec3 sun = vec3(1.10, 1.055, 0.95);     // 볕 드는 곳
uniform vec3 shade = vec3(0.80, 0.875, 0.95);    // 구름 그늘
uniform float rays = 0.13;

void fragment() {
	vec3 c = texture(scr, SCREEN_UV).rgb;
	float l = dot(c, vec3(0.299, 0.587, 0.114));
	c = mix(vec3(l), c, sat);
	c = (c - 0.5) * con + 0.5;
	c += cool * (1.0 - smoothstep(0.1, 0.55, l)) + warm * smoothstep(0.45, 0.95, l);
	// 구름 그늘: 땅에 붙어서 천천히 오른쪽 아래로 흘러감 (납작하게 눌러 땅에 누운 모양)
	vec2 w = org + SCREEN_UV * span;
	vec2 q = vec2(w.x, w.y * 1.9) / 5200.0 - TIME * vec2(0.0032, 0.0021);
	float n = texture(cloud, q).r * 0.82 + texture(cloud, q * 2.3 + TIME * 0.001).r * 0.18;
	float dark = smoothstep(0.49, 0.68, n);
	c *= mix(sun, shade, dark);
	// 햇살: 왼쪽 위에서 비스듬히 드는 옅은 빛줄기, 그늘에서는 사라짐
	float a = SCREEN_UV.x * 1.5 - SCREEN_UV.y * 0.62;
	float r = texture(cloud, vec2(a * 0.55 + TIME * 0.003, 0.37)).r * 0.6 + texture(cloud, vec2(a * 1.4 - TIME * 0.004, 0.81)).r * 0.4;
	float fall = clamp(1.15 - length(SCREEN_UV * vec2(0.9, 1.0)), 0.0, 1.0);
	c += vec3(1.0, 0.92, 0.68) * smoothstep(0.46, 0.72, r) * fall * rays * (1.0 - dark * 0.7);
	// 화면 끝은 아주 조금 어둡게
	vec2 e = SCREEN_UV - 0.5;
	c *= 1.0 - dot(e, e) * 0.22;
	COLOR = vec4(clamp(c, 0.0, 1.0), 1.0);
}
