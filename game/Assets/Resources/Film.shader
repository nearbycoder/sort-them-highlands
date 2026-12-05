Shader "Hidden/Highlands/Film"
{
    // Only used when recording trailer footage. Pass 0 adds one exposure of a frame to the running total;
    // pass 1 lays the HUD (premultiplied) over the finished frame.
    Properties { _MainTex ("", 2D) = "black" {} _K ("", Float) = 1 _Dst ("", Float) = 1 }
    SubShader
    {
        Cull Off ZWrite Off ZTest Always
        Pass
        {
            Blend One [_Dst]
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex; float _K;
            struct V { float4 p:SV_POSITION; float2 u:TEXCOORD0; };
            V vert(appdata_img i) { V o; o.p = UnityObjectToClipPos(i.vertex); o.u = i.texcoord; return o; }
            float4 frag(V i):SV_Target { return float4(tex2D(_MainTex, i.u).rgb * _K, 1); }
            ENDHLSL
        }
        Pass
        {
            Blend One OneMinusSrcAlpha
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "UnityCG.cginc"
            sampler2D _MainTex;
            struct V { float4 p:SV_POSITION; float2 u:TEXCOORD0; };
            V vert(appdata_img i) { V o; o.p = UnityObjectToClipPos(i.vertex); o.u = i.texcoord; return o; }
            float4 frag(V i):SV_Target { return tex2D(_MainTex, i.u); }
            ENDHLSL
        }
    }
}
