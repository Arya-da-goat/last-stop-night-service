shader_type spatial;
render_mode unshaded;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform vec3 inspection_tint = vec3(1.0);
void fragment() {
	ALBEDO = texture(atlas, UV).rgb * COLOR.rgb * inspection_tint;
}
