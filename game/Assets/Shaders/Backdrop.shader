Shader "Highlands/Backdrop"
{
    Properties { _MainTex ("Texture", 2D) = "white" {} _Tint ("Tint", Color) = (1,1,1,1) }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry+10" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #pragma multi_compile_fog
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"
            TEXTURE2D(_MainTex); SAMPLER(sampler_MainTex);
            CBUFFER_START(UnityPerMaterial) half4 _Tint; float4 _MainTex_ST; CBUFFER_END
            struct V { float4 p:SV_POSITION; float2 uv:TEXCOORD0; };
            V vert(float4 p:POSITION, float2 uv:TEXCOORD0) { V o; o.p = TransformObjectToHClip(p.xyz); o.uv = uv * _MainTex_ST.xy + _MainTex_ST.zw; return o; }
            half4 frag(V i):SV_Target { return SAMPLE_TEXTURE2D(_MainTex, sampler_MainTex, i.uv) * _Tint; }
            ENDHLSL
        }
    }
}
