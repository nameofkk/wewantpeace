/**
 * 신문 지면(리스트 보기)의 "사진": 이슈 위치 주변 위성 사진을 신문 망점(하프톤)으로 찍은 그림.
 * 시안에서는 미리 만든 PNG(scratchpad gen_halftone.py)였고, 운영에서는 브라우저에서 같은 방식으로 만든다.
 * 잉크 점만 그리고 바탕은 투명 — 종이 질감이 비쳐 보이게.
 */
const OUT_W = 680;
const OUT_H = 383;
const CELL = 5.2;
const ANGLE = (45 * Math.PI) / 180;
const INK = "rgb(26,26,24)";

export function loadImage(src: string): Promise<HTMLImageElement> {
  return new Promise((ok, bad) => {
    const im = new Image();
    im.crossOrigin = "anonymous";
    im.onload = () => ok(im);
    im.onerror = bad;
    im.src = src;
  });
}

/** 위도·경도 중심으로 가로 spanLon 도 만큼 잘라 회색조 밝기 배열로 */
function cropGray(earth: HTMLImageElement, lat: number, lon: number, w: number, h: number, spanLon = 34): Float32Array {
  const EW = earth.naturalWidth;
  const EH = earth.naturalHeight;
  const spanLat = (spanLon * h) / w;
  const cLat = Math.max(-90 + spanLat / 2, Math.min(90 - spanLat / 2, lat));
  const ppd = EW / 360;
  const sw = spanLon * ppd;
  const sh = spanLat * ppd;
  let x0 = (lon + 180) * ppd - sw / 2;
  const y0 = (90 - cLat) * ppd - sh / 2;
  const cv = document.createElement("canvas");
  cv.width = w;
  cv.height = h;
  const g = cv.getContext("2d", { willReadFrequently: true }) as CanvasRenderingContext2D;
  // 날짜변경선 근처는 텍스처를 옆으로 이어 붙여 자른다
  if (x0 < 0) x0 += EW;
  g.drawImage(earth, x0, y0, sw, sh, 0, 0, w, h);
  if (x0 + sw > EW) g.drawImage(earth, x0 - EW, y0, sw, sh, 0, 0, w, h);
  void EH;
  const px = g.getImageData(0, 0, w, h).data;
  const out = new Float32Array(w * h);
  let lo = 255;
  let hi = 0;
  for (let i = 0; i < w * h; i++) {
    const v = 0.299 * px[i * 4] + 0.587 * px[i * 4 + 1] + 0.114 * px[i * 4 + 2];
    out[i] = v;
    if (v < lo) lo = v;
    if (v > hi) hi = v;
  }
  // 자동 대비 + 신문은 꽉 찬 검정을 찍지 않는다: 가장 진한 잉크를 70%로 제한
  const sp = Math.max(1, hi - lo);
  for (let i = 0; i < out.length; i++) {
    const v = Math.min(1, Math.max(0, ((out[i] - lo) / sp - 0.5) * 1.15 + 0.5));
    out[i] = Math.min(0.7, Math.pow(1 - v, 1.35)); // 잉크 양 0~0.7
  }
  return out;
}

/** 하프톤 PNG 데이터 URL. 실패하면 빈 문자열. */
export function halftone(earth: HTMLImageElement, lat: number, lon: number): string {
  try {
    const W = OUT_W;
    const H = OUT_H;
    const ink = cropGray(earth, lat, lon, W, H);
    const cv = document.createElement("canvas");
    cv.width = W;
    cv.height = H;
    const g = cv.getContext("2d") as CanvasRenderingContext2D;
    g.fillStyle = INK;
    const cos = Math.cos(ANGLE);
    const sin = Math.sin(ANGLE);
    const R = Math.hypot(W, H) / 2;
    const n = Math.ceil(R / CELL) + 1;
    // 45도 기운 망점 격자: 격자 칸 중심의 잉크 양으로 점 크기를 정한다
    for (let j = -n; j <= n; j++) {
      for (let i = -n; i <= n; i++) {
        const u = (i + 0.5) * CELL;
        const v = (j + 0.5) * CELL;
        const x = W / 2 + u * cos - v * sin;
        const y = H / 2 + u * sin + v * cos;
        if (x < -CELL || y < -CELL || x > W + CELL || y > H + CELL) continue;
        const xi = Math.min(W - 1, Math.max(0, Math.round(x)));
        const yi = Math.min(H - 1, Math.max(0, Math.round(y)));
        const dark = ink[yi * W + xi];
        if (dark < 0.03) continue;
        const r = CELL * 0.5 * Math.sqrt(dark) * 1.08;
        g.beginPath();
        g.arc(x, y, r, 0, Math.PI * 2);
        g.fill();
      }
    }
    // 첫 보도 위치 표시: 종이색 테두리를 두른 잉크 고리와 가운데 점
    const cx = W / 2;
    const cy = H / 2;
    g.save();
    g.globalCompositeOperation = "destination-out";
    g.lineWidth = 12;
    g.beginPath();
    g.arc(cx, cy, 40, 0, Math.PI * 2);
    g.stroke();
    g.restore();
    g.strokeStyle = INK;
    g.lineWidth = 4;
    g.beginPath();
    g.arc(cx, cy, 40, 0, Math.PI * 2);
    g.stroke();
    g.beginPath();
    g.arc(cx, cy, 6, 0, Math.PI * 2);
    g.fill();
    return cv.toDataURL("image/png");
  } catch {
    return "";
  }
}
