struct SurfaceAttributes {
	vec3 albedo;
	float opacity;
	vec3 normal_ts;
	float roughness;
	float metallic;
	vec4 mesh;
	vec3 emission;
#ifdef SHADING_MODEL_FOLIAGE
	float transmission;
#elif defined(SHADING_MODEL_CLEARCOAT)
	vec2 coat;
#endif
};

// Forward+ uses a 4x4 transparent black texture for unbound samplers.
vec4 packed_data(sampler2D tex, vec2 uv, vec4 fallback) {
	vec4 data = texture(tex,uv);
	return (textureSize(tex,0) == ivec2(4) && data == vec4(0.0)) ? fallback : data;
}

vec3 decode_normal(vec2 rg, float strength) {
	vec2 xy = (rg*2.0-1.0)*strength;
	return normalize(vec3(xy,sqrt(max(0.0,1.0-dot(xy,xy)))));
}

SurfaceAttributes read_surface(vec2 uv) {
	SurfaceAttributes s;
	vec4 base = texture(main_tex,uv)*color;
	vec4 data = packed_data(material_tex,uv,vec4(0.5,0.5,1,0));
	s.albedo = base.rgb;
	s.opacity = clamp(base.a * alpha_intensity,0.0,1.0);
	s.normal_ts = decode_normal(data.rg,normal_intensity);
	s.roughness = clamp(data.b*roughness_intensity,0.04,1.0);
	s.metallic = clamp(data.a*metallic_intensity,0.0,1.0);
	s.mesh = packed_data(mesh_data_tex,uv,vec4(0.5,1,0,0));
	s.mesh.r = clamp(0.5+(s.mesh.r-0.5)*curvature_intensity,0.0,1.0);
	s.mesh.g = clamp(mix(1.0,s.mesh.g,ao_intensity),0.0,1.0);
	vec4 glow = texture(emission_tex,uv);
	s.emission = glow.rgb * glow.a * emission_color.rgb * emission_intensity;
#ifdef SHADING_MODEL_FOLIAGE
	s.transmission = 1.0 - s.mesh.b * thickness_strength;
#elif defined(SHADING_MODEL_CLEARCOAT)
	vec2 layer = texture(coat_tex,uv).rg;
	s.coat = vec2(coat_amount*layer.r,max(0.04,coat_roughness*layer.g));
#endif
	return s;
}

#ifdef DETAIL_ENABLE_ON
float detail_mask(vec4 paint, vec4 mesh, float up) {
#ifdef DETAIL_MASK_TYPE_VERTEX_R
	return paint.r;
#elif defined(DETAIL_MASK_TYPE_VERTEX_G)
	return paint.g;
#elif defined(DETAIL_MASK_TYPE_VERTEX_B)
	return paint.b;
#elif defined(DETAIL_MASK_TYPE_VERTEX_A)
	return paint.a;
#elif defined(DETAIL_MASK_TYPE_MESH_R)
	return mesh.r;
#elif defined(DETAIL_MASK_TYPE_MESH_G)
	return mesh.g;
#elif defined(DETAIL_MASK_TYPE_MESH_B)
	return mesh.b;
#elif defined(DETAIL_MASK_TYPE_MESH_A)
	return mesh.a;
#else
	return smoothstep(up_threshold-up_softness,up_threshold+up_softness,up);
#endif
}

SurfaceAttributes blend_detail(SurfaceAttributes s, vec2 uv, float mask) {
	vec4 layer = texture(detail_main_tex,uv);
	vec4 data = packed_data(detail_material_tex,uv,vec4(0.5,0.5,1,0));
	float w = mask * layer.a;
	s.albedo = mix(s.albedo,layer.rgb,w);
	vec3 n = decode_normal(data.rg,detail_normal_intensity);
	s.normal_ts = normalize(vec3(s.normal_ts.xy+n.xy*w,max(0.001,s.normal_ts.z*mix(1.0,n.z,w))));
	s.roughness = mix(s.roughness,clamp(data.b*detail_roughness_intensity,0.04,1.0),w);
	s.metallic = mix(s.metallic,clamp(data.a*detail_metallic_intensity,0.0,1.0),w);
	return s;
}
#endif

void fragment() {
	SurfaceAttributes s = read_surface(UV);
#ifndef CULL_MODE_BACK
	// Forward+ already reverses the interpolated normal for back faces.
	if (!FRONT_FACING && !flip_back_normal) {
		NORMAL = -NORMAL;
	}
#endif
#ifdef DETAIL_ENABLE_ON
	float up = (mat3(INV_VIEW_MATRIX)*NORMAL).y;
	s = blend_detail(s,detail_uv,detail_mask(COLOR,s.mesh,up));
#endif
#ifdef ALPHA_CLIP_ENABLE_ON
	float threshold = alpha_cutoff;
	if (alpha_dither) {
		float noise = fract(52.982 * fract(dot(floor(FRAGCOORD.xy),vec2(0.06711056,0.00583715))));
		threshold = clamp(threshold+noise-0.5,0.00001,1.0);
	}
	if (s.opacity < threshold) { discard; }
#endif
#ifdef SURFACE_TYPE_TRANSPARENT
	ALPHA = s.opacity;
#endif
	vec3 mapped = mat3(TANGENT,BINORMAL,NORMAL)*s.normal_ts;
	mapped = dot(mapped,mapped)>0.00001 ? normalize(mapped) : NORMAL;
#ifdef SHADING_MODEL_FOLIAGE
	leaf_transmission = s.transmission;
#elif defined(SHADING_MODEL_CLEARCOAT)
	coat_normal = normalize(mix(NORMAL,mapped,coat_normal_strength));
	coat_layer = s.coat;
	CLEARCOAT = s.coat.x;
	CLEARCOAT_ROUGHNESS = s.coat.y;
#endif
	NORMAL = mapped;
	ALBEDO = s.albedo;
	ROUGHNESS = s.roughness;
	METALLIC = s.metallic;
	AO = s.mesh.g;
	EMISSION = s.emission;
}
