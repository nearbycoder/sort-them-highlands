Shader "Highlands/Prop"
{
    Properties
    {
        _Detail ("Detail (0.5 neutral)", 2D) = "gray" {}
        _DetailAmt ("Detail amount", Range(0,2)) = 1
        _DetailScale ("Detail scale", Float) = 0.5
        _Tint ("Tint", Color) = (1,1,1,1)
        _Spec ("Specular", Range(0,1)) = 0
        _Metal ("Metal", Range(0,1)) = 0
        _Emit ("Emission", Float) = 0
        _Moss ("Moss on top", Range(0,1)) = 0
        [Toggle(_TRIPLANAR)] _Tri ("Triplanar", Float) = 0
        _Flash ("Flash", Color) = (0,0,0,0)
        _MainTex ("Albedo (textured)", 2D) = "white" {}
        [Toggle(_TEXTURED)] _Textured ("Textured", Float) = 0
        [Toggle(_OBJTRI)] _ObjTri ("Triplanar in object space", Float) = 0
        _Sheen ("Fluffy rim", Range(0,1)) = 0
        [Enum(UnityEngine.Rendering.CullMode)] _Cull ("Cull", Float) = 2
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Cull [_Cull]
        HLSLINCLUDE
        #include "Common.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _Tint, _Flash; half _DetailAmt, _DetailScale, _Spec, _Metal, _Emit, _Moss, _Tri, _Cull, _Textured, _ObjTri, _Sheen; float4 _MainTex_ST;
        CBUFFER_END
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
        struct A { float4 p:POSITION; float3 n:NORMAL; float4 c:COLOR; float2 uv:TEXCOORD0; UNITY_VERTEX_INPUT_INSTANCE_ID };
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #pragma shader_feature_local _TRIPLANAR
            #pragma shader_feature_local _TEXTURED
            #pragma shader_feature_local _OBJTRI
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog
            struct V { float4 p:SV_POSITION; float3 w:TEXCOORD0; half3 n:TEXCOORD1; half4 c:COLOR; float2 uv:TEXCOORD2; half fog:TEXCOORD3; float3 o:TEXCOORD4; half3 on:TEXCOORD5; UNITY_VERTEX_INPUT_INSTANCE_ID };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o);
                o.w = TransformObjectToWorld(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n);
                o.p = TransformWorldToHClip(o.w); o.c = half4(Srgb(i.c.rgb), i.c.a); o.uv = i.uv; o.fog = ComputeFogFactor(o.p.z);
                o.o = i.p.xyz; o.on = i.n;
                return o;
            }
            half4 frag(V i, half face:VFACE):SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                half3 n = normalize(i.n) * (face > 0 ? 1 : -1);
                half d;
            #if defined(_TRIPLANAR)
            #if defined(_OBJTRI)
                half3 b = pow(abs(normalize(i.on)), 4); b /= (b.x + b.y + b.z);
                float3 q = i.o * _DetailScale;
            #else
                half3 b = pow(abs(n), 4); b /= (b.x + b.y + b.z);
                float3 q = i.w * _DetailScale;
            #endif
                d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, q.zy).r * b.x + SAMPLE_TEXTURE2D(_Detail, sampler_Detail, q.xz).r * b.y + SAMPLE_TEXTURE2D(_Detail, sampler_Detail, q.xy).r * b.z;
            #else
                d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.uv * _DetailScale).r;
            #endif
                half3 alb = i.c.rgb * _Tint.rgb * lerp(1, d * 2, _DetailAmt);
            #if defined(_TEXTURED)
                alb *= SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv * _MainTex_ST.xy + _MainTex_ST.zw).rgb;
            #endif
                half ao = i.c.a, tr = 0;
                if (_Moss > 0)
                {
                    half nz = SAMPLE_TEXTURE2D(_HNoise, sampler_HNoise, i.w.xz * 0.11).g;
                    half m = smoothstep(0.62, 0.74, n.y + (nz - 0.5) * 0.55) * _Moss;
                    half3 g = lerp(half3(0.13, 0.36, 0.03), half3(0.36, 0.62, 0.05), nz);
                    alb = lerp(alb, g * (0.75 + d * 0.5), m); tr = m * 0.15;
                    alb *= lerp(0.72, 1, saturate(i.c.a * 1.2));
                }
                half3 V_ = normalize(GetWorldSpaceViewDir(i.w));
                half3 c = HLight(i.w, i.p, n, alb, ao, tr, _Spec, V_);
                if (_Spec > 0.01) c = Shine(c, n, V_, alb, _Spec, _Metal, ao);
                if (_Sheen > 0) c += alb * _Sheen * pow(1 - saturate(dot(n, V_)), 2.5) * (SampleSH(n) * 0.9 + 0.35) * ao;
                c += i.c.rgb * _Emit * _Tint.rgb + _Flash.rgb * _Flash.a * (0.4 + pow(1 - saturate(dot(n, V_)), 2));
                return half4(MixFog(c, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "ShadowCaster" Tags { "LightMode"="ShadowCaster" } ColorMask 0
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            float4 vert(A i):SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return ShadowPos(TransformObjectToWorld(i.p.xyz), TransformObjectToWorldNormal(i.n)); }
            half4 frag():SV_Target { return 0; }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            float4 vert(A i):SV_POSITION { UNITY_SETUP_INSTANCE_ID(i); return TransformObjectToHClip(i.p.xyz); }
            half frag(float4 p:SV_POSITION):SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
