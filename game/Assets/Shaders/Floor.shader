Shader "Highlands/Floor"
{
    Properties
    {
        _A ("Tile A", Color) = (0.17,0.33,0.24,1)
        _B ("Tile B", Color) = (0.93,0.89,0.80,1)
        _Grout ("Grout", Color) = (0.55,0.52,0.46,1)
        _Size ("Tile size (m)", Float) = 0.6
        _Detail ("Detail", 2D) = "gray" {}
        _Spec ("Polish", Range(0,1)) = 0.35
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        HLSLINCLUDE
        #include "Common.hlsl"
        CBUFFER_START(UnityPerMaterial)
            half4 _A, _B, _Grout; float _Size; half _Spec;
        CBUFFER_END
        TEXTURE2D(_Detail); SAMPLER(sampler_Detail);
        struct A { float4 p:POSITION; float3 n:NORMAL; float4 c:COLOR; UNITY_VERTEX_INPUT_INSTANCE_ID };
        ENDHLSL
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile _ _MAIN_LIGHT_SHADOWS _MAIN_LIGHT_SHADOWS_CASCADE
            #pragma multi_compile _ _ADDITIONAL_LIGHTS
            #pragma multi_compile _ _CLUSTER_LIGHT_LOOP
            #pragma multi_compile_fragment _ _SHADOWS_SOFT
            #pragma multi_compile_fog
            struct V { float4 p:SV_POSITION; float3 w:TEXCOORD0; half3 n:TEXCOORD1; half fog:TEXCOORD2; half ao:TEXCOORD3; };
            V vert(A i) { V o; o.w = TransformObjectToWorld(i.p.xyz); o.n = TransformObjectToWorldNormal(i.n); o.p = TransformWorldToHClip(o.w); o.fog = ComputeFogFactor(o.p.z); o.ao = i.c.a > 0 ? i.c.a : 1; return o; }
            float hash(float2 p) { return frac(sin(dot(p, float2(127.1, 311.7))) * 43758.5453); }
            half4 frag(V i):SV_Target
            {
                float2 t = i.w.xz / _Size;
                float2 c = floor(t), f = frac(t);
                bool odd = fmod(abs(c.x + c.y), 2) > 0.5;
                half3 alb = odd ? _A.rgb : _B.rgb;
                alb *= 0.94 + 0.12 * hash(c);
                half d = SAMPLE_TEXTURE2D(_Detail, sampler_Detail, i.w.xz * 0.35).r;
                alb *= lerp(1, d * 2, 0.6);
                float2 e = min(f, 1 - f) * _Size;
                half g = smoothstep(0.004, 0.007, min(e.x, e.y));
                alb = lerp(_Grout.rgb, alb, g);
                half3 n = normalize(i.n), V_ = normalize(GetWorldSpaceViewDir(i.w));
                half3 col = HLight(i.w, i.p, n, alb, i.ao, 0, _Spec * g, V_);
                col = Shine(col, n, V_, alb, _Spec * g * 0.8, 0, i.ao);
                return half4(MixFog(col, i.fog), 1);
            }
            ENDHLSL
        }
        Pass
        {
            Name "DepthOnly" Tags { "LightMode"="DepthOnly" } ColorMask R
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            float4 vert(A i):SV_POSITION { return TransformObjectToHClip(i.p.xyz); }
            half frag(float4 p:SV_POSITION):SV_Target { return p.z; }
            ENDHLSL
        }
    }
}
