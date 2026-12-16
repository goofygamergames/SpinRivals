// Spin Rivals: the one material of an avatar, body and face together.
// UV0 is the body's painted albedo. UV1 (written at import by CharacterFacePostprocessor) holds the face
// projection: xy = position in the face cell (0..1), z = face mask (1 on the face polygons, 0 elsewhere).
// The chosen cell of the 4x4 face atlas is laid over the albedo where the mask is on, before lighting, so the
// face and the skin around it are lit by exactly the same code: there is no material boundary and no seam.
// The cell is picked per renderer with a MaterialPropertyBlock (_FaceCell), see FaceController.
Shader "SpinRivals/Character"
{
    Properties
    {
        [MainTexture] _BaseMap("Albedo (UV0)", 2D) = "white" {}
        [MainColor] _BaseColor("Tint", Color) = (1, 1, 1, 1)
        [NoScaleOffset] _FaceAtlas("Face Atlas (UV1)", 2D) = "black" {}
        _FaceCell("Face Cell", Range(0, 15)) = 0
        _FaceGrid("Atlas Grid (columns, rows)", Vector) = (4, 4, 0, 0)
        _FaceInset("Cell Inset", Range(0, 0.02)) = 0.004
        _Smoothness("Smoothness", Range(0, 1)) = 0.25
        _Metallic("Metallic", Range(0, 1)) = 0
    }

    SubShader
    {
        Tags { "RenderType" = "Opaque" "RenderPipeline" = "UniversalPipeline" "Queue" = "Geometry" }

        HLSLINCLUDE
        #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

        TEXTURE2D(_BaseMap);   SAMPLER(sampler_BaseMap);
        TEXTURE2D(_FaceAtlas); SAMPLER(sampler_FaceAtlas);

        CBUFFER_START(UnityPerMaterial)
            float4 _BaseMap_ST;
            half4 _BaseColor;
            float _FaceCell;
            float4 _FaceGrid;
            float _FaceInset;
            half _Smoothness;
            half _Metallic;
        CBUFFER_END
        ENDHLSL

        Pass
        {
            Name "ForwardLit"
            Tags { "LightMode" = "UniversalForward" }

            HLSLPROGRAM
            #pragma target 3.0
            #pragma vertex Vert
            #pragma fragment Frag

            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE _MAIN_LIGHT_SHADOWS_SCREEN
            #pragma multi_compile _ _ADDITIONAL_LIGHTS_VERTEX _ADDITIONAL_LIGHTS
            #pragma multi_compile_fragment _ _ADDITIONAL_LIGHT_SHADOWS
            #pragma multi_compile_fragment _ _SHADOWS_SOFT _SHADOWS_SOFT_LOW _SHADOWS_SOFT_MEDIUM _SHADOWS_SOFT_HIGH
            #pragma multi_compile _ _FORWARD_PLUS _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fog
            #pragma multi_compile_instancing

            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Lighting.hlsl"

            struct Attributes
            {
                float4 positionOS : POSITION;
                float3 normalOS   : NORMAL;
                float2 uv0        : TEXCOORD0;
                float3 uv1        : TEXCOORD1;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            struct Varyings
            {
                float4 positionCS : SV_POSITION;
                float2 uv0        : TEXCOORD0;
                float3 uv1        : TEXCOORD1;
                float3 positionWS : TEXCOORD2;
                float3 normalWS   : TEXCOORD3;
                half   fogFactor  : TEXCOORD4;
                UNITY_VERTEX_INPUT_INSTANCE_ID
            };

            Varyings Vert(Attributes input)
            {
                Varyings o = (Varyings)0;
                UNITY_SETUP_INSTANCE_ID(input);
                UNITY_TRANSFER_INSTANCE_ID(input, o);
                VertexPositionInputs pos = GetVertexPositionInputs(input.positionOS.xyz);
                o.positionCS = pos.positionCS;
                o.positionWS = pos.positionWS;
                o.normalWS = TransformObjectToWorldNormal(input.normalOS);
                o.uv0 = TRANSFORM_TEX(input.uv0, _BaseMap);
                o.uv1 = input.uv1;
                o.fogFactor = ComputeFogFactor(pos.positionCS.z);
                return o;
            }

            half4 Frag(Varyings i) : SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                half3 albedo = (SAMPLE_TEXTURE2D(_BaseMap, sampler_BaseMap, i.uv0) * _BaseColor).rgb;

                // The face: one cell of the atlas (cell 0 = top left, left to right, top row first).
                float2 f = i.uv1.xy;
                float inside = step(0.0, f.x) * step(f.x, 1.0) * step(0.0, f.y) * step(f.y, 1.0);
                float mask = saturate(i.uv1.z * 2.0 - 0.5); // sharpen the per-vertex mask
                float cols = max(1.0, _FaceGrid.x);
                float rows = max(1.0, _FaceGrid.y);
                float cell = round(_FaceCell);
                float col = fmod(cell, cols);
                float row = floor(cell / cols);
                float2 fc = clamp(f, _FaceInset, 1.0 - _FaceInset);
                float2 atlasUV = float2((col + fc.x) / cols, (rows - 1.0 - row + fc.y) / rows);
                float2 dx = ddx(f) / float2(cols, rows);
                float2 dy = ddy(f) / float2(cols, rows);
                half4 face = SAMPLE_TEXTURE2D_GRAD(_FaceAtlas, sampler_FaceAtlas, atlasUV, dx, dy);
                albedo = lerp(albedo, face.rgb, face.a * inside * mask);

                SurfaceData s = (SurfaceData)0;
                s.albedo = albedo;
                s.metallic = _Metallic;
                s.smoothness = _Smoothness;
                s.occlusion = 1;
                s.alpha = 1;
                s.normalTS = half3(0, 0, 1);

                InputData d = (InputData)0;
                d.positionWS = i.positionWS;
                d.positionCS = i.positionCS;
                d.normalWS = NormalizeNormalPerPixel(i.normalWS);
                d.viewDirectionWS = GetWorldSpaceNormalizeViewDir(i.positionWS);
                d.shadowCoord = TransformWorldToShadowCoord(i.positionWS);
                d.fogCoord = i.fogFactor;
                d.bakedGI = SampleSH(d.normalWS);
                d.normalizedScreenSpaceUV = GetNormalizedScreenSpaceUV(i.positionCS);
                d.shadowMask = half4(1, 1, 1, 1);

                half4 c = UniversalFragmentPBR(d, s);
                c.rgb = MixFog(c.rgb, i.fogFactor);
                c.a = 1;
                return c;
            }
            ENDHLSL
        }

        UsePass "Universal Render Pipeline/Lit/ShadowCaster"
        UsePass "Universal Render Pipeline/Lit/DepthOnly"
        UsePass "Universal Render Pipeline/Lit/DepthNormals"
    }

    FallBack "Hidden/Universal Render Pipeline/FallbackError"
}
