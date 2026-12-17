// 돌아가는 지구본(three.js r128). 지구 셰이더와 핀 모양은 /v2 캐빈 창(frontend/public/v2/app.js)과 같다.
// 쓰는 법: const g = new Globe(canvas, WWP_THEME); g.setPins(pins); g.focus(code); g.ripple(code);
(function () {
  const T = window.THREE;
  const ER = 2.9; // 지구 반지름(/v2 와 같은 단위라 핀 크기 숫자를 그대로 쓴다)
  const Y = new T.Vector3(0, 1, 0);
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const ease = (f) => (f < 0.5 ? 4 * f * f * f : 1 - Math.pow(-2 * f + 2, 3) / 2);
  const lin = (h) => new T.Color(h).convertSRGBToLinear();
  const wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));

  // 위도·경도 → 지구 위 점 (/v2 의 v3 와 같은 식이라 텍스처와 맞는다)
  const v3 = (lat, lon, r) => {
    const la = (lat * Math.PI) / 180;
    const ph = ((lon + 180) * Math.PI) / 180;
    return new T.Vector3(-Math.cos(ph) * Math.cos(la) * r, Math.sin(la) * r, Math.sin(ph) * Math.cos(la) * r);
  };

  // 지금 해가 머리 위에 있는 위도·경도(대략식, 위젯에는 충분)
  function subsolar(ms) {
    const d = ms / 86400000 - 10957.5; // 2000-01-01 12:00 UTC 부터 날 수
    const g = ((357.529 + 0.98560028 * d) * Math.PI) / 180;
    const q = 280.459 + 0.98564736 * d;
    const L = ((q + 1.915 * Math.sin(g) + 0.02 * Math.sin(2 * g)) * Math.PI) / 180;
    const e = ((23.439 - 0.00000036 * d) * Math.PI) / 180;
    const dec = Math.asin(Math.sin(e) * Math.sin(L));
    const ra = Math.atan2(Math.cos(e) * Math.sin(L), Math.cos(L));
    const gmst = (((280.46061837 + 360.98564736629 * d) % 360) * Math.PI) / 180;
    const lon = wrap(ra - gmst);
    return { lat: (dec * 180) / Math.PI, lon: (lon * 180) / Math.PI };
  }

  const cvTex = (s, draw) => {
    const c = document.createElement('canvas');
    c.width = c.height = s;
    draw(c.getContext('2d'), s);
    return new T.CanvasTexture(c);
  };
  const ringT = (dashed, w = 7) =>
    cvTex(128, (g) => {
      g.strokeStyle = '#fff';
      g.lineWidth = w;
      if (dashed) g.setLineDash([14, 12]);
      g.beginPath();
      g.arc(64, 64, 54, 0, 7);
      g.stroke();
    });
  const thinRingT = cvTex(128, (g) => {
    g.strokeStyle = '#fff';
    g.lineWidth = 3;
    g.beginPath();
    g.arc(64, 64, 60, 0, 7);
    g.stroke();
  });
  const glowT = cvTex(128, (g) => {
    const r = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    [[0, 'rgba(255,255,255,0)'], [0.55, 'rgba(255,255,255,.06)'], [0.76, 'rgba(255,255,255,.16)'], [0.8, 'rgba(255,255,255,.85)'], [0.84, 'rgba(255,255,255,0)'], [1, 'rgba(255,255,255,0)']].forEach(([o, c]) => r.addColorStop(o, c));
    g.fillStyle = r;
    g.fillRect(0, 0, 128, 128);
  });
  const flat = (w, mat, y = 0.003) => {
    const m = new T.Mesh(new T.PlaneGeometry(w, w), mat);
    m.rotation.x = -Math.PI / 2;
    m.position.y = y;
    return m;
  };

  const EARTH_VS = `varying vec2 vUv;varying vec3 vN;varying vec3 vW;void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vW=w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
  // 밤 쪽은 도시 불빛(빨강 채널만 써서 어두운 바다는 어둡게) + 희미한 달빛, 낮 쪽은 지형 요철과 바다 반사
  const EARTH_FS = `uniform sampler2D day,night,bump,water;uniform vec3 sun;uniform float dim;varying vec2 vUv;varying vec3 vN;varying vec3 vW;
 void main(){vec3 n=normalize(vN);float e=1./2048.;float h=texture2D(bump,vUv).r;float hx=texture2D(bump,vUv+vec2(e,0.)).r-h;float hy=texture2D(bump,vUv+vec2(0.,e)).r-h;
 vec3 t=normalize(cross(vec3(0.,1.,0.),n)+1e-4);vec3 b=cross(n,t);vec3 bn=normalize(n-(t*hx+b*hy)*2.4);
 float ds=dot(n,sun);float d=dot(bn,sun);float k=smoothstep(-.12,.16,ds);
 vec3 dt=texture2D(day,vUv).rgb;vec3 dc=dt*(.08+1.08*max(d,0.));
 float li=smoothstep(.12,.7,texture2D(night,vUv).r);vec3 nc=vec3(1.,.76,.44)*li*1.3+dt*vec3(.07,.085,.12);
 vec3 v=normalize(cameraPosition-vW);float w=texture2D(water,vUv).r;vec3 hv=normalize(sun+v);float nh=max(dot(n,hv),0.);float sp=(pow(nh,70.)*.38+pow(nh,10.)*.05)*w;
 vec3 c=mix(nc,dc,k)+vec3(1.,.94,.86)*sp*k;c+=vec3(1.,.45,.2)*exp(-ds*ds/.006)*.07*(1.-li);
 float fr=pow(1.-max(dot(n,v),0.),2.6);c+=vec3(.3,.55,1.)*fr*(.04+.6*smoothstep(-.25,.6,ds));gl_FragColor=vec4(c*dim,1.);}`;
  const CLOUD_VS = `varying vec2 vUv;varying vec3 vN;varying vec3 vV;void main(){vUv=uv;vN=normalize(mat3(modelMatrix)*normal);vec4 w=modelMatrix*vec4(position,1.);vV=cameraPosition-w.xyz;gl_Position=projectionMatrix*viewMatrix*w;}`;
  const CLOUD_FS = `uniform sampler2D map;uniform vec3 sun;uniform float dim;varying vec2 vUv;varying vec3 vN;varying vec3 vV;void main(){vec3 n=normalize(vN);float a=smoothstep(.2,.95,texture2D(map,vUv).r);float l=smoothstep(-.18,.32,dot(n,sun));float lf=smoothstep(.02,.32,dot(n,normalize(vV)));gl_FragColor=vec4(vec3(.97)*(.05+.95*l)*dim,a*.92*(.10+.90*l)*lf);}`;
  const ATMOS_VS = `varying vec3 vNv;varying vec3 vNw;void main(){vNv=normalize(normalMatrix*normal);vNw=normalize(mat3(modelMatrix)*normal);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}`;
  const ATMOS_FS = `uniform vec3 sun;uniform float dim;varying vec3 vNv;varying vec3 vNw;void main(){float i=pow(clamp(-vNv.z/.36,0.,1.),2.2);float l=smoothstep(-.4,.55,dot(vNw,sun));vec3 c=vec3(.36,.62,1.)*i*(.08+.85*l)*dim;gl_FragColor=vec4(c,max(c.r,max(c.g,c.b)));}`;

  class Globe {
    constructor(canvas, theme, { texBase = 'tex/', onReady, onError } = {}) {
      this.canvas = canvas;
      this.th = theme;
      this.pins = new Map(); // code → pin 객체
      this.ripples = [];
      this.focusAnim = null;
      this.focusCode = null;
      this.dragging = false;
      this.lastInput = -1e9;
      this.t = 0;
      this.running = false;
      this.reduced = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;

      const rd = (this.rd = new T.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'low-power' }));
      rd.setClearColor(0x000000, 0);
      rd.outputEncoding = T.sRGBEncoding;
      this.sc = new T.Scene();
      this.cam = new T.PerspectiveCamera(theme.fov, 1, 0.1, 200);
      this.earthG = new T.Group();
      this.earthG.rotation.x = theme.tilt;
      this.sc.add(this.earthG);
      this.spin = new T.Group();
      this.earthG.add(this.spin);
      this.ry = 0;
      this.rx = theme.tilt;

      // 텍스처: 다 받아야 지구를 보여 준다
      let left = 5;
      const done = () => {
        if (--left === 0 && onReady) onReady();
      };
      const L = new T.TextureLoader();
      const tex = (f) => {
        const t = L.load(texBase + f, done, undefined, () => onError && onError(f));
        t.anisotropy = Math.min(8, rd.capabilities.getMaxAnisotropy());
        return t;
      };
      const day = tex('earth_atmos_2048.jpg');
      day.encoding = T.sRGBEncoding;
      const U = (this.U = {
        day: { value: day },
        night: { value: tex('earth_lights_2048.png') },
        bump: { value: tex('earth-topology.png') },
        water: { value: tex('earth-water.png') },
        sun: { value: new T.Vector3(...theme.sunView).normalize() },
        dim: { value: 1 },
      });
      this.earth = new T.Mesh(new T.SphereGeometry(ER, 128, 96), new T.ShaderMaterial({ uniforms: U, vertexShader: EARTH_VS, fragmentShader: EARTH_FS }));
      this.spin.add(this.earth);

      const cloudTex = tex('clouds-2048.jpg');
      this.clouds = new T.Mesh(
        new T.SphereGeometry(ER * 1.012, 128, 96),
        new T.ShaderMaterial({ transparent: true, depthWrite: false, uniforms: { map: { value: cloudTex }, sun: U.sun, dim: U.dim }, vertexShader: CLOUD_VS, fragmentShader: CLOUD_FS }),
      );
      this.clouds.visible = theme.globe.clouds;
      this.earthG.add(this.clouds);

      this.atmos = new T.Mesh(
        new T.SphereGeometry(ER * 1.06, 96, 64),
        // 투명 창 위에서도 검은 테가 생기지 않게, 색을 더하면서 투명도도 밝기만큼만 올린다
        new T.ShaderMaterial({
          side: T.BackSide, transparent: true, depthWrite: false, uniforms: { sun: U.sun, dim: U.dim }, vertexShader: ATMOS_VS, fragmentShader: ATMOS_FS,
          blending: T.CustomBlending, blendEquation: T.AddEquation, blendSrc: T.OneFactor, blendDst: T.OneFactor, blendSrcAlpha: T.OneFactor, blendDstAlpha: T.OneFactor,
        }),
      );
      this.atmos.visible = theme.globe.atmosphere;
      this.earthG.add(this.atmos);

      if (theme.globe.stars > 0) this.addStars(theme.globe.stars);

      // 핀 재료
      this.RS = ringT(false);
      this.RD = ringT(true);
      this.FR = ringT(false, 3);
      this.ray = new T.Raycaster();
      this.hits = [];

      // 새 소식 물결(돌려 쓰기)
      for (let k = 0; k < 12; k++) {
        const m = flat(1, new T.MeshBasicMaterial({ map: thinRingT, transparent: true, depthWrite: false, opacity: 0 }), 0.002);
        const g = new T.Group();
        g.add(m);
        g.visible = false;
        this.spin.add(g);
        this.ripples.push({ g, m, t0: -9 });
      }
      this.rippleK = 0;

      // 지금 보여 주는 핀의 반짝임
      this.glow = new T.Sprite(new T.SpriteMaterial({ map: glowT, transparent: true, depthWrite: false }));
      this.glow.visible = false;
      this.spin.add(this.glow);

      this.resize();
      this.bindInput();
      this.loop = this.loop.bind(this);
    }

    addStars(n) {
      const g = new T.BufferGeometry();
      const p = [];
      let s = 7;
      const r = () => (s = (s * 16807) % 2147483647) / 2147483647;
      for (let i = 0; i < n; i++) {
        const u = r() * 2 - 1;
        const a = r() * 6.283;
        const R = 60 + r() * 30;
        p.push(Math.sqrt(1 - u * u) * Math.cos(a) * R, u * R, Math.sqrt(1 - u * u) * Math.sin(a) * R - 30);
      }
      g.setAttribute('position', new T.Float32BufferAttribute(p, 3));
      this.sc.add(new T.Points(g, new T.PointsMaterial({ color: 0xd8e2ee, size: 0.12, transparent: true, opacity: 0.7 })));
    }

    /* ---------- 크기 ---------- */

    /** 지구를 놓을 자리(창 안 좌표, px). 화면 배치(app.js)가 소식 카드 자리를 빼고 알려 준다. */
    setArea(a) {
      this.area = a;
      this.resize();
    }

    resize() {
      const W = Math.max(1, this.canvas.clientWidth);
      const H = Math.max(1, this.canvas.clientHeight);
      this.rd.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
      this.rd.setSize(W, H, false);
      const a = this.area || { left: 0, top: 0, width: W, height: H };
      // 지구(대기 포함) 지름이 자리의 짧은 변 × fill 이 되도록 카메라 거리를 정한다
      const want = Math.max(20, (Math.min(a.width, a.height) * this.th.globe.fill) / 2); // 반지름(px)
      const R = ER * 1.06;
      const f = H / 2 / Math.tan((this.th.fov * Math.PI) / 360); // 초점 거리(px)
      const d = R * Math.sqrt(1 + (f / want) ** 2);
      this.cam.aspect = W / H;
      this.cam.position.set(0, 0, d);
      this.cam.lookAt(0, 0, 0);
      // 화면 가운데 대신 자리의 가운데에 지구가 오도록 시야를 민다
      const cx = a.left + a.width / 2;
      const cy = a.top + a.height / 2;
      this.cam.setViewOffset(W, H, W / 2 - cx, H / 2 - cy, W, H);
      this.cam.updateProjectionMatrix();
      this.W = W;
      this.H = H;
    }

    /* ---------- 핀 ---------- */

    setPins(list) {
      const th = this.th;
      const keep = new Set();
      for (const p of list) {
        keep.add(p.code);
        let P = this.pins.get(p.code);
        if (!P) P = this.makePin(p);
        P.data = p;
        this.stylePin(P);
      }
      for (const [code, P] of this.pins) {
        if (!keep.has(code)) {
          this.spin.remove(P.g);
          this.hits.splice(this.hits.indexOf(P.hb), 1);
          this.pins.delete(code);
        }
      }
      if (this.focusCode && !this.pins.has(this.focusCode)) this.focusCode = null;
      void th;
    }

    makePin(p) {
      const th = this.th.pin;
      const [lat, lon] = p.anchor;
      const pos = v3(lat, lon, ER);
      const g = new T.Group();
      g.position.copy(pos);
      g.quaternion.setFromUnitVectors(Y, pos.clone().normalize());
      const mS = new T.MeshBasicMaterial({ transparent: true });
      const st = new T.Mesh(new T.CylinderGeometry(th.stem, th.stem, 1, 8), mS);
      const hd = new T.Mesh(new T.SphereGeometry(th.head, 16, 12), mS);
      const rs = flat(th.ring, new T.MeshBasicMaterial({ map: this.RS, transparent: true, depthWrite: false }), 0.004);
      const rdm = flat(th.ring, new T.MeshBasicMaterial({ map: this.RD, transparent: true, depthWrite: false }), 0.004);
      const fr = flat(th.followRing, new T.MeshBasicMaterial({ map: this.FR, transparent: true, depthWrite: false, opacity: 0.7 }), 0.003);
      const hb = new T.Mesh(new T.SphereGeometry(th.hit, 8, 6), new T.MeshBasicMaterial({ visible: false }));
      g.add(st, hd, rs, rdm, fr, hb);
      this.spin.add(g);
      const P = { code: p.code, g, st, hd, rs, rd: rdm, fr, hb, mS, pos, lat, lon, h: 0 };
      hb.userData.code = p.code;
      this.hits.push(hb);
      this.pins.set(p.code, P);
      return P;
    }

    // 확인 전(매체 3곳 미만)은 점선 링, 확인되면 매체 수만큼 높아지는 기둥 핀. 색은 변화 방향.
    stylePin(P) {
      const th = this.th;
      const d = P.data;
      const v = d.verified;
      const col = lin(v ? th.colors[d.dir] || th.colors.flat : th.colors.flat);
      const h = v ? th.pin.minH + (Math.min(d.sources, th.pin.sourcesForMax) / th.pin.sourcesForMax) * (th.pin.maxH - th.pin.minH) : 0;
      P.h = h;
      P.mS.color.copy(col);
      P.rs.material.color.copy(col);
      P.rd.material.color.copy(lin(th.colors.flat));
      P.fr.material.color.copy(lin(th.colors.follow));
      P.st.visible = P.hd.visible = P.rs.visible = v;
      P.rd.visible = !v;
      P.fr.visible = d.followed;
      P.st.scale.y = Math.max(h, 0.001);
      P.st.position.y = h / 2;
      P.hd.position.y = h;
      P.hd.scale.setScalar(th.pin.levelScale[clamp(d.level, 1, 4) - 1] || 1);
      P.hb.position.y = Math.max(h / 2, 0.03);
    }

    /* ---------- 움직임 ---------- */

    // 핀이 화면 가운데로 오도록 지구를 돌린다
    focus(code, animate = true) {
      const P = this.pins.get(code);
      if (!P) return;
      this.focusCode = code;
      const ry = -Math.atan2(P.pos.x, P.pos.z);
      const rx = clamp((P.lat * Math.PI) / 180, this.th.tiltMin, this.th.tiltMax);
      if (!animate || this.reduced) {
        this.ry = ry;
        this.rx = rx;
        this.focusAnim = null;
        return;
      }
      this.focusAnim = { t0: this.t, ry0: this.ry, dry: wrap(ry - this.ry), rx0: this.rx, rx1: rx };
    }

    ripple(code) {
      const P = this.pins.get(code);
      if (!P || this.reduced) return;
      const R = this.ripples[this.rippleK++ % this.ripples.length];
      R.g.position.copy(v3(P.lat, P.lon, ER * 1.002));
      R.g.quaternion.setFromUnitVectors(Y, R.g.position.clone().normalize());
      const d = P.data;
      R.m.material.color.copy(lin(d.verified ? this.th.colors[d.dir] || this.th.colors.flat : this.th.colors.flat));
      R.t0 = this.t;
      R.g.visible = true;
    }

    /** 화면 좌표(px)에 있는 핀. 지구 뒤에 가린 핀은 집지 않는다. */
    pick(x, y) {
      const ndc = new T.Vector2((x / this.W) * 2 - 1, -(y / this.H) * 2 + 1);
      this.ray.setFromCamera(ndc, this.cam);
      const hit = this.ray.intersectObjects([this.earth, ...this.hits], false)[0];
      if (!hit || hit.object === this.earth) return null;
      return hit.object.userData.code || null;
    }

    /** 핀의 화면 위치(px). 카드 연결선 등에 쓸 수 있다. */
    screenOf(code) {
      const P = this.pins.get(code);
      if (!P) return null;
      const w = P.hd.getWorldPosition(new T.Vector3());
      const facing = w.clone().normalize().dot(this.cam.position.clone().normalize()) > 0.05;
      w.project(this.cam);
      return { x: ((w.x + 1) / 2) * this.W, y: ((1 - w.y) / 2) * this.H, facing };
    }

    bindInput() {
      const c = this.canvas;
      let sx = 0;
      let sy = 0;
      let moved = 0;
      c.addEventListener('pointerdown', (e) => {
        this.dragging = true;
        moved = 0;
        sx = e.clientX;
        sy = e.clientY;
        c.setPointerCapture(e.pointerId);
        this.focusAnim = null;
        this.lastInput = this.t;
      });
      c.addEventListener('pointermove', (e) => {
        const r = c.getBoundingClientRect();
        if (this.dragging) {
          const dx = e.clientX - sx;
          const dy = e.clientY - sy;
          moved += Math.abs(dx) + Math.abs(dy);
          sx = e.clientX;
          sy = e.clientY;
          const k = 3.2 / Math.min(this.W, this.H);
          this.ry += dx * k;
          this.rx = clamp(this.rx + dy * k, -1.2, 1.2);
          this.lastInput = this.t;
        } else if (this.onHover) {
          this.onHover(this.pick(e.clientX - r.left, e.clientY - r.top));
        }
      });
      const up = (e) => {
        if (!this.dragging) return;
        this.dragging = false;
        if (moved < 5 && this.onClick) {
          const r = c.getBoundingClientRect();
          this.onClick(this.pick(e.clientX - r.left, e.clientY - r.top));
        }
      };
      c.addEventListener('pointerup', up);
      c.addEventListener('pointercancel', () => (this.dragging = false));
      c.addEventListener('pointerleave', () => this.onHover && !this.dragging && this.onHover(null));
    }

    get userActive() {
      return this.dragging || this.t - this.lastInput < this.th.idleResumeSec;
    }

    start() {
      if (this.running) return;
      this.running = true;
      this.prev = performance.now();
      requestAnimationFrame(this.loop);
    }

    stop() {
      this.running = false;
    }

    loop(now) {
      if (!this.running) return;
      requestAnimationFrame(this.loop);
      const minDt = 1000 / this.th.maxFps;
      if (now - this.prev < minDt - 1) return;
      const dt = Math.min(0.1, (now - this.prev) / 1000);
      this.prev = now;
      this.t += dt;
      this.step(dt);
      this.rd.render(this.sc, this.cam);
    }

    step(dt) {
      const th = this.th;
      const A = this.focusAnim;
      if (A) {
        const f = clamp((this.t - A.t0) / th.focusSec, 0, 1);
        const e = ease(f);
        this.ry = A.ry0 + A.dry * e;
        this.rx = A.rx0 + (A.rx1 - A.rx0) * e;
        if (f >= 1) this.focusAnim = null;
      } else if (!this.userActive && !this.reduced) {
        this.ry += th.spinSpeed * dt;
      }
      this.spin.rotation.y = this.ry;
      this.earthG.rotation.x = this.rx;
      this.clouds.rotation.y = this.ry + this.t * 0.004;

      if (th.sun === 'real') {
        const s = subsolar(Date.now());
        this.earthG.updateMatrixWorld(true);
        const w = v3(s.lat, s.lon, 1).applyMatrix4(new T.Matrix4().extractRotation(this.spin.matrixWorld));
        this.U.sun.value.copy(w.normalize());
      } else {
        this.U.sun.value.set(...th.sunView).normalize();
      }

      // 물결
      for (const R of this.ripples) {
        if (!R.g.visible) continue;
        const f = (this.t - R.t0) / th.ripple.sec;
        if (f >= 1) {
          R.g.visible = false;
          continue;
        }
        R.m.scale.setScalar(0.04 + f * th.ripple.size);
        R.m.material.opacity = (1 - f) * (1 - f) * 0.9;
      }

      // 지금 보여 주는 핀 반짝임
      const P = this.focusCode && this.pins.get(this.focusCode);
      if (P) {
        this.glow.visible = true;
        const n = P.pos.clone().normalize();
        this.glow.position.copy(P.pos).addScaledVector(n, P.h + 0.02);
        const k = this.reduced ? 1 : 0.85 + 0.15 * Math.sin((this.t * Math.PI * 2) / th.glow.period);
        this.glow.scale.setScalar(th.glow.size * k);
        const d = P.data;
        this.glow.material.color.copy(lin(d.verified ? th.colors[d.dir] || th.colors.flat : th.colors.flat));
      } else {
        this.glow.visible = false;
      }
    }
  }

  window.WWPGlobe = { Globe, subsolar, v3, ER };
})();
