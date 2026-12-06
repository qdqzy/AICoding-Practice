import { useEffect, useRef } from 'react'

const VERT = `
attribute vec2 a_pos;
void main() {
  gl_Position = vec4(a_pos, 0.0, 1.0);
}
`

const FRAG = `
precision highp float;
uniform vec2 u_resolution;
uniform float u_time;

float hash(vec2 p) {
  return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453123);
}

float noise(vec2 p) {
  vec2 i = floor(p);
  vec2 f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(
    mix(hash(i), hash(i + vec2(1.0, 0.0)), u.x),
    mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), u.x),
    u.y
  );
}

float fbm(vec2 p) {
  float v = 0.0;
  float a = 0.5;
  for (int i = 0; i < 5; i++) {
    v += a * noise(p);
    p *= 2.03;
    a *= 0.5;
  }
  return v;
}

void main() {
  vec2 uv = gl_FragCoord.xy / u_resolution.xy;
  float t = u_time * 0.04;

  // domain warp: offset the noise coordinate by another noise field
  vec2 q = vec2(fbm(uv * 2.0 + t), fbm(uv * 2.0 - t));
  vec2 r = vec2(fbm(uv * 2.0 + q + t * 0.5), fbm(uv * 2.0 + q - t * 0.3));
  float f = fbm(uv * 1.6 + r);

  vec3 deep   = vec3(0.13, 0.09, 0.28);  // deep violet base
  vec3 violet = vec3(0.486, 0.361, 1.0); // #7c5cff
  vec3 cyan   = vec3(0.133, 0.827, 0.933); // #22d3ee (cool accent, low)
  vec3 pink   = vec3(0.957, 0.447, 0.714); // #f472b6 (trace only)

  vec3 col = mix(deep, violet, smoothstep(0.1, 0.65, f));
  col = mix(col, cyan, smoothstep(0.45, 0.85, f) * 0.3);
  col = mix(col, pink, smoothstep(0.55, 0.95, r.y) * 0.08);
  col = mix(vec3(0.008, 0.008, 0.014), col, 0.2);

  gl_FragColor = vec4(col, 1.0);
}
`

/**
 * A full-bleed WebGL fragment-shader background: a slowly breathing
 * iridescent gradient field. Falls back to the CSS radial gradient in body
 * when WebGL is unavailable. Pauses rendering when off-screen and respects
 * prefers-reduced-motion.
 */
export default function ShaderBackground() {
  const canvasRef = useRef<HTMLCanvasElement>(null)

  useEffect(() => {
    const canvas = canvasRef.current
    if (!canvas) return

    const gl = canvas.getContext('webgl', { alpha: false, antialias: false })
    if (!gl) return

    function compile(type: number, source: string): WebGLShader | null {
      const shader = gl!.createShader(type)
      if (!shader) return null
      gl!.shaderSource(shader, source)
      gl!.compileShader(shader)
      if (!gl!.getShaderParameter(shader, gl!.COMPILE_STATUS)) {
        gl!.deleteShader(shader)
        return null
      }
      return shader
    }

    const vs = compile(gl.VERTEX_SHADER, VERT)
    const fs = compile(gl.FRAGMENT_SHADER, FRAG)
    if (!vs || !fs) return

    const program = gl.createProgram()
    if (!program) return
    gl.attachShader(program, vs)
    gl.attachShader(program, fs)
    gl.linkProgram(program)
    if (!gl.getProgramParameter(program, gl.LINK_STATUS)) return
    gl.useProgram(program)

    const buffer = gl.createBuffer()
    gl.bindBuffer(gl.ARRAY_BUFFER, buffer)
    gl.bufferData(
      gl.ARRAY_BUFFER,
      new Float32Array([-1, -1, 1, -1, -1, 1, -1, 1, 1, -1, 1, 1]),
      gl.STATIC_DRAW,
    )
    const loc = gl.getAttribLocation(program, 'a_pos')
    gl.enableVertexAttribArray(loc)
    gl.vertexAttribPointer(loc, 2, gl.FLOAT, false, 0, 0)

    const uRes = gl.getUniformLocation(program, 'u_resolution')
    const uTime = gl.getUniformLocation(program, 'u_time')

    const dpr = Math.min(window.devicePixelRatio || 1, 2)
    function resize() {
      const width = Math.floor(window.innerWidth * dpr)
      const height = Math.floor(window.innerHeight * dpr)
      canvas!.width = width
      canvas!.height = height
      gl!.viewport(0, 0, width, height)
      gl!.uniform2f(uRes, width, height)
    }
    resize()
    window.addEventListener('resize', resize)

    const reduceMotion = window.matchMedia('(prefers-reduced-motion: reduce)').matches
    const start = performance.now()
    let raf = 0

    function frame(now: number) {
      gl!.uniform1f(uTime, (now - start) / 1000)
      gl!.drawArrays(gl!.TRIANGLES, 0, 6)
      if (!reduceMotion) raf = requestAnimationFrame(frame)
    }

    if (reduceMotion) {
      frame(performance.now())
    } else {
      raf = requestAnimationFrame(frame)
    }

    const observer = new IntersectionObserver((entries) => {
      if (entries[0] && entries[0].isIntersecting) {
        if (!reduceMotion && !raf) raf = requestAnimationFrame(frame)
      } else {
        cancelAnimationFrame(raf)
        raf = 0
      }
    })
    observer.observe(canvas)

    return () => {
      cancelAnimationFrame(raf)
      window.removeEventListener('resize', resize)
      observer.disconnect()
    }
  }, [])

  return <canvas ref={canvasRef} className="shader-canvas" aria-hidden="true" />
}
