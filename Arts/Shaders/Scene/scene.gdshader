shader_type spatial;
#pragma shader_feature SURFACE_TYPE OPAQUE TRANSPARENT
#pragma shader_feature ALPHA_CLIP_ENABLE OFF ON
#pragma shader_feature CULL_MODE BACK FRONT ALL
#pragma shader_feature SHADING_MODEL DEFAULT FOLIAGE FABRIC CLEARCOAT
#pragma shader_feature DETAIL_ENABLE OFF ON
#pragma shader_feature DETAIL_MASK_TYPE VERTEX_R VERTEX_G VERTEX_B VERTEX_A MESH_R MESH_G MESH_B MESH_A UP
#pragma shader_feature DETAIL_UV_CHANNEL UV1 UV2 UV3 UV4

#ifdef CULL_MODE_BACK
render_mode cull_back;
#elif defined(CULL_MODE_FRONT)
render_mode cull_front;
#else
render_mode cull_disabled;
#endif

group_uniforms Surface;
#ifdef ALPHA_CLIP_ENABLE_ON
uniform float alpha_cutoff : hint_range(0,1) = 0.5;
uniform bool alpha_dither = false;
#endif
#ifndef CULL_MODE_BACK
uniform bool flip_back_normal = false;
#endif

group_uniforms Main;
uniform vec4 tiling_offset = vec4(1,1,0,0);
uniform sampler2D main_tex : source_color, hint_default_white;
uniform vec4 color : source_color = vec4(1.0);
uniform float alpha_intensity : hint_range(0,2) = 1.0;
uniform sampler2D material_tex : hint_default_transparent;
uniform float normal_intensity : hint_range(0,2) = 1.0;
uniform float roughness_intensity : hint_range(0,2) = 1.0;
uniform float metallic_intensity : hint_range(0,2) = 0.0;

group_uniforms MeshData;
uniform sampler2D mesh_data_tex : hint_default_transparent;
uniform float curvature_intensity : hint_range(0,2) = 1.0;
uniform float ao_intensity : hint_range(0,2) = 1.0;

group_uniforms Emission;
uniform sampler2D emission_tex : source_color, hint_default_transparent;
uniform vec4 emission_color : source_color = vec4(0,0,0,1);
uniform float emission_intensity : hint_range(0,16) = 1.0;

#ifdef DETAIL_ENABLE_ON
group_uniforms Detail;
#ifdef DETAIL_MASK_TYPE_UP
uniform float up_threshold : hint_range(-1,1) = 0.5;
uniform float up_softness : hint_range(0.001,1) = 0.25;
#endif
uniform vec4 detail_tiling_offset = vec4(1,1,0,0);
#ifndef DETAIL_UV_CHANNEL_UV1
uniform float detail_uv_rotation : hint_range(-180,180) = 0.0;
uniform vec2 detail_uv_pivot = vec2(0.5);
#endif
uniform sampler2D detail_main_tex : source_color, hint_default_white;
uniform sampler2D detail_material_tex : hint_default_transparent;
uniform float detail_normal_intensity : hint_range(0,2) = 1.0;
uniform float detail_roughness_intensity : hint_range(0,2) = 1.0;
uniform float detail_metallic_intensity : hint_range(0,2) = 1.0;
varying vec2 detail_uv;
#endif

#ifdef SHADING_MODEL_FOLIAGE
group_uniforms Foliage;
uniform vec3 transmission_color : source_color = vec3(1.0,0.94,0.55);
uniform float transmission_strength : hint_range(0,5) = 1.65;
uniform float transmission_wrap : hint_range(0,1) = 0.45;
uniform float scatter_power : hint_range(1,16) = 4.0;
uniform float thickness_strength : hint_range(0,1) = 1.0;
uniform int wind_data : hint_enum("Local Y","UV3 + Color A","Custom1") = 0;
uniform float root_y = 0.0;
uniform float plant_height : hint_range(0.01,20,0.01) = 1.0;
uniform vec2 wind_direction = vec2(1.0,0.35);
uniform float wind_strength : hint_range(0,1) = 0.04;
uniform float wind_speed : hint_range(0,8) = 1.4;
uniform float flutter : hint_range(0,1) = 0.16;
varying float leaf_transmission;
#elif defined(SHADING_MODEL_FABRIC)
group_uniforms Fabric;
uniform vec3 sheen_color : source_color = vec3(1.0,0.9,0.8);
uniform float sheen_strength : hint_range(0,1) = 0.45;
uniform float sheen_roughness : hint_range(0.1,1) = 0.55;
#elif defined(SHADING_MODEL_CLEARCOAT)
group_uniforms ClearCoat;
uniform float coat_amount : hint_range(0,1) = 1.0;
uniform float coat_roughness : hint_range(0.04,1) = 0.18;
uniform sampler2D coat_tex : hint_default_white;
uniform float coat_normal_strength : hint_range(0,1) = 0.25;
varying vec3 coat_normal;
varying vec2 coat_layer;
#endif
group_uniforms;

#include "vertex.gdshaderinc"
#include "surface.gdshaderinc"
#include "lighting.gdshaderinc"

