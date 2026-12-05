// Every coo in one material. The editor (Build.Merge) folds a coo's fur, paint, glass, cloth, metal and the rest into one
// mesh, and writes what each part's material was onto its vertices:
//   COLOR      the paint colour with the material's tint already in it; alpha is ambient occlusion
//   TEXCOORD1  shine, metal, glow, fluffy rim
//   TEXCOORD2  detail amount, detail scale, which detail texture, and how it's mapped plus which picture (if any) is printed on
// so a coo draws once instead of once for every material, and casts its shadow once. It looks the same as Highlands/Prop.
Shader "Highlands/Coo"
{
    Properties
    {
        _Details ("Detail textures (0.5 neutral)", 2DArray) = "" {}
        _Albedos ("Printed pictures (tartans, knits)", 2DArray) = "" {}
        _Flash ("Flash", Color) = (0,0,0,0)
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Common.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _Flash;
        CBUFFER_END
        TEXTURE2D_ARRAY(_Details); SAMPLER(sampler_Details);
        TEXTURE2D_ARRAY(_Albedos); SAMPLER(sampler_Albedos);
        struct A { float4 p:POSITION; float3 n:NORMAL; float4 c:COLOR; float2 uv:TEXCOORD0; float4 m1:TEXCOORD1; float4 m2:TEXCOORD2; UNITY_VERTEX_INPUT_INSTANCE_ID };
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_instancing
            #include_with_pragmas "Packages/com.unity.render-pipelines.universal/ShaderLibrary/DOTS.hlsl"
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog
            struct V { float4 p:SV_POSITION; float3 w:TEXCOORD0; half3 n:TEXCOORD1; half4 c:COLOR; float2 uv:TEXCOORD2; half fog:TEXCOORD3; float3 o:TEXCOORD4;
                       half3 on:TEXCOORD5; half4 m1:TEXCOORD6; float4 m2:TEXCOORD7; UNITY_VERTEX_INPUT_INSTANCE_ID };
            V vert(A i)
            {
                V o; UNITY_SETUP_INSTANCE_ID(i); UNITY_TRANSFER_INSTANCE_ID(i, o);
                o.w = TransformObjectToWorld(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n);
                o.p = TransformWorldToHClip(o.w); o.c = half4(Srgb(i.c.rgb), i.c.a); o.uv = i.uv; o.fog = ComputeFogFactor(o.p.z);
                o.o = i.p.xyz; o.on = i.n; o.m1 = i.m1; o.m2 = i.m2;
                return o;
            }
            half4 frag(V i):SV_Target
            {
                UNITY_SETUP_INSTANCE_ID(i);
                half3 n = normalize(i.n);
                half spec = i.m1.x, metal = i.m1.y, emit = i.m1.z, sheen = i.m1.w;
                half amt = i.m2.x; float sc = i.m2.y;
                float di = floor(i.m2.z + 0.5);
                int packed = (int)(i.m2.w + 0.5), mode = packed & 3, pic = packed >> 2;   // mode: 0 by UV, 1 triplanar in the world, 2 triplanar on the coo
                half d;
                if (mode == 0) d = SAMPLE_TEXTURE2D_ARRAY(_Details, sampler_Details, i.uv * sc, di).r;
                else
                {
                    half3 b = pow(abs(mode == 2 ? normalize(i.on) : n), 4); b /= (b.x + b.y + b.z);
                    float3 q = (mode == 2 ? i.o : i.w) * sc;
                    d = SAMPLE_TEXTURE2D_ARRAY(_Details, sampler_Details, q.zy, di).r * b.x + SAMPLE_TEXTURE2D_ARRAY(_Details, sampler_Details, q.xz, di).r * b.y +
                        SAMPLE_TEXTURE2D_ARRAY(_Details, sampler_Details, q.xy, di).r * b.z;
                }
                half3 alb = i.c.rgb * lerp(1, d * 2, amt);
                if (pic > 0) alb *= SAMPLE_TEXTURE2D_ARRAY(_Albedos, sampler_Albedos, i.uv, pic - 1).rgb;
                half ao = i.c.a;
                half3 V_ = normalize(GetWorldSpaceViewDir(i.w));
                half3 c = HLight(i.w, i.p, n, alb, ao, 0, spec, V_);
                if (spec > 0.01) c = Shine(c, n, V_, alb, spec, metal, ao);
                if (sheen > 0) c += alb * sheen * pow(1 - saturate(dot(n, V_)), 2.5) * (SampleSH(n) * 0.9 + 0.35) * ao;
                c += i.c.rgb * emit * 2 + _Flash.rgb * _Flash.a * (0.4 + pow(1 - saturate(dot(n, V_)), 2));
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
