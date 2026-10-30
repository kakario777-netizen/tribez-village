"""스프라이트 그리기 도구 (PIL). 아이소메트릭 좌표 + 그라데이션·질감·외곽선.

좌표 규칙 (게임과 같음): 타일 폭 64, 높이 32 (기본 px).
 - Iso(w, h, top): 바닥 w x h 타일, 바닥 위로 top 기본px 만큼 여유 높이
 - p(x, y, z): 바닥 좌표 (0..w, 0..h), 높이 z(기본px) → 이미지 픽셀
 - 이미지 가로 = (w+h)*32 기본px, 바닥 마름모 아래 꼭짓점이 이미지 맨 아래 가운데
"""
import math
import random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import numpy as np

R = 4      # 출력 배율: 게임 기본 1px → 4px (확대해도 선명)
SS = 2     # 슈퍼샘플링 배율 (그린 뒤 줄여서 부드럽게)
K = R * SS

OUTLINE = (56, 32, 14, 215)   # 원작처럼 너무 진하지 않은 갈색 외곽선


def rgb(c, a=255):
    return (int(c[0]), int(c[1]), int(c[2]), a)


def shade(c, f):
    return tuple(max(0, min(255, int(v * f))) for v in c[:3])


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Canvas:
    def __init__(self, wb, hb):
        self.wb, self.hb = wb, hb
        self.img = Image.new('RGBA', (int(wb * K), int(hb * K)), (0, 0, 0, 0))

    # ---------- 기본 ----------
    def layer(self):
        return Image.new('RGBA', self.img.size, (0, 0, 0, 0))

    def comp(self, lay):
        self.img = Image.alpha_composite(self.img, lay)

    def mask(self, pts):
        m = Image.new('L', self.img.size, 0)
        ImageDraw.Draw(m).polygon(pts, fill=255)
        return m

    def poly(self, pts, col, outline=True, ow=1.3):
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        d.polygon(pts, fill=rgb(col))
        if outline:
            d.line(pts + [pts[0]], fill=OUTLINE, width=max(1, int(ow * K)), joint='curve')
        self.comp(lay)

    def gpoly(self, pts, c1, c2, outline=True, ow=1.3, vertical=True, tex=None):
        """그라데이션 다각형. tex(draw, bbox) 로 질감을 덧그림"""
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        x0, y0, x1, y1 = int(min(xs)), int(min(ys)), int(max(xs)) + 1, int(max(ys)) + 1
        grad = self.layer()
        gd = ImageDraw.Draw(grad)
        if vertical:
            for yy in range(y0, y1):
                t = (yy - y0) / max(1, y1 - y0)
                gd.line([(x0, yy), (x1, yy)], fill=rgb(mix(c1, c2, t)))
        else:
            for xx in range(x0, x1):
                t = (xx - x0) / max(1, x1 - x0)
                gd.line([(xx, y0), (xx, y1)], fill=rgb(mix(c1, c2, t)))
        if tex:
            tex(gd, (x0, y0, x1, y1))
        m = self.mask(pts)
        out = self.layer()
        out.paste(grad, (0, 0), m)
        if outline:
            ImageDraw.Draw(out).line(pts + [pts[0]], fill=OUTLINE, width=max(1, int(ow * K)), joint='curve')
        self.comp(out)

    def ellipse(self, box, col, outline=True, ow=1.2, a=255):
        lay = self.layer()
        ImageDraw.Draw(lay).ellipse(box, fill=rgb(col, a), outline=OUTLINE if outline else None,
                                    width=max(1, int(ow * K)) if outline else 0)
        self.comp(lay)

    def line(self, pts, col, w=1.0, a=255):
        lay = self.layer()
        ImageDraw.Draw(lay).line(pts, fill=rgb(col, a), width=max(1, int(w * K)), joint='curve')
        self.comp(lay)

    def soft_shadow(self, pts, alpha=80, blur=4):
        lay = self.layer()
        ImageDraw.Draw(lay).polygon(pts, fill=(20, 30, 10, alpha))
        lay = lay.filter(ImageFilter.GaussianBlur(blur * K))
        self.comp(lay)

    def soft_ellipse(self, box, col, alpha=80, blur=3):
        lay = self.layer()
        ImageDraw.Draw(lay).ellipse(box, fill=rgb(col, alpha))
        lay = lay.filter(ImageFilter.GaussianBlur(blur * K))
        self.comp(lay)

    # ---------- 입체 구 (잎 뭉치·바위·열매) ----------
    def sphere(self, box, col, amb=0.58, dif=0.62, spec=0.22, light=(-0.55, -0.7, 0.45), rim=True, a=255):
        """왼쪽 위에서 빛 받는 둥근 덩어리 (가장자리 부드럽게)"""
        x0, y0, x1, y1 = [int(v) for v in box]
        w, h = max(2, x1 - x0), max(2, y1 - y0)
        yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
        nx = (xx + 0.5 - w / 2) / (w / 2)
        ny = (yy + 0.5 - h / 2) / (h / 2)
        d2 = nx * nx + ny * ny
        inside = np.clip((1.0 - d2) * (min(w, h) / 6.0), 0, 1)
        nz = np.sqrt(np.clip(1 - d2, 0, 1))
        L = np.array(light, dtype=np.float32); L /= np.linalg.norm(L)
        ndl = np.clip(nx * L[0] + ny * L[1] + nz * L[2], 0, 1)
        Hh = L + np.array([0, 0, 1], dtype=np.float32); Hh /= np.linalg.norm(Hh)
        sp = np.clip(nx * Hh[0] + ny * Hh[1] + nz * Hh[2], 0, 1) ** 14
        f = amb + dif * ndl
        if rim:
            f -= 0.18 * np.clip(d2 - 0.75, 0, 1) * 4 * (ny > 0)
        rgbv = np.stack([np.clip(col[i] * f + 255 * spec * sp, 0, 255) for i in range(3)], -1)
        arr = np.dstack([rgbv, inside * a]).astype(np.uint8)
        patch = Image.fromarray(arr, 'RGBA')
        lay = self.layer()
        lay.paste(patch, (x0, y0))
        self.comp(lay)

    # ---------- 마무리 (원작 같은 그림 질감) ----------
    def finish(self):
        """잔결 노이즈 + 실루엣 안쪽 테두리 그늘 + 바닥 쪽 약한 그늘 + 채도 살짝"""
        arr = np.asarray(self.img).astype(np.float32)
        a = arr[..., 3] / 255.0
        h, w = a.shape
        rng = np.random.default_rng(7)
        n = rng.normal(0, 1, (h // 2 + 1, w // 2 + 1)).astype(np.float32)
        n = np.asarray(Image.fromarray(((n * 40) + 128).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BILINEAR)
                       .filter(ImageFilter.GaussianBlur(1.2))).astype(np.float32)
        n = (n - 128) / 128.0
        rgbv = arr[..., :3] * (1 + n[..., None] * 0.07)
        # 실루엣 안쪽 테두리 그늘
        alpha_img = Image.fromarray((a * 255).astype(np.uint8))
        inner = np.asarray(alpha_img.filter(ImageFilter.GaussianBlur(2.2 * K))).astype(np.float32) / 255.0
        edge = np.clip((a - inner) * 2.2, 0, 1)
        rgbv *= (1 - edge[..., None] * 0.18)
        # 아래쪽(바닥 가까이) 은은한 그늘
        ys = np.linspace(0, 1, h, dtype=np.float32)[:, None]
        rgbv *= (1 - np.clip((ys - 0.8) * 0.5, 0, 0.1))[..., None]
        # 채도 조금 올리기
        g = rgbv.mean(-1, keepdims=True)
        rgbv = g + (rgbv - g) * 1.12
        arr[..., :3] = np.clip(rgbv, 0, 255)
        self.img = Image.fromarray(arr.astype(np.uint8), 'RGBA')

    def save(self, path, finish=True):
        if finish:
            self.finish()
        out = self.img.resize((int(self.wb * R), int(self.hb * R)), Image.LANCZOS)
        out = out.filter(ImageFilter.UnsharpMask(radius=1.2, percent=40, threshold=2))
        out.save(path)
        return out


class Iso(Canvas):
    def __init__(self, w, h, top):
        self.w, self.h, self.top = w, h, top
        super().__init__((w + h) * 32, top + (w + h) * 16)
        self.offx = h * 32
        self.offy = top

    def p(self, x, y, z=0):
        return (((x - y) * 32 + self.offx) * K, ((x + y) * 16 + self.offy - z) * K)

    # ---------- 아이소 도형 ----------
    def ground(self, x0, y0, x1, y1, col, edge=True):
        pts = [self.p(x0, y0), self.p(x1, y0), self.p(x1, y1), self.p(x0, y1)]
        self.gpoly(pts, shade(col, 1.06), shade(col, 0.92), outline=False)
        if edge:
            self.line([self.p(x0, y1), self.p(x1, y1), self.p(x1, y0)], shade(col, 0.75), 1.0, 160)

    def shadow(self, x0, y0, x1, y1, z, dx=0.35):
        """오른쪽 아래로 늘어진 부드러운 그림자"""
        pts = [self.p(x0 + dx, y0, 0), self.p(x1 + dx * 1.5, y0, 0), self.p(x1 + dx * 1.5, y1 + dx, 0), self.p(x0 + dx, y1 + dx, 0)]
        self.soft_shadow(pts, 90, 3 + z / 25)

    def box(self, x0, y0, x1, y1, z0, z1, col, light=1.0, dark=0.72, top=None, ltex=None, rtex=None):
        left = [self.p(x0, y1, z0), self.p(x1, y1, z0), self.p(x1, y1, z1), self.p(x0, y1, z1)]
        right = [self.p(x1, y0, z0), self.p(x1, y1, z0), self.p(x1, y1, z1), self.p(x1, y0, z1)]
        topf = [self.p(x0, y0, z1), self.p(x1, y0, z1), self.p(x1, y1, z1), self.p(x0, y1, z1)]
        self.gpoly(left, shade(col, light * 1.08), shade(col, light * 0.9), tex=ltex)
        self.gpoly(right, shade(col, dark * 1.05), shade(col, dark * 0.85), tex=rtex)
        if top is not None:
            self.gpoly(topf, shade(top, 1.1), shade(top, 0.95))

    def face_lines_left(self, x0, x1, y1, z0, z1, n, col, vertical=True, w=0.8):
        """왼쪽(앞) 벽면 줄무늬"""
        for i in range(1, n):
            if vertical:
                x = x0 + (x1 - x0) * i / n
                self.line([self.p(x, y1, z0), self.p(x, y1, z1)], col, w, 200)
            else:
                z = z0 + (z1 - z0) * i / n
                self.line([self.p(x0, y1, z), self.p(x1, y1, z)], col, w, 200)

    def face_lines_right(self, y0, y1, x1, z0, z1, n, col, vertical=True, w=0.8):
        for i in range(1, n):
            if vertical:
                y = y0 + (y1 - y0) * i / n
                self.line([self.p(x1, y, z0), self.p(x1, y, z1)], col, w, 200)
            else:
                z = z0 + (z1 - z0) * i / n
                self.line([self.p(x1, y0, z), self.p(x1, y1, z)], col, w, 200)

    def thatch(self, base_col):
        """초가 질감 그리기 함수 반환"""
        def f(d, bb):
            r = random.Random(int(bb[0] + bb[1]))
            x0, y0, x1, y1 = bb
            for _ in range(int((x1 - x0) * (y1 - y0) / (K * K * 6)) + 30):
                x = r.uniform(x0, x1); y = r.uniform(y0, y1)
                l = r.uniform(3, 7) * K
                c = shade(base_col, r.uniform(0.72, 1.18))
                d.line([(x, y), (x + r.uniform(-0.6, 0.6) * K, y + l)], fill=rgb(c), width=max(1, int(0.7 * K)))
        return f

    def planks(self, col, horizontal=False, spacing=5):
        def f(d, bb):
            x0, y0, x1, y1 = bb
            r = random.Random(int(x0))
            if horizontal:
                y = y0
                while y < y1:
                    d.line([(x0, y), (x1, y)], fill=rgb(shade(col, 0.7)), width=max(1, int(0.7 * K)))
                    y += spacing * K
            else:
                x = x0
                while x < x1:
                    d.line([(x, y0), (x, y1)], fill=rgb(shade(col, 0.7)), width=max(1, int(0.7 * K)))
                    x += spacing * K
            for _ in range(40):
                xx = r.uniform(x0, x1); yy = r.uniform(y0, y1)
                d.line([(xx, yy), (xx + (3 * K if horizontal else 0), yy + (0 if horizontal else 3 * K))],
                       fill=rgb(shade(col, r.uniform(0.82, 1.15))), width=max(1, int(0.5 * K)))
        return f

    def stones(self, col):
        def f(d, bb):
            x0, y0, x1, y1 = bb
            r = random.Random(int(y0))
            y = y0; row = 0
            while y < y1:
                x = x0 - (row % 2) * 3 * K
                while x < x1:
                    w = r.uniform(5, 8) * K
                    d.rounded_rectangle([x + 0.5 * K, y + 0.5 * K, x + w - 0.5 * K, y + 3.5 * K], radius=int(1.2 * K),
                                        fill=rgb(shade(col, r.uniform(0.85, 1.15))), outline=rgb(shade(col, 0.6)), width=max(1, int(0.5 * K)))
                    x += w
                y += 4 * K; row += 1
        return f

    def fringe(self, pts, col, depth=4.0, seed=1):
        """초가 끝의 들쭉날쭉한 짚 술 (pts 를 따라 아래로 늘어뜨림)"""
        rr = random.Random(seed)
        lay = self.layer()
        d = ImageDraw.Draw(lay)
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            n = int(math.hypot(bx - ax, by - ay) / (1.6 * K)) + 1
            for i in range(n):
                t = i / n
                x = ax + (bx - ax) * t; y = ay + (by - ay) * t
                l = rr.uniform(0.5, 1.0) * depth * K
                c = shade(col, rr.uniform(0.62, 1.05))
                d.polygon([(x - 1.0 * K, y - 1 * K), (x + 1.0 * K, y - 1 * K), (x + rr.uniform(-0.6, 0.6) * K, y + l)], fill=rgb(c))
        self.comp(lay)
        self.line(pts, shade(col, 0.55), 0.9, 140)

    def eave_shadow(self, x0, y0, x1, y1, z, depth=11):
        """지붕 처마 아래 벽에 드리우는 그늘 (위가 진하고 아래로 옅어짐)"""
        for k in range(8):
            t = k / 8
            za = z - depth * t; zb = z - depth * (t + 1 / 8)
            a = int(110 * (1 - t))
            lay = self.layer()
            d = ImageDraw.Draw(lay)
            d.polygon([self.p(x0, y1, za), self.p(x1, y1, za), self.p(x1, y1, zb), self.p(x0, y1, zb)], fill=(30, 18, 8, a))
            d.polygon([self.p(x1, y0, za), self.p(x1, y1, za), self.p(x1, y1, zb), self.p(x1, y0, zb)], fill=(30, 18, 8, a))
            self.comp(lay)

    def pyramid(self, x0, y0, x1, y1, z, h, col, o=0.15, tex=True, stripes=None):
        if stripes is None and tex:
            self.eave_shadow(x0, y0, x1, y1, z)
        ax, ay = (x0 + x1) / 2, (y0 + y1) / 2
        apex = self.p(ax, ay, z + h)
        L = self.p(x0 - o, y1 + o, z); B = self.p(x1 + o, y1 + o, z)
        Rr = self.p(x1 + o, y0 - o, z); T = self.p(x0 - o, y0 - o, z)
        self.poly([T, L, apex], shade(col, 0.7))
        self.poly([Rr, T, apex], shade(col, 0.7))
        if stripes:
            self._striped([L, B, apex], col, stripes, 1.0)
            self._striped([B, Rr, apex], col, stripes, 0.78)
        else:
            self.gpoly([L, B, apex], shade(col, 0.95), shade(col, 1.12), tex=self.thatch(col) if tex else None)
            self.gpoly([B, Rr, apex], shade(col, 0.68), shade(col, 0.85), tex=self.thatch(shade(col, 0.78)) if tex else None)
        if tex and not stripes:
            self.fringe([L, B, Rr], col, 4.5, int(x0 * 10 + y0))
        else:
            self.line([L, B, Rr], shade(col, 0.55), 1.4)

    def _striped(self, tri, c1, c2, f):
        a, b, apex = tri
        n = 6
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n
            p0 = (a[0] + (b[0] - a[0]) * t0, a[1] + (b[1] - a[1]) * t0)
            p1 = (a[0] + (b[0] - a[0]) * t1, a[1] + (b[1] - a[1]) * t1)
            self.poly([p0, p1, apex], shade(c1 if i % 2 == 0 else c2, f), outline=False)
        self.line([a, b, apex, a], OUTLINE[:3], 1.2)

    def gable(self, x0, y0, x1, y1, z, h, col, wall_col, o=0.15, tex=True, plank=False):
        """맞배지붕. 용마루는 x 방향, 앞 경사면(y1 쪽)과 오른쪽 박공"""
        self.eave_shadow(x0, y0, x1, y1, z)
        ym = (y0 + y1) / 2
        fx0, fx1 = x0 - o, x1 + o
        # 오른쪽 박공 벽
        self.gpoly([self.p(x1, y0, z), self.p(x1, y1, z), self.p(x1, ym, z + h)], shade(wall_col, 0.78), shade(wall_col, 0.66),
                   tex=self.planks(shade(wall_col, 0.72)) if plank else None)
        texf = self.planks(col, horizontal=True, spacing=4) if plank else (self.thatch(col) if tex else None)
        self.gpoly([self.p(fx0, y1 + o, z), self.p(fx1, y1 + o, z), self.p(fx1, ym, z + h), self.p(fx0, ym, z + h)],
                   shade(col, 1.12), shade(col, 0.9), tex=texf)
        self.line([self.p(fx0, ym, z + h), self.p(fx1, ym, z + h)], shade(col, 0.5), 2.0)
        if plank:
            self.line([self.p(fx0, y1 + o, z), self.p(fx1, y1 + o, z)], shade(col, 0.5), 1.4)
        else:
            self.fringe([self.p(fx0, y1 + o, z), self.p(fx1, y1 + o, z)], col, 5.0, int(x0 * 7))

    # ---------- 둥근 것 ----------
    def iso_ellipse_box(self, cx, cy, r, z):
        px, py = self.p(cx, cy, z)
        rx, ry = r * 45.25 * K, r * 22.6 * K
        return (px - rx, py - ry, px + rx, py + ry)

    def cylinder(self, cx, cy, r, z0, z1, col, tex=None):
        b0 = self.iso_ellipse_box(cx, cy, r, z0)
        b1 = self.iso_ellipse_box(cx, cy, r, z1)
        body = [(b0[0], (b0[1] + b0[3]) / 2), (b0[2], (b0[1] + b0[3]) / 2), (b1[2], (b1[1] + b1[3]) / 2), (b1[0], (b1[1] + b1[3]) / 2)]
        lay_pts = body
        # 몸통 + 아래 반원
        m = Image.new('L', self.img.size, 0)
        md = ImageDraw.Draw(m)
        md.polygon(lay_pts, fill=255)
        md.ellipse(b0, fill=255)
        grad = self.layer()
        gd = ImageDraw.Draw(grad)
        for xx in range(int(b0[0]), int(b0[2]) + 1):
            t = (xx - b0[0]) / max(1, b0[2] - b0[0])
            f = 1.12 - 0.42 * t if t > 0.25 else 0.95 + 0.68 * t
            gd.line([(xx, b1[1]), (xx, b0[3])], fill=rgb(shade(col, f)))
        if tex:
            tex(gd, (int(b0[0]), int(b1[1]), int(b0[2]), int(b0[3])))
        out = self.layer()
        out.paste(grad, (0, 0), m)
        od = ImageDraw.Draw(out)
        od.arc(b0, 0, 180, fill=OUTLINE, width=int(1.2 * K))
        od.line([(b0[0], (b0[1] + b0[3]) / 2), (b1[0], (b1[1] + b1[3]) / 2)], fill=OUTLINE, width=int(1.2 * K))
        od.line([(b0[2], (b0[1] + b0[3]) / 2), (b1[2], (b1[1] + b1[3]) / 2)], fill=OUTLINE, width=int(1.2 * K))
        self.comp(out)
        self.ellipse(b1, shade(col, 1.15))

    def cone(self, cx, cy, r, z, h, col):
        b = self.iso_ellipse_box(cx, cy, r, z)
        apex = self.p(cx, cy, z + h)
        mid = (b[1] + b[3]) / 2
        # 아래쪽 처마(타원 앞 절반) + 원뿔 몸통
        m = Image.new('L', self.img.size, 0)
        md = ImageDraw.Draw(m)
        md.polygon([(b[0], mid), (b[2], mid), apex], fill=255)
        md.pieslice(b, 0, 180, fill=255)
        grad = self.layer()
        gd = ImageDraw.Draw(grad)
        for xx in range(int(b[0]), int(b[2]) + 1):
            t = (xx - b[0]) / max(1, b[2] - b[0])
            f = 1.15 - 0.5 * t if t > 0.3 else 0.95 + 0.66 * t
            gd.line([(xx, apex[1]), (xx, b[3])], fill=rgb(shade(col, f)))
        self.thatch(col)(gd, (int(b[0]), int(apex[1]), int(b[2]), int(b[3])))
        # 초가 띠
        for i in range(1, 4):
            t = i / 4
            yy = apex[1] + (mid - apex[1]) * t
            rr = (b[2] - b[0]) / 2 * t
            gd.arc((apex[0] - rr, yy - rr * 0.5, apex[0] + rr, yy + rr * 0.5), 10, 170, fill=rgb(shade(col, 0.6)), width=int(1.3 * K))
        out = self.layer()
        out.paste(grad, (0, 0), m)
        od = ImageDraw.Draw(out)
        od.arc(b, 0, 180, fill=OUTLINE, width=int(1.3 * K))
        od.line([(b[0], mid), apex, (b[2], mid)], fill=OUTLINE, width=int(1.3 * K), joint='curve')
        self.comp(out)
        arc = []
        for i in range(25):
            t = math.pi * i / 24
            arc.append(((b[0] + b[2]) / 2 + math.cos(t) * (b[2] - b[0]) / 2, mid + math.sin(t) * (b[3] - b[1]) / 2))
        self.fringe(arc, col, 5.0, int(cx * 10))


class Free(Canvas):
    """나무·돌처럼 자유롭게 그리는 그림. 바닥 기준점 = (가로 가운데, 아래에서 base 만큼 위)"""
    def __init__(self, wb, hb, base=4):
        super().__init__(wb, hb)
        self.gx = wb / 2 * K
        self.gy = (hb - base) * K

    def P(self, dx, dy):
        return (self.gx + dx * K, self.gy + dy * K)

    def blob(self, cx, cy, r, col, light=True, outline=True):
        """명암 있는 둥근 덩어리 (잎 뭉치·바위)"""
        box = (self.gx + (cx - r) * K, self.gy + (cy - r) * K, self.gx + (cx + r) * K, self.gy + (cy + r) * K)
        self.ellipse(box, shade(col, 0.82), outline=outline, ow=1.1)
        if light:
            hb = (self.gx + (cx - r * 0.85) * K, self.gy + (cy - r * 0.95) * K, self.gx + (cx + r * 0.55) * K, self.gy + (cy + r * 0.45) * K)
            self.ellipse(hb, col, outline=False)
            hl = (self.gx + (cx - r * 0.6) * K, self.gy + (cy - r * 0.8) * K, self.gx + (cx - r * 0.05) * K, self.gy + (cy - r * 0.3) * K)
            self.ellipse(hl, shade(col, 1.22), outline=False)
