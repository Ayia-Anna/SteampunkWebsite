struct VertexAttributes {
	vec3 position;
	vec2 uv;
#ifdef SHADING_MODEL_FOLIAGE
	vec2 root;
	float height;
	float phase;
#endif
};

#ifdef SHADING_MODEL_FOLIAGE
VertexAttributes apply_wind(VertexAttributes a, mat4 model, float time) {
	vec2 dir = wind_direction / max(length(wind_direction), 0.0001);
	vec2 pivot = (model * vec4(a.root.x, root_y, a.root.y, 1.0)).xz;
	float phase = dot(pivot, vec2(1.7,2.3)) + a.phase * TAU;
	float t = time * wind_speed;
	float wave = sin(t + phase) + 0.35 * sin(1.83*t + phase*1.37);
	float ripple = sin(5.4*t + phase + dot(a.position,vec3(8.0,6.0,9.0)));
	vec2 shift = dir * (wave + flutter * ripple) * wind_strength * a.height * a.height;
	a.position += inverse(mat3(model)) * vec3(shift.x,0.0,shift.y);
	return a;
}
#endif

void vertex() {
	VertexAttributes a;
	a.position = VERTEX;
	a.uv = UV;
#ifdef SHADING_MODEL_FOLIAGE
	a.root = vec2(0.0);
	a.height = clamp((VERTEX.y-root_y)/max(plant_height,0.001),0.0,1.0);
	a.phase = 0.0;
	if (wind_data == 1) {
		a.root = CUSTOM0.xy;
		a.height = COLOR.a;
	} else if (wind_data == 2) {
		a.root = CUSTOM1.xy;
		a.height = clamp(CUSTOM1.z,0.0,1.0);
		a.phase = CUSTOM1.w;
	}
	if (wind_strength > 0.0 && wind_speed > 0.0) {
		a = apply_wind(a, MODEL_MATRIX, TIME);
	}
#endif
#ifdef DETAIL_ENABLE_ON
#ifdef DETAIL_UV_CHANNEL_UV1
	detail_uv = a.uv;
#else
#ifdef DETAIL_UV_CHANNEL_UV2
	vec2 channel = UV2;
#elif defined(DETAIL_UV_CHANNEL_UV3)
	vec2 channel = CUSTOM0.xy;
#else
	vec2 channel = CUSTOM0.zw;
#endif
	float angle = radians(detail_uv_rotation);
	vec2 axis = vec2(cos(angle),sin(angle));
	detail_uv = mat2(axis,vec2(-axis.y,axis.x)) * (channel-detail_uv_pivot) + detail_uv_pivot;
#endif
	detail_uv = detail_uv * detail_tiling_offset.xy + detail_tiling_offset.zw;
#endif
	VERTEX = a.position;
	UV = a.uv * tiling_offset.xy + tiling_offset.zw;
}
